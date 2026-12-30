"""Embedding generation and vector similarity index (Sentence-BERT + FAISS with honest TF-IDF/NumPy fallback)."""
from __future__ import annotations

import json
import logging
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize as l2_normalize

from app.core.config import settings

logger = logging.getLogger(__name__)

# Optional Sentence-BERT & FAISS imports
try:
    from sentence_transformers import SentenceTransformer  # type: ignore

    _HAS_ST = True
except Exception:
    SentenceTransformer = None  # type: ignore
    _HAS_ST = False

try:
    import faiss  # type: ignore

    _HAS_FAISS = True
except Exception:
    faiss = None  # type: ignore
    _HAS_FAISS = False


@dataclass
class SearchHit:
    role_id: int
    cosine_score: float


def build_candidate_text(profile: Dict[str, Any]) -> str:
    """Build PII-minimized candidate representation for semantic embedding.

    Explicitly excludes full_name, email, phone, and location.
    """
    parts: List[str] = []
    if profile.get("summary"):
        parts.append(str(profile["summary"]))

    skills = [s.get("skill_name", "") for s in (profile.get("skills") or []) if isinstance(s, dict)]
    if skills:
        # Upweight skills slightly by naming them clearly in semantic summary
        parts.append("Technical Skills: " + ", ".join(skills) + ". Core expertise: " + ", ".join(skills))

    for exp in (profile.get("experience") or []):
        title = exp.get("job_title") or ""
        resp = " ".join(exp.get("responsibilities") or [])
        if title or resp:
            parts.append(f"Experience {title}: {resp}")

    for proj in (profile.get("projects") or []):
        title = proj.get("title") or ""
        desc = proj.get("description") or ""
        tech = ", ".join(proj.get("technologies") or [])
        parts.append(f"Project {title} ({tech}): {desc}")

    for edu in (profile.get("education") or []):
        deg = edu.get("degree") or ""
        if deg:
            parts.append(f"Education: {deg}")

    return " \n ".join(parts).strip()


def build_role_text(role: Any) -> str:
    """Build role representation combining title, domain, description, and required/preferred skills."""
    req_skills: List[str] = []
    pref_skills: List[str] = []
    for link in getattr(role, "role_skills", []) or []:
        if not getattr(link, "skill", None):
            continue
        name = link.skill.skill_name
        if link.req_type == "REQUIRED":
            req_skills.append(name)
        else:
            pref_skills.append(name)

    parts = [
        f"Role: {role.role_title}. Domain: {role.domain}. Level: {role.experience_level}.",
        role.description or "",
    ]
    if req_skills:
        # Emphasize required skills for stronger cosine signal
        parts.append("Required skills: " + ", ".join(req_skills) + ". Must know: " + ", ".join(req_skills))
    if pref_skills:
        parts.append("Preferred skills: " + ", ".join(pref_skills))
    return " \n ".join(parts).strip()


class RoleVectorIndex:
    """Manages L2-normalized role embeddings in FAISS IndexIDMap (or NumPy fallback)."""

    def __init__(self, index_dir: Path | None = None) -> None:
        self.index_dir = index_dir or settings.faiss_index_path
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.meta_path = self.index_dir / "metadata.json"
        self.faiss_path = self.index_dir / "roles.faiss"
        self.numpy_path = self.index_dir / "roles_vectors.npz"
        self.tfidf_path = self.index_dir / "tfidf_vectorizer.pkl"

        self._st_model: Any = None
        self._vectorizer: TfidfVectorizer | None = None
        self._faiss_index: Any = None
        self._vectors: np.ndarray | None = None
        self._role_ids: List[int] = []
        self.embedding_backend: str = "tfidf_l2"
        self.vector_index_backend: str = "numpy_cosine"

    def _get_st_model(self) -> Any:
        if not (settings.USE_SENTENCE_TRANSFORMERS and _HAS_ST):
            return None
        if self._st_model is None:
            try:
                self._st_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            except Exception as exc:
                logger.warning(
                    "Could not load Sentence-BERT model '%s' (%s). Falling back to TF-IDF L2.",
                    settings.EMBEDDING_MODEL,
                    type(exc).__name__,
                )
                return None
        return self._st_model

    def _encode_corpus(self, texts: List[str]) -> Tuple[np.ndarray, str]:
        model = self._get_st_model()
        if model is not None:
            vecs = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
            return np.asarray(vecs, dtype=np.float32), f"sbert:{settings.EMBEDDING_MODEL}"

        # Deterministic, real NLP fallback: TF-IDF (unigram+bigram) with L2 normalization
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b[A-Za-z0-9\+\#\.][A-Za-z0-9\+\#\.\-]*\b",
            stop_words="english",
            max_features=4096,
        )
        matrix = vectorizer.fit_transform(texts)
        vecs = l2_normalize(matrix, norm="l2").toarray().astype(np.float32)
        self._vectorizer = vectorizer
        return vecs, "tfidf_l2_fallback"

    def _encode_query(self, text: str) -> np.ndarray:
        if self.embedding_backend.startswith("sbert:"):
            model = self._get_st_model()
            if model is not None:
                vec = model.encode([text], normalize_embeddings=True, convert_to_numpy=True)
                return np.asarray(vec, dtype=np.float32)
        if self._vectorizer is None and self.tfidf_path.exists():
            with open(self.tfidf_path, "rb") as fh:
                self._vectorizer = pickle.load(fh)
        if self._vectorizer is None:
            raise RuntimeError("Vector index is not initialized. Rebuild the index first.")
        mat = self._vectorizer.transform([text])
        return l2_normalize(mat, norm="l2").toarray().astype(np.float32)

    def rebuild(self, roles: Sequence[Any]) -> Dict[str, Any]:
        if not roles:
            self._role_ids = []
            self._vectors = None
            self._faiss_index = None
            return {
                "indexed_count": 0,
                "embedding_backend": self.embedding_backend,
                "vector_index_backend": self.vector_index_backend,
            }

        role_ids = [int(r.role_id) for r in roles]
        texts = [build_role_text(r) for r in roles]
        vecs, emb_backend = self._encode_corpus(texts)
        self.embedding_backend = emb_backend
        self._role_ids = role_ids
        self._vectors = vecs

        if settings.USE_FAISS and _HAS_FAISS:
            dim = vecs.shape[1]
            base_index = faiss.IndexFlatIP(dim)
            index = faiss.IndexIDMap(base_index)
            ids_arr = np.asarray(role_ids, dtype=np.int64)
            index.add_with_ids(vecs, ids_arr)
            faiss.write_index(index, str(self.faiss_path))
            self._faiss_index = index
            self.vector_index_backend = "faiss_index_id_map"
        else:
            np.savez(self.numpy_path, role_ids=np.asarray(role_ids, dtype=np.int64), vectors=vecs)
            self._faiss_index = None
            self.vector_index_backend = "numpy_cosine_fallback"

        if self._vectorizer is not None and not emb_backend.startswith("sbert:"):
            with open(self.tfidf_path, "wb") as fh:
                pickle.dump(self._vectorizer, fh)

        meta = {
            "indexed_count": len(role_ids),
            "role_ids": role_ids,
            "embedding_dim": int(vecs.shape[1]),
            "embedding_backend": self.embedding_backend,
            "vector_index_backend": self.vector_index_backend,
        }
        self.meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return meta

    def load(self) -> bool:
        if not self.meta_path.exists():
            return False
        try:
            meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
            self.embedding_backend = meta.get("embedding_backend", "tfidf_l2_fallback")
            self.vector_index_backend = meta.get("vector_index_backend", "numpy_cosine_fallback")
            self._role_ids = [int(x) for x in meta.get("role_ids", [])]

            if self.vector_index_backend == "faiss_index_id_map" and _HAS_FAISS and self.faiss_path.exists():
                self._faiss_index = faiss.read_index(str(self.faiss_path))
            elif self.numpy_path.exists():
                data = np.load(self.numpy_path)
                self._role_ids = [int(x) for x in data["role_ids"].tolist()]
                self._vectors = data["vectors"].astype(np.float32)
            else:
                return False

            if not self.embedding_backend.startswith("sbert:") and self.tfidf_path.exists():
                with open(self.tfidf_path, "rb") as fh:
                    self._vectorizer = pickle.load(fh)
            return True
        except Exception as exc:
            logger.warning("Failed to load vector index (%s). Rebuild required.", type(exc).__name__)
            return False

    def search(self, query_text: str, top_k: int = 10) -> List[SearchHit]:
        if not query_text.strip():
            return []
        if self._faiss_index is None and self._vectors is None:
            if not self.load():
                return []

        q_vec = self._encode_query(query_text)
        k = min(top_k, len(self._role_ids))
        if k <= 0:
            return []

        if self._faiss_index is not None:
            scores, ids = self._faiss_index.search(q_vec, k)
            hits: List[SearchHit] = []
            for score, rid in zip(scores[0], ids[0]):
                if int(rid) >= 0:
                    hits.append(SearchHit(role_id=int(rid), cosine_score=float(max(0.0, min(1.0, score)))))
            return hits

        if self._vectors is None:
            return []
        # Vectors are already L2-normalized -> dot product equals cosine similarity
        sims = np.dot(self._vectors, q_vec[0])
        order = np.argsort(sims)[::-1][:k]
        return [
            SearchHit(role_id=self._role_ids[int(idx)], cosine_score=float(max(0.0, min(1.0, sims[idx]))))
            for idx in order
        ]

    def get_status(self) -> Dict[str, Any]:
        if self.meta_path.exists():
            meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
        else:
            meta = {
                "indexed_count": 0,
                "embedding_dim": 0,
                "embedding_backend": "tfidf_l2_fallback" if not _HAS_ST else f"sbert:{settings.EMBEDDING_MODEL}",
                "vector_index_backend": "faiss_index_id_map" if _HAS_FAISS else "numpy_cosine_fallback",
            }
        meta["has_sentence_transformers"] = _HAS_ST
        meta["has_faiss"] = _HAS_FAISS
        meta["index_present"] = self.meta_path.exists()
        return meta


role_vector_index = RoleVectorIndex()
