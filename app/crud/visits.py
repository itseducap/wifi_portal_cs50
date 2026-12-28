from sqlalchemy import select, and_, or_ , func, JSON, insert
from app.models.lead import Lead
from app.models.visit import Visit
from datetime import datetime, timedelta, timezone, time
from zoneinfo import ZoneInfo

# AI made the constants
SAO_PAULO = ZoneInfo("America/Sao_Paulo")
UTC = timezone.utc

def lead_visits_query(lead_id: int, user_id: int):
    stmt = (select(
        Visit.created_at,
        Visit.ssid
    ).join(Lead)
    .where(
        Lead.id == lead_id,
        Lead.user_id == user_id
    )
)
    return stmt

def count_total_visits(user_id: int):
    stmt = select(func.count(Visit.id)).join(Lead).where(Lead.user_id == user_id)
    return stmt

def count_visits_today(user_id: int):
    # AI helped with timezone conversion
    now_local = datetime.now(SAO_PAULO)
    today_start_local= datetime.combine(now_local.date(), time.min, tzinfo= SAO_PAULO)
    today_start_utc = today_start_local.astimezone(UTC).replace(tzinfo=None)
    now_utc = now_local.astimezone(UTC).replace(tzinfo=None)
    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= today_start_utc,
            Visit.created_at <= now_utc
        )
    )
    return stmt 

def count_visits_by_day_of_week(user_id: int, day: int):
    now_local = datetime.now(SAO_PAULO)
    today_start_local= datetime.combine(now_local.date(), time.min, tzinfo= SAO_PAULO)

    week_start_local = (today_start_local - timedelta(days=now_local.weekday()))

    day_start_local = week_start_local + timedelta(days=day)
    day_end_local = week_start_local + timedelta(days=day+1)

    day_start_utc = day_start_local.astimezone(UTC).replace(tzinfo=None)
    day_end_utc = day_end_local.astimezone(UTC).replace(tzinfo=None)
    
    
    
    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= day_start_utc,
            Visit.created_at < day_end_utc
        )
    )
    return stmt

def count_visits_by_day_of_month(user_id: int, day: int):
    now_local = datetime.now(SAO_PAULO)
    now_utc = now_local.astimezone(UTC).replace(tzinfo=None)

    today_start_local= datetime.combine(now_local.date(), time.min, tzinfo= SAO_PAULO)

    month_start_local = today_start_local.replace(day=1)

    day_start_local = month_start_local + timedelta(days=day)
    day_end_local = month_start_local + timedelta(days=day+1)

    day_start_utc = day_start_local.astimezone(UTC).replace(tzinfo=None)
    day_end_utc = day_end_local.astimezone(UTC).replace(tzinfo=None)

    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= day_start_utc,
            Visit.created_at < day_end_utc
        )
    )
    return stmt

def count_visits_by_month_of_year(user_id: int, month: int):
    now_local = datetime.now(SAO_PAULO)

    today_start_local= datetime.combine(now_local.date(), time.min, tzinfo= SAO_PAULO)

    month_start_local = today_start_local.replace(day=1, month=month)
    if month == 12:
        month_end_local = month_start_local.replace(
            year=month_start_local.year + 1,
            month=1,
        )
    else:
        month_end_local = month_start_local.replace(month=month + 1)

    month_start_utc = month_start_local.astimezone(UTC).replace(tzinfo=None)
    month_end_utc = month_end_local.astimezone(UTC).replace(tzinfo=None)

    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= month_start_utc,
            Visit.created_at < month_end_utc
        )
    )
    return stmt

def count_visits_by_hour(user_id: int, hour: int):
    now_local = datetime.now(SAO_PAULO)

    hour_start_local = now_local.replace(hour=hour, minute=0, second=0, microsecond=0)
    hour_end_local = hour_start_local + timedelta(hours=1)

    hour_start_utc = hour_start_local.astimezone(UTC).replace(tzinfo=None)
    hour_end_utc = hour_end_local.astimezone(UTC).replace(tzinfo=None)

    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= hour_start_utc,
            Visit.created_at < hour_end_utc
        )
    )
    return stmt

def count_visits_week(user_id: int):
    # AI helped me with timedelta and timezone conversion
    now_local = datetime.now(SAO_PAULO)
    now_utc = now_local.astimezone(UTC).replace(tzinfo=None)
    today_start_local= datetime.combine(now_local.date(), time.min, tzinfo= SAO_PAULO)
    start_week_local = (today_start_local - timedelta(days=now_local.weekday()))
    start_week_utc = start_week_local.astimezone(UTC).replace(tzinfo=None)
    stmt = select(func.count(Visit.id)).join(Lead).where(
        and_(
            Lead.user_id == user_id,
            Visit.created_at >= start_week_utc,
            Visit.created_at <= now_utc
        )
    )
    return stmt
