# Database Schema

All models are defined in `backend/app/models/` and use PostgreSQL `JSONB` (with SQLite `JSON` fallback for local dev).

- **users**: `user_id (UUID PK)`, `full_name`, `email (UNIQUE)`, `password_hash`, `role`, `headline`, `location`, `bio`, `is_active`, `created_at`, `updated_at`.
- **skills**: `skill_id (PK)`, `skill_name (UNIQUE)`, `category`, `normalized_alias (JSONB)`, `description`.
- **job_roles**: `role_id (PK)`, `role_title (UNIQUE)`, `domain`, `experience_level`, `description`, `prerequisites (JSONB)`, `faiss_vector_id (UNIQUE)`, `created_at`, `updated_at`.
- **role_skills**: `id (PK)`, `role_id (FK -> job_roles)`, `skill_id (FK -> skills)`, `req_type (REQUIRED|PREFERRED)`, `priority_weight`, `is_foundational`. Unique constraint on `(role_id, skill_id)`.
- **learning_resources**: `res_id (PK)`, `skill_id (FK -> skills)`, `title`, `provider`, `resource_type`, `difficulty_level`, `estimated_hours`, `resource_url`, `description`.
- **resumes**: `resume_id (UUID PK)`, `user_id (FK -> users)`, `original_filename`, `file_path`, `mime_type`, `file_size`, `parsed_text`, `structured_profile (JSONB)`, `eval_score`, `eval_details (JSONB)`, `extraction_method`, `ocr_required`, `status`, `version_number`, `uploaded_at`.
- **recommendations**: `rec_id (UUID PK)`, `resume_id (FK -> resumes)`, `role_id (FK -> job_roles)`, `cosine_score`, `match_source`, `gap_summary (JSONB)`, `xai_reasons (JSONB)`, `generated_at`.
- **user_progress**: `id (PK)`, `user_id (FK -> users)`, `skill_id (FK nullable)`, `res_id (FK nullable)`, `item_type`, `status`, `completed_at`.
- **bookmarks**: `id (PK)`, `user_id (FK -> users)`, `item_type (ROLE|RESOURCE)`, `item_id`, `created_at`. Unique constraint on `(user_id, item_type, item_id)`.
- **audit_logs**: `id (PK)`, `user_id (FK nullable)`, `event_type`, `resource_id`, `details (JSONB)`, `created_at`.
