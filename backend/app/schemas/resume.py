"""Pydantic schemas for resumes, recommendations, bookmarks, and progress."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ResumeSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    resume_id: uuid.UUID
    original_filename: str
    mime_type: str
    file_size: int
    eval_score: float
    extraction_method: str
    ocr_required: bool
    status: str
    version_number: int
    uploaded_at: datetime


class ResumeDetailResponse(ResumeSummaryResponse):
    parsed_text: str
    structured_profile: Dict[str, Any]
    eval_details: Dict[str, Any]


class ResumeProfileUpdateRequest(BaseModel):
    structured_profile: Dict[str, Any]


class RecommendRequest(BaseModel):
    resume_id: uuid.UUID
    top_k: int = Field(8, ge=1, le=25)
    domain: Optional[str] = None


class RecommendationResponse(BaseModel):
    rec_id: uuid.UUID
    resume_id: uuid.UUID
    role_id: int
    role_title: str
    domain: str
    experience_level: str
    role_description: str
    cosine_score: float
    match_percentage: float
    match_source: str
    score_label: str = "Semantic Match Score"
    gap_summary: Dict[str, Any]
    xai_reasons: Dict[str, Any]
    generated_at: datetime


class CompareRolesRequest(BaseModel):
    resume_id: uuid.UUID
    role_ids: List[int] = Field(..., min_length=2, max_length=4)


class ProgressToggleRequest(BaseModel):
    item_type: str = Field(..., pattern="^(SKILL|RESOURCE)$")
    skill_id: Optional[int] = None
    res_id: Optional[int] = None
    status: str = Field("completed", pattern="^(completed|in_progress|not_started)$")


class BookmarkToggleRequest(BaseModel):
    item_type: str = Field(..., pattern="^(ROLE|RESOURCE)$")
    item_id: int
