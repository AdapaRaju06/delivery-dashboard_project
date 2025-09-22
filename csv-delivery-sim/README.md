# CSV Delivery — Delivery Simulation & KPI Dashboard

**Overview**
This is a full-stack sample project that simulates delivery operations and computes KPIs based on company rules.

- Backend: Flask + SQLAlchemy (supports PostgreSQL via DATABASE_URL or defaults to SQLite for local run)
- Frontend: React
- CSV seed data included

Quick local setup (development)

1. Backend
```
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # edit DATABASE_URL to point to Postgres in production
python app.py
```

2. Frontend
```
cd frontend
npm install
npm start
```

API Endpoints:
- GET /api/drivers
- POST /api/drivers
- GET/PUT/DELETE /api/drivers/<id>
- GET /api/routes
- POST /api/routes
- POST /api/simulate

