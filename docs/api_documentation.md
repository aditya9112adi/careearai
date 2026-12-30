# REST API Reference

Interactive OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs` when the backend server is running.

## Primary Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | Public | Server health status |
| `POST` | `/api/v1/auth/register` | Public | Register candidate account |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and receive JWT |
| `GET` | `/api/v1/auth/me` | Bearer | Current user profile |
| `PUT` | `/api/v1/auth/me` | Bearer | Update user profile |
| `GET` | `/api/v1/dashboard/candidate` | Bearer | Aggregated live candidate dashboard |
| `POST` | `/api/v1/resumes/upload` | Bearer | Upload PDF/DOCX resume for full analysis |
| `GET` | `/api/v1/resumes` | Bearer | List candidate's resume upload history |
| `GET` | `/api/v1/resumes/{id}` | Owner/Admin | Resume detail & structured profile |
| `GET` | `/api/v1/resumes/{id}/eval` | Owner/Admin | Resume completeness evaluation breakdown |
| `PUT` | `/api/v1/resumes/{id}/profile` | Owner/Admin | Save edited profile & recalculate matches |
| `GET` | `/api/v1/resumes/compare/{old_id}/{new_id}` | Owner/Admin | Compare two resume versions |
| `GET` | `/api/v1/resumes/{id}/report` | Owner/Admin | Download PDF career advisory report |
| `DELETE` | `/api/v1/resumes/{id}` | Owner/Admin | Delete resume and stored file |
| `GET` | `/api/v1/skills` | Public | List canonical skill taxonomy |
| `GET` | `/api/v1/careers/roles` | Public | List curated job roles |
| `POST` | `/api/v1/careers/recommend` | Owner/Admin | Generate top-K semantic recommendations |
| `GET` | `/api/v1/careers/recommendations/resume/{id}` | Owner/Admin | List recommendations for a resume |
| `GET` | `/api/v1/careers/recommendations/{rec_id}` | Owner/Admin | Full skill-gap matrix & XAI details |
| `POST` | `/api/v1/careers/compare` | Owner/Admin | Compare 2–4 career roles |
| `GET` | `/api/v1/learning/roadmap/{rec_id}` | Owner/Admin | Sequential learning roadmap |
| `GET` / `POST` | `/api/v1/learning/progress` | Bearer | View or toggle completed resources/skills |
| `GET` / `POST` | `/api/v1/bookmarks` / `/toggle` | Bearer | List or toggle role/resource bookmarks |
| `GET` | `/api/v1/admin/analytics` | Admin | Platform analytics & vector index status |
| `GET` / `PATCH` | `/api/v1/admin/users` | Admin | List / activate / deactivate users |
| `POST` / `PUT` / `DELETE` | `/api/v1/admin/roles` | Admin | Manage roles & sync vector index |
| `POST` / `PUT` / `DELETE` | `/api/v1/admin/skills` | Admin | Manage canonical skill taxonomy |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/v1/admin/resources` | Admin | Manage learning resources |
| `GET` / `POST` | `/api/v1/admin/index/status` / `/rebuild` | Admin | Manage FAISS/vector index |
| `GET` | `/api/v1/admin/logs` | Admin | View PII-free audit logs |
