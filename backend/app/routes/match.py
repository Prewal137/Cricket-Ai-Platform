from fastapi import APIRouter
from app.services.api_service import (
    fetch_intelligent_matches,
    fetch_scorecard,
    fetch_match_summary,
    fetch_recent_matches,
    fetch_home_feed
)

router = APIRouter()

@router.get("/matches")
def get_matches():
    return fetch_intelligent_matches()

@router.get("/scorecard/{match_id}")
def get_scorecard(match_id: int):
    return fetch_scorecard(match_id)

@router.get("/summary/{match_id}")
def get_summary(match_id: int):
    val = fetch_match_summary(match_id)
    if val is None:
        return {"error": "Scorecard missing or invalid"}
    return val

@router.get("/live-summary")
def get_live_summary():
    feed = fetch_home_feed()
    if isinstance(feed, dict) and "error" not in feed:
        if feed.get("live_summary"):
            return feed["live_summary"]
    return {"error": "No live match found"}

@router.get("/recent")
def get_recent_matches():
    return fetch_recent_matches()

@router.get("/home-feed")
def home_feed():
    return fetch_home_feed()
