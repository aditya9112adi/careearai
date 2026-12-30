"""Personalized sequential re-education roadmap generator sorted by PriorityScore(s)."""
from __future__ import annotations

from typing import Any, Dict, List, Set


def build_learning_roadmap(
    gap_summary: Dict[str, Any],
    resources_by_skill_id: Dict[int, List[Any]],
    completed_resource_ids: Set[int],
    completed_skill_ids: Set[int],
) -> Dict[str, Any]:
    matrix = gap_summary.get("matrix") or []
    actionable = [r for r in matrix if r["classification"] in ("MISSING", "PARTIALLY MATCHED")]

    def priority_key(row: Dict[str, Any]):
        is_req = 0 if row["req_type"] == "REQUIRED" else 1
        is_found = 0 if row.get("is_foundational") else 1
        return (
            is_req,
            is_found,
            -float(row.get("priority_score", 0.0)),
            -float(row.get("priority_weight", 1.0)),
        )

    actionable.sort(key=priority_key)

    steps: List[Dict[str, Any]] = []
    total_hours = 0.0
    total_resources = 0
    completed_resources_count = 0

    for idx, row in enumerate(actionable, start=1):
        sid = int(row["skill_id"])
        res_list = []
        for res in resources_by_skill_id.get(sid, []):
            done = res.res_id in completed_resource_ids
            total_resources += 1
            if done:
                completed_resources_count += 1
            total_hours += float(res.estimated_hours)
            res_list.append(
                {
                    "res_id": res.res_id,
                    "title": res.title,
                    "provider": res.provider,
                    "resource_type": res.resource_type,
                    "difficulty_level": res.difficulty_level,
                    "estimated_hours": res.estimated_hours,
                    "resource_url": res.resource_url,
                    "description": res.description,
                    "completed": done,
                }
            )

        priority_label = (
            "Foundational Required"
            if row["req_type"] == "REQUIRED" and row.get("is_foundational")
            else ("Required" if row["req_type"] == "REQUIRED" else "Preferred")
        )

        steps.append(
            {
                "step_number": idx,
                "skill_id": sid,
                "skill_name": row["skill_name"],
                "category": row["category"],
                "req_type": row["req_type"],
                "classification": row["classification"],
                "priority_label": priority_label,
                "priority_weight": row["priority_weight"],
                "priority_score": row.get("priority_score", 0.0),
                "market_freq": row.get("market_freq", 0.0),
                "skill_completed": sid in completed_skill_ids,
                "reason": row["explanation"],
                "resources": res_list,
            }
        )

    progress_pct = round((completed_resources_count / total_resources) * 100, 1) if total_resources > 0 else 0.0

    return {
        "total_steps": len(steps),
        "total_resources": total_resources,
        "completed_resources": completed_resources_count,
        "progress_pct": progress_pct,
        "total_estimated_hours": round(total_hours, 1),
        "steps": steps,
    }
