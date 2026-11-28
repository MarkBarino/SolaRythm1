# SolaRythm

SolaRythm is a Django 6.x web application for residential solar energy monitoring and telemetry tracking, backed by PostgreSQL on Supabase.

## Core Features (PD2 Vertical Slice)
- **Authentication & Role-Based Access:** User registration, login/logout, and restricted Admin Panel access.
- **Solar System Management (`SolarSystem`):** Full CRUD operations for residential solar installations with validation enforcing at most one active system per user (`BR-03`).
- **Energy Telemetry Logging (`EnergyTelemetry`):** Full CRUD operations for timestamped solar generation, household consumption, battery level, and grid usage readings with automatic power source derivation (`SOLAR`, `GRID`, or `BATTERY`).

## Local Setup Instructions
1. Clone the repository and create a virtual environment:
   ```bash
   git clone [https://github.com/MarkBarino/SolaRythm1.git](https://github.com/MarkBarino/SolaRythm1.git)
   cd SolaRythm1
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt