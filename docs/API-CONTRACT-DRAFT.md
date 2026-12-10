# Academy API contract – draft for backend phase

Base path: `/api/v1/`

| Resource | Endpoint | Purpose |
|---|---|---|
| Categories | `GET /categories/` | Public, hierarchical course categories |
| Courses | `GET /courses/` | Paginated catalog with search and filters |
| Course detail | `GET /courses/{id}/` | Full public course information |
| Instructors | `GET /instructors/` | Paginated instructor directory |
| Instructor detail | `GET /instructors/{id}/` | Public instructor profile and published courses |
| Enrollment | `POST /enrollments/` | Request enrollment after permission/payment checks |
| My enrollments | `GET /me/enrollments/` | Authenticated learner's courses |
| Curriculum | `GET /courses/{id}/curriculum/` | Sections and lesson metadata, permission-aware |
| Progress | `PUT /lessons/{id}/progress/` | Save learner progress |
| Reviews | `GET/POST /courses/{id}/reviews/` | Read and eligible learner review submission |

Draft only: finalize serializer fields, pagination shape, filters, status codes, authentication, and permissions together with the Django models before wiring production UI.
