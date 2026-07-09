# API Reference

Base URL: `/api/v1`. All endpoints except registration, login, and the password
reset/refresh flows require a `Authorization: Bearer <access_token>` header.
Interactive docs are available at `/docs` (Swagger UI) when the server runs.

## Auth (Module 1)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/register` | Create account, returns token + user |
| POST | `/auth/login` | OAuth2 form login (`username` = email) |
| GET  | `/auth/me` | Current user |

## Activity tracking (Module 2)
CRUD under `/workouts`, `/diets`, `/water`, `/weights` (list supports filtering);
`GET /dashboard/summary` for the daily summary.

## Goals, metrics, analytics (Module 3)
| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/goals` | Paginated list (`page`,`size`,`status`) / create |
| GET/PUT/DELETE | `/goals/{id}` | Retrieve / update / delete |
| POST | `/metrics/calculate` | BMI, BMR, recommendations |
| GET | `/analytics/weekly`,`/monthly` | Period summaries |
| GET | `/analytics/workouts`,`/diet`,`/water`,`/weight-progress` | Statistics |
| GET | `/dashboard/overview` | Upgraded dashboard data |

## AI assistant (Module 4)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/ai/workout` | Personalized workout recommendation |
| GET | `/ai/diet` | Personalized diet recommendation |
| GET | `/ai/tips` | Daily + weekly fitness tips |
| GET | `/ai/recommendations` | Combined recommendations, calories, water, rest day |

## Reports (Module 4)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/reports/{period}?format=pdf\|csv\|excel` | `period` = weekly/monthly/yearly |

## Reminders (Module 4)
| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/reminders` | List / create |
| PUT/DELETE | `/reminders/{id}` | Update / delete |
| GET/PUT | `/reminders/settings/me` | Notification settings |

## Profile (Module 4)
| Method | Path | Description |
|--------|------|-------------|
| GET/PUT | `/profile` | View / edit profile |
| POST | `/profile/change-password` | Change password |
| POST | `/profile/picture` | Upload avatar (multipart) |
| DELETE | `/profile` | Delete account |

## Security (Module 4)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/refresh-token` | Issue access+refresh pair |
| POST | `/auth/refresh` | Exchange refresh token (rate-limited) |
| POST | `/auth/request-verification` | Issue email-verification token |
| POST | `/auth/verify-email` | Verify with token |
| POST | `/auth/forgot-password` | Issue reset token (rate-limited) |
| POST | `/auth/reset-password` | Reset with token |

> No email server is configured, so verification/reset endpoints return the token
> in the response for development. Wire up an email provider for production.
> `forgot-password` always returns `200` (with an empty `token` for unknown emails)
> so responses can't be used to enumerate registered accounts.

## Admin (Module 4)
Requires an admin account (`POST /admin/claim` grants the first admin).
| Method | Path | Description |
|--------|------|-------------|
| POST | `/admin/claim` | Become admin if none exists |
| GET | `/admin/users?search=&page=&size=` | Paginated users |
| GET | `/admin/stats` | Aggregate statistics |
| PATCH | `/admin/users/{id}/deactivate`,`/activate` | Toggle active |
| DELETE | `/admin/users/{id}` | Delete user (cascade) |
| GET | `/admin/audit-logs` | Recent audit entries |
