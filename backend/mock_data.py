"""
Mock data generators for user behavior analytics.
Produces realistic iGaming user patterns for cohort, funnel, and risk analysis.
"""

import random
import math
from datetime import datetime, timedelta
from typing import Any

random.seed(42)

# --- Constants ---
COUNTRIES = ["CN", "VN", "TH", "PH", "ID", "MY", "KR", "JP", "IN", "BR"]
COUNTRY_WEIGHTS = [0.25, 0.15, 0.12, 0.10, 0.08, 0.07, 0.06, 0.06, 0.06, 0.05]
REG_SOURCES = ["organic", "paid_search", "social_media", "affiliate", "referral"]
REG_SOURCE_WEIGHTS = [0.20, 0.30, 0.20, 0.20, 0.10]
VIP_LEVELS = [0, 1, 2, 3, 4, 5]
VIP_WEIGHTS = [0.40, 0.25, 0.15, 0.10, 0.06, 0.04]

RISK_FACTORS = [
    "velocity_spike",
    "amount_pattern_anomaly",
    "device_fingerprint_mismatch",
    "geo_ip_conflict",
    "multiple_accounts_same_device",
    "deposit_withdrawal_ratio",
    "session_time_anomaly",
    "bonus_abuse_pattern",
    "self_exclusion_bypass",
    "third_party_funding",
]


def _weighted_choice(items: list, weights: list) -> Any:
    return random.choices(items, weights=weights, k=1)[0]


# --- User Pool ---
def generate_users(n: int = 600) -> list[dict]:
    """Generate a pool of mock users with realistic iGaming profiles."""
    base_date = datetime(2025, 6, 1)
    users = []
    for i in range(n):
        reg_date = base_date + timedelta(days=random.randint(0, 210))
        country = _weighted_choice(COUNTRIES, COUNTRY_WEIGHTS)
        source = _weighted_choice(REG_SOURCES, REG_SOURCE_WEIGHTS)
        vip = _weighted_choice(VIP_LEVELS, VIP_WEIGHTS)

        # Higher VIP -> higher deposits
        base_deposit = random.uniform(50, 500) * (1 + vip * 0.8)
        total_deposits = round(base_deposit * random.uniform(1, 20 + vip * 10), 2)
        deposit_count = random.randint(1, 5 + vip * 8)
        last_deposit_days_ago = random.randint(0, 60)
        last_deposit = (datetime.now() - timedelta(days=last_deposit_days_ago)).strftime(
            "%Y-%m-%d"
        )

        users.append(
            {
                "user_id": f"U{100000 + i}",
                "registration_date": reg_date.strftime("%Y-%m-%d"),
                "registration_week": reg_date.strftime("%Y-W%W"),
                "country": country,
                "registration_source": source,
                "vip_level": vip,
                "total_deposits": total_deposits,
                "deposit_count": deposit_count,
                "last_deposit": last_deposit,
            }
        )
    return users


USERS = generate_users(600)


# --- Cohort Retention ---
def generate_cohort_data(
    source: str | None = None,
    vip_level: int | None = None,
    country: str | None = None,
) -> list[dict]:
    """
    Generate weekly cohort retention data (Day 1 - Day 30).
    Retention follows a realistic decay curve with some noise.
    """
    filtered = USERS
    if source:
        filtered = [u for u in filtered if u["registration_source"] == source]
    if vip_level is not None:
        filtered = [u for u in filtered if u["vip_level"] == vip_level]
    if country:
        filtered = [u for u in filtered if u["country"] == country]

    # Group by registration week
    weeks: dict[str, list] = {}
    for u in filtered:
        w = u["registration_week"]
        weeks.setdefault(w, []).append(u)

    sorted_weeks = sorted(weeks.keys())[-12:]  # last 12 weeks

    cohorts = []
    for week in sorted_weeks:
        cohort_size = len(weeks[week])
        # Base retention curve: exponential decay with VIP boost
        avg_vip = sum(u["vip_level"] for u in weeks[week]) / max(cohort_size, 1)
        base_d1 = min(0.75 + avg_vip * 0.03, 0.95)

        retention = {}
        for day in range(1, 31):
            # Decay with some randomness
            rate = base_d1 * math.exp(-0.08 * day) + random.uniform(-0.03, 0.03)
            rate = max(0.01, min(rate, 1.0))
            retention[f"day_{day}"] = round(rate * 100, 1)

        cohorts.append(
            {
                "week": week,
                "cohort_size": cohort_size,
                "retention": retention,
            }
        )

    return cohorts


# --- Funnel ---
def generate_funnel_data(
    start_date: str | None = None, end_date: str | None = None
) -> dict:
    """
    Generate funnel metrics: Visit -> Register -> First Deposit -> Second Deposit -> VIP.
    """
    # Use date range to seed slight variation
    seed_offset = 0
    if start_date:
        try:
            dt = datetime.strptime(start_date, "%Y-%m-%d")
            seed_offset = dt.toordinal() % 100
        except ValueError:
            pass

    r = random.Random(42 + seed_offset)

    visits = r.randint(80000, 150000)
    reg_rate = r.uniform(0.08, 0.15)
    dep1_rate = r.uniform(0.25, 0.45)
    dep2_rate = r.uniform(0.30, 0.55)
    vip_rate = r.uniform(0.10, 0.25)

    registers = int(visits * reg_rate)
    first_deposit = int(registers * dep1_rate)
    second_deposit = int(first_deposit * dep2_rate)
    vip_upgrade = int(second_deposit * vip_rate)

    steps = [
        {
            "step": "Visit",
            "count": visits,
            "conversion_rate": 100.0,
            "dropoff_rate": 0.0,
        },
        {
            "step": "Register",
            "count": registers,
            "conversion_rate": round(registers / visits * 100, 2),
            "dropoff_rate": round((1 - registers / visits) * 100, 2),
        },
        {
            "step": "First Deposit",
            "count": first_deposit,
            "conversion_rate": round(first_deposit / registers * 100, 2),
            "dropoff_rate": round((1 - first_deposit / registers) * 100, 2),
        },
        {
            "step": "Second Deposit",
            "count": second_deposit,
            "conversion_rate": round(second_deposit / first_deposit * 100, 2),
            "dropoff_rate": round((1 - second_deposit / first_deposit) * 100, 2),
        },
        {
            "step": "VIP",
            "count": vip_upgrade,
            "conversion_rate": round(vip_upgrade / second_deposit * 100, 2),
            "dropoff_rate": round((1 - vip_upgrade / second_deposit) * 100, 2),
        },
    ]

    overall_rate = round(vip_upgrade / visits * 100, 4)

    return {"steps": steps, "overall_conversion": overall_rate, "total_visits": visits}


# --- Risk Scoring ---
def _compute_risk(user: dict) -> dict:
    """Compute a risk score with factor breakdown for a user."""
    r = random.Random(hash(user["user_id"]))
    factors = []
    score = 0.0

    # Velocity spike: many deposits in short time
    if user["deposit_count"] > 20:
        weight = min(r.uniform(15, 30), 30)
        score += weight
        factors.append(
            {
                "factor": "velocity_spike",
                "label": "Deposit Velocity Spike",
                "weight": round(weight, 1),
                "detail": f"{user['deposit_count']} deposits detected",
            }
        )

    # Amount pattern anomaly: round numbers or structured amounts
    if user["total_deposits"] > 5000:
        weight = r.uniform(10, 25)
        score += weight
        factors.append(
            {
                "factor": "amount_pattern_anomaly",
                "label": "Amount Pattern Anomaly",
                "weight": round(weight, 1),
                "detail": f"Total deposits ${user['total_deposits']:,.2f}",
            }
        )

    # Device fingerprint mismatch
    if r.random() < 0.15:
        weight = r.uniform(20, 35)
        score += weight
        factors.append(
            {
                "factor": "device_fingerprint_mismatch",
                "label": "Device Fingerprint Mismatch",
                "weight": round(weight, 1),
                "detail": f"{r.randint(2, 5)} distinct devices in 24h",
            }
        )

    # Geo-IP conflict
    if r.random() < 0.10:
        weight = r.uniform(15, 25)
        score += weight
        conflict_country = r.choice(
            [c for c in COUNTRIES if c != user["country"]]
        )
        factors.append(
            {
                "factor": "geo_ip_conflict",
                "label": "Geo-IP Conflict",
                "weight": round(weight, 1),
                "detail": f"Registered {user['country']}, login from {conflict_country}",
            }
        )

    # Multiple accounts same device
    if r.random() < 0.08:
        weight = r.uniform(20, 30)
        score += weight
        factors.append(
            {
                "factor": "multiple_accounts_same_device",
                "label": "Multi-Account Same Device",
                "weight": round(weight, 1),
                "detail": f"{r.randint(2, 4)} accounts on device #{r.randint(1000,9999)}",
            }
        )

    # Bonus abuse
    if r.random() < 0.12:
        weight = r.uniform(10, 20)
        score += weight
        factors.append(
            {
                "factor": "bonus_abuse_pattern",
                "label": "Bonus Abuse Pattern",
                "weight": round(weight, 1),
                "detail": f"{r.randint(5, 15)} bonus claims in 7 days",
            }
        )

    # Session time anomaly
    if r.random() < 0.07:
        weight = r.uniform(5, 15)
        score += weight
        factors.append(
            {
                "factor": "session_time_anomaly",
                "label": "Session Time Anomaly",
                "weight": round(weight, 1),
                "detail": f"Avg session {r.randint(12, 36)}h (bot-like)",
            }
        )

    # Add some base noise
    noise = r.uniform(0, 10)
    score += noise

    final_score = min(round(score, 1), 100.0)

    return {
        "user_id": user["user_id"],
        "risk_score": final_score,
        "risk_level": (
            "critical"
            if final_score >= 75
            else "high" if final_score >= 50 else "medium" if final_score >= 25 else "low"
        ),
        "risk_factors": factors,
        "total_deposits": user["total_deposits"],
        "deposit_count": user["deposit_count"],
        "last_deposit": user["last_deposit"],
        "registration_date": user["registration_date"],
        "country": user["country"],
        "vip_level": user["vip_level"],
    }


def generate_risk_data(
    min_score: float = 0,
    sort_by: str = "risk_score",
    order: str = "desc",
    limit: int = 100,
    offset: int = 0,
) -> dict:
    """Generate risk-scored user list with filtering and pagination."""
    scored = [_compute_risk(u) for u in USERS]

    if min_score > 0:
        scored = [s for s in scored if s["risk_score"] >= min_score]

    reverse = order == "desc"
    scored.sort(key=lambda x: x.get(sort_by, 0), reverse=reverse)

    total = len(scored)
    page = scored[offset : offset + limit]

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "users": page,
    }
