from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timezone
from typing import Optional

from db.models import Event


def get_total_events(db: Session, from_date: Optional[date] = None, to_date: Optional[date] = None) -> int:
    q = db.query(Event)

    if from_date:
        q = q.filter(Event.timestamp >= datetime(from_date.year, from_date.month, from_date.day, tzinfo=timezone.utc))
    if to_date:
        q = q.filter(Event.timestamp <= datetime(to_date.year, to_date.month, to_date.day, 23, 59, 59, tzinfo=timezone.utc))

    return q.count()


def get_events_per_user(db: Session, from_date: Optional[date] = None, to_date: Optional[date] = None) -> dict[str, int]:
    """Get event count grouped by user."""
    q = db.query(Event)

    if from_date:
        q = q.filter(Event.timestamp >= datetime(from_date.year, from_date.month, from_date.day, tzinfo=timezone.utc))
    if to_date:
        q = q.filter(Event.timestamp <= datetime(to_date.year, to_date.month, to_date.day, 23, 59, 59, tzinfo=timezone.utc))
# queries event inside it only want user id and count id as cnt grp by user_id
    rows = q.with_entities(Event.user_id, func.count(Event.id).label("cnt")).group_by(Event.user_id).all()
    return {row.user_id: row.cnt for row in rows}


def get_most_active_users(events_per_user: dict[str, int], limit: int = 10) -> list[dict]:
    return sorted(
        [{"user_id": user_id, "event_count": count} 
         for user_id, count in events_per_user.items()],
        key=lambda x: x["event_count"],
        reverse=True,#reverse bcz sort in ascending order
    )[:limit]#return only limit 
