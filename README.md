# SolaRythm

**Live Deployment:** https://solarythm1.onrender.com  
**GitHub Repository:** https://github.com/MarkBarino/SolaRythm1

SolaRythm is a Django 6.1 web application for residential solar energy monitoring, electricity cost calculation, and telemetry tracking, backed by PostgreSQL on Supabase and deployed on Render.

---

## Core & Implemented Features
- **Authentication & Role-Based Access (`accounts/`):** User registration, login/logout, profile view/edit (`/accounts/profile/`), and role-restricted Admin Panel access (`/admin-panel/`).
- **Solar System Management (`SolarSystem`):** Full CRUD operations for residential solar installations supporting system types (`ON_GRID`, `OFF_GRID`, `HYBRID`), electricity rate per kWh, and multi-currency billing (`PHP`, `USD`, `EUR`, etc.), enforcing at most one active system per user (`BR-03`).
- **Energy Telemetry Logging (`EnergyTelemetry`):** Full CRUD operations for timestamped solar generation, household consumption, battery level, grid usage, and telemetry input methods (`MANUAL`, `SMART_METER`, `INVERTER_API`), with automatic power source derivation (`SOLAR`, `GRID`, or `BATTERY`).
- **Security Hardening & Automated Tests:** Production configuration (`DEBUG=False`), custom `404.html` and `500.html` error templates, owner-scoped object queries, and automated unit tests (`dashboard/tests.py`).

---

## Test Accounts (Per Role)
| Role | Username | Password |
| user | ashly | ashly123. |
| admin| markandreibarino | Pao2barino.
| **Administrator** | `<markandreibarino>` | `<Pao2barino.>` |
| **Student / Residential User** | `ashly` | `<ashly123.s>` |

---

## Deployment Steps Followed (Render + Supabase PostgreSQL)
1. **Database Setup (Supabase):** Created a hosted PostgreSQL database on Supabase and applied all Django migrations (`accounts` and `dashboard` `0001`–`0005`).
2. **Production Configuration (`deploy/production-settings`):**
   - Installed `gunicorn` and `whitenoise` and froze dependencies to `requirements.txt`.
   - Configured `SolaRythm1/settings.py` to read `SECRET_KEY`, `DEBUG`, `DB_*`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS` from environment variables.
   - Added `WhiteNoiseMiddleware` and `CompressedManifestStaticFilesStorage` (`STATIC_ROOT = BASE_DIR / "staticfiles"`) plus HTTPS proxy security headers (`SECURE_PROXY_SSL_HEADER`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`).
   - Created `build.sh` to run `pip install -r requirements.txt`, `python manage.py collectstatic --no-input`, and `python manage.py migrate`.
3. **Cloud Hosting (Render):**
   - Connected the public GitHub repository (`MarkBarino/SolaRythm1`, branch `main`) to a Render Python 3 Web Service.
   - Set **Build Command** to `./build.sh` and **Start Command** to `gunicorn SolaRythm1.wsgi:application`.
   - Configured production environment variables (`DEBUG=False`, `SECRET_KEY`, Supabase `DB_*` credentials, `ALLOWED_HOSTS=.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://*.onrender.com`) and verified public HTTPS access, role logins, and custom `404` handling.

---

## Local Setup & Testing
1. Clone the repository and activate a virtual environment:
   ```bash
   git clone [https://github.com/MarkBarino/SolaRythm1.git](https://github.com/MarkBarino/SolaRythm1.git)
   cd SolaRythm1
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt