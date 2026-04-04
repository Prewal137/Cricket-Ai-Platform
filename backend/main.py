from fastapi import FastAPI
import requests
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

API_KEY = os.getenv("API_KEY")

app = FastAPI()

def get_match_summary(match_id):
    url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/hscard"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    response = requests.get(url, headers=headers)
    data = response.json()

    try:
        innings1 = data["scorecard"][0]
        innings2 = data["scorecard"][1]

        top_batsman = max(innings1["batsman"], key=lambda x: x["runs"])
        top_bowler = max(innings2["bowler"], key=lambda x: x["wickets"])

        return {
            "team1": innings1["batteamname"],
            "team2": innings2["batteamname"],
            "score1": f'{innings1["score"]}/{innings1["wickets"]}',
            "score2": f'{innings2["score"]}/{innings2["wickets"]}',
            "result": data.get("status"),
            "top_batsman": top_batsman["name"],
            "top_score": top_batsman["runs"],
            "top_bowler": top_bowler["name"],
            "wickets": top_bowler["wickets"]
        }

    except:
        return None

# ✅ Test route
@app.get("/")
def home():
    return {"message": "Cricket AI Backend Running 🚀"}


# ✅ 1. Get live matches (gives match IDs)
@app.get("/matches")
def get_matches():
    url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers)
        data = response.json()

        matches = []

        # Extract useful info
        for match_type in data.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    match_info = match.get("matchInfo", {})

                    matches.append({
                        "match_id": match_info.get("matchId"),
                        "team1": match_info.get("team1", {}).get("teamName"),
                        "team2": match_info.get("team2", {}).get("teamName"),
                        "status": match_info.get("status"),
                        "venue": match_info.get("venueInfo", {}).get("ground"),
                        "start_time": match_info.get("startDate")
                    })

        return {"matches": matches}

    except Exception as e:
        return {"error": str(e)}


# ✅ 2. Get scorecard using match_id
@app.get("/scorecard/{match_id}")
def get_scorecard(match_id: int):
    url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/hscard"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers)
        data = response.json()

        return data

    except Exception as e:
        return {"error": str(e)}


# ✅ 3. Get match summary
@app.get("/summary/{match_id}")
def get_summary(match_id: int):
    url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/hscard"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers)
        data = response.json()

        innings1 = data["scorecard"][0]
        innings2 = data["scorecard"][1]

        top_batsman = max(innings1["batsman"], key=lambda x: x["runs"])
        top_bowler = max(innings2["bowler"], key=lambda x: x["wickets"])

        return {
            "team1": innings1["batteamname"],
            "team2": innings2["batteamname"],
            "score1": f'{innings1["score"]}/{innings1["wickets"]}',
            "score2": f'{innings2["score"]}/{innings2["wickets"]}',
            "result": data["status"],
            "top_batsman": top_batsman["name"],
            "top_score": top_batsman["runs"],
            "top_bowler": top_bowler["name"],
            "wickets": top_bowler["wickets"]
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/live-summary")
def live_summary():
    # Step 1: get matches
    url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers)
        data = response.json()

        # Step 2: extract first match_id
        match_id = None

        # Step 1: Try LIVE match
        for match_type in data.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})

                    if info.get("state") == "In Progress":
                        match_id = info.get("matchId")
                        break

                if match_id:
                    break
            if match_id:
                break

        # Step 2: FALLBACK → pick first match if no live
        if not match_id:
            for match_type in data.get("typeMatches", []):
                for series in match_type.get("seriesMatches", []):
                    series_wrapper = series.get("seriesAdWrapper")
                    if not series_wrapper:
                        continue

                    matches = series_wrapper.get("matches", [])
                    if matches:
                        match_id = matches[0]["matchInfo"]["matchId"]
                        break

                if match_id:
                    break

        if not match_id:
            return {"error": "No live match found"}

        # Step 3: call your summary logic
        score_url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/hscard"
        score_response = requests.get(score_url, headers=headers)
        score_data = score_response.json()

        innings1 = score_data["scorecard"][0]
        innings2 = score_data["scorecard"][1]

        top_batsman = max(innings1["batsman"], key=lambda x: x["runs"])
        top_bowler = max(innings2["bowler"], key=lambda x: x["wickets"])

        return {
            "match_id": match_id,
            "team1": innings1["batteamname"],
            "team2": innings2["batteamname"],
            "score1": f'{innings1["score"]}/{innings1["wickets"]}',
            "score2": f'{innings2["score"]}/{innings2["wickets"]}',
            "top_batsman": top_batsman["name"],
            "top_score": top_batsman["runs"],
            "top_bowler": top_bowler["name"],
            "wickets": top_bowler["wickets"]
        }
    except Exception as e:
        return {"error": str(e)}


# ✅ 5. Get recent matches
@app.get("/recent")
def get_recent_matches():
    url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/recent"

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers)
        data = response.json()

        matches = []

        for match_type in data.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})

                    matches.append({
                        "match_id": info.get("matchId"),
                        "team1": info.get("team1", {}).get("teamName"),
                        "team2": info.get("team2", {}).get("teamName"),
                        "status": info.get("status"),
                        "series": info.get("seriesName")
                    })

        return {"matches": matches}
    except Exception as e:
        return {"error": str(e)}


# ✅ 6. Get home feed (Live, Recent, Upcoming)
@app.get("/home-feed")
def home_feed():
    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
    }

    try:
        # -------- 1. LIVE MATCH --------
        live_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
        live_res = requests.get(live_url, headers=headers).json()

        live_match = None

        for match_type in live_res.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})
                    state = info.get("state", "")
                    status = info.get("status", "").lower()

                    if state == "In Progress" or "live" in status:
                        live_match = {
                            "match_id": info.get("matchId"),
                            "team1": info.get("team1", {}).get("teamName"),
                            "team2": info.get("team2", {}).get("teamName"),
                            "status": info.get("status")
                        }
                        break
                if live_match:
                    break
            if live_match:
                break

        # -------- 2. RECENT MATCH --------
        recent_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/recent"
        recent_res = requests.get(recent_url, headers=headers).json()

        recent_match = None
        recent_summary = None

        for match_type in recent_res.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})
                    status = info.get("status", "").lower()

                    if "abandon" in status or "no result" in status:
                        continue

                    match_id = info.get("matchId")
                    if match_id:
                        # Try to get the scorecard
                        summary = get_match_summary(match_id)
                        if summary:
                            recent_summary = summary
                            recent_match = {
                                "match_id": match_id,
                                "team1": info.get("team1", {}).get("teamName"),
                                "team2": info.get("team2", {}).get("teamName"),
                                "status": info.get("status")
                            }
                            break
                if recent_match:
                    break
            if recent_match:
                break

        # -------- 3. UPCOMING MATCH --------
        upcoming_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/upcoming"
        upcoming_res = requests.get(upcoming_url, headers=headers).json()

        upcoming_match = None

        for match_type in upcoming_res.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})
                    # Pick the first one safely
                    upcoming_match = {
                        "match_id": info.get("matchId"),
                        "team1": info.get("team1", {}).get("teamName"),
                        "team2": info.get("team2", {}).get("teamName"),
                        "status": info.get("status")
                    }
                    break
                if upcoming_match:
                    break
            if upcoming_match:
                break

        # -------- ADD LIVE SUMMARIES & FALLBACK --------
        live_summary = None

        if live_match:
            live_summary = get_match_summary(live_match["match_id"])

        return {
            "live": live_match,
            "live_summary": live_summary,
            "recent": recent_match,
            "recent_summary": recent_summary,
            "upcoming": upcoming_match
        }
    except Exception as e:
        return {"error": str(e)}