"""Pydantic schemas for skills, job roles, and learning resources."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class SkillCreate(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=120)
    category: str = Field(..., min_length=2, max_length=80)
    normalized_alias: List[str] = Field(default_factory=list)
    description: Optional[str] = None


class SkillUpdate(BaseModel):
    skill_name: Optional[str] = Field(None, min_length=1, max_length=120)
    category: Optional[str] = Field(None, min_length=2, max_length=80)
    normalized_alias: Optional[List[str]] = None
    description: Optional[str] = None


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_id: int
    skill_name: str
    category: str
    normalized_alias: List[str]
    description: Optional[str] = None


class RoleSkillInput(BaseModel):
    skill_id: int
    req_type: str = Field("REQUIRED", pattern="^(REQUIRED|PREFERRED)$")
    priority_weight: float = Field(1.0, ge=0.1, le=5.0)
    is_foundational: bool = False


class RoleSkillResponse(BaseModel):
    id: int
    skill_id: int
    skill_name: str
    category: str
    req_type: str
    priority_weight: float
    is_foundational: bool


class JobRoleCreate(BaseModel):
    role_title: str = Field(..., min_length=2, max_length=160)
    domain: str = Field(..., min_length=2, max_length=100)
    experience_level: str = Field("Mid-Level", max_length=60)
    description: str = Field(..., min_length=10)
    prerequisites: List[str] = Field(default_factory=list)
    skills: List[RoleSkillInput] = Field(default_factory=list)


class JobRoleUpdate(BaseModel):
    role_title: Optional[str] = Field(None, min_length=2, max_length=160)
    domain: Optional[str] = Field(None, min_length=2, max_length=100)
    experience_level: Optional[str] = Field(None, max_length=60)
    description: Optional[str] = None
    prerequisites: Optional[List[str]] = None
    skills: Optional[List[RoleSkillInput]] = None


class JobRoleResponse(BaseModel):
    role_id: int
    role_title: str
    domain: str
    experience_level: str
    description: str
    prerequisites: List[str]
    faiss_vector_id: Optional[int] = None
    skills: List[RoleSkillResponse] = Field(default_factory=list)


class LearningResourceCreate(BaseModel):
    skill_id: int
    title: str = Field(..., min_length=2, max_length=220)
    provider: str = Field(..., min_length=2, max_length=120)
    resource_type: str = Field("Documentation", max_length=60)
    difficulty_level: str = Field("Beginner", max_length=40)
    estimated_hours: float = Field(4.0, ge=0.5, le=500.0)
    resource_url: str = Field(..., min_length=8)
    description: Optional[str] = None


class LearningResourceUpdate(BaseModel):
    skill_id: Optional[int] = None
    title: Optional[str] = None
    provider: Optional[str] = None
    resource_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours: Optional[float] = None
    resource_url: Optional[str] = None
    description: Optional[str] = None


class LearningResourceResponse(BaseModel):
    res_id: int
    skill_id: int
    skill_name: Optional[str] = None
    title: str
    provider: str
    resource_type: str
    difficulty_level: str
    estimated_hours: float
    resource_url: str
    description: Optional[str] = None
