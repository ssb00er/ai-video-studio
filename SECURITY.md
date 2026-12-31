# Security assessment

Scope: this demo only, running locally. Method: manual `curl` requests and code review.

## Attack surface
| Asset | Route or location | Access |
|---|---|---|
| Web page | `/`, `/config.js` | Public |
| Generate, job status | `/api/generate`, `/api/jobs/{id}` | Token |
| Admin job list | `/api/admin/jobs` | Admin token |
| Health, metrics | `/api/health`, `/metrics` | Public |
| API docs (framework default) | `/docs`, `/openapi.json` | Public |
| Database, queue | Compose network | No published port |

No third-party integrations and no file storage.

## Findings register
Owners are fictional roles.

| ID | Severity | Asset | Finding and evidence | Business impact | Fix | Owner | Retest |
|---|---|---|---|---|---|---|---|
| F1 | Critical | Generate, job status | A user ID header was accepted as identity. `202` with no password | Anyone knowing an ID could spend that user's credits | Bearer tokens, stored hashed | Backend | Fixed: `401` without a token |
| F2 | High | All API routes | No rate limiting | Scraping, queue flooding | Edge rate limit and bot challenge | DevOps | Open |
| F3 | Medium | `/metrics` | Readable without login (code review) | Exposes traffic and job counts | Block at edge or internal port | DevOps | Open |
| F4 | Low | `/docs`, `/openapi.json` | Framework default, enabled (code review) | Helps attackers map the API | Disable outside development | Backend | Open |
| F5 | Medium | Database | App connects as the owner role; no Row Level Security | One query bug could expose all users' data | Least-privilege role and RLS | Backend | Open |
| F6 | Medium | Dependencies, image | No vulnerability scanning; version ranges not locked | Known flaws could ship | pip-audit, Trivy, lock file | DevOps | Open |

## Authorization tests
| Test | Expected | Result |
|---|---|---|
| Owner reads own job | 200 | Pass |
| Another user reads that job | 404 | Pass |
| Normal user opens admin list | 403 | Pass |

## Risk heatmap (open items)
| Likelihood \ Impact | Low | Medium | High |
|---|---|---|---|
| High | 🟨 F4 | 🟧 F3 | 🟥 F2 |
| Medium |  | 🟧 F6 |  |
| Low |  |  | 🟧 F5 |

## CI/CD security
A GitHub Actions workflow runs gitleaks on push and pull request. A failed run does not block a release unless branch protection requires it, which is not configured. Planned gates: block on secrets and critical vulnerabilities; warn on lower severities.

## Edge controls (not completed)
A WAF and rate limiter can slow bulk requests and block known patterns. They cannot fix authorization bugs or reliably stop a slow scraper using a valid account.