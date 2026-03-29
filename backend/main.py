"""
User Behavior Analytics API
FastAPI backend serving cohort, funnel, and risk analysis data.
"""

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from mock_data import generate_cohort_data, generate_funnel_data, generate_risk_data

app = FastAPI(
    title="User Behavior Analytics API",
    version="1.0.0",
    description="iGaming user behavior analysis platform backend",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "user-analytics-api", "version": "1.0.0"}


@app.get("/api/cohort")
def cohort(
    source: str | None = Query(None, description="Registration source filter"),
    vip_level: int | None = Query(None, description="VIP level filter (0-5)"),
    country: str | None = Query(None, description="Country code filter"),
):
    """Return weekly cohort retention data (Day 1 - Day 30)."""
    data = generate_cohort_data(source=source, vip_level=vip_level, country=country)
    return {"cohorts": data}


@app.get("/api/funnel")
def funnel(
    start_date: str | None = Query(None, description="Period start (YYYY-MM-DD)"),
    end_date: str | None = Query(None, description="Period end (YYYY-MM-DD)"),
):
    """Return conversion funnel metrics."""
    data = generate_funnel_data(start_date=start_date, end_date=end_date)
    return data


@app.get("/api/risk")
def risk(
    min_score: float = Query(0, description="Minimum risk score filter"),
    sort_by: str = Query("risk_score", description="Sort field"),
    order: str = Query("desc", description="Sort order: asc or desc"),
    limit: int = Query(100, description="Page size"),
    offset: int = Query(0, description="Offset for pagination"),
):
    """Return risk-scored user list with pagination."""
    data = generate_risk_data(
        min_score=min_score, sort_by=sort_by, order=order, limit=limit, offset=offset
    )
    return data


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
