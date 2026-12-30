"""ORM model registry for Alembic and SQLAlchemy metadata."""
from app.models.job_role import JobRole, RoleSkill
from app.models.learning_resource import LearningResource
from app.models.recommendation import AuditLog, Bookmark, Recommendation, UserProgress
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.user import User

__all__ = [
    "User",
    "Skill",
    "JobRole",
    "RoleSkill",
    "LearningResource",
    "Resume",
    "Recommendation",
    "UserProgress",
    "Bookmark",
    "AuditLog",
]
