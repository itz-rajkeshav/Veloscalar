from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from db.ConnectPostgress import get_db
from db.queries import get_total_events, get_events_per_user, get_most_active_users

router = APIRouter()


class AnalyticsResponse(BaseModel):
    total_events: int
    events_per_user: dict[str, int]
    most_active_users: list[dict]


@router.get("/analytics")
async def get_analytics(
    db: Session = Depends(get_db),
    from_: Optional[date] = Query(None, alias="from"),
    to: Optional[date] = Query(None),
) -> AnalyticsResponse:
    total = get_total_events(db, from_, to)
    events_per_user = get_events_per_user(db, from_, to)
    most_active_users = get_most_active_users(events_per_user)

    return AnalyticsResponse(
        total_events=total,
        events_per_user=events_per_user,
        most_active_users=most_active_users,
    )
