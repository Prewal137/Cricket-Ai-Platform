import os
import requests
from dotenv import load_dotenv

# Load .env file
load_dotenv()

API_KEY = os.getenv("API_KEY")
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"
HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
}

def fetch_live_matches():
    url = f"{BASE_URL}/matches/v1/live"
    try:
        response = requests.get(url, headers=HEADERS)
        data = response.json()

        matches = []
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

def fetch_scorecard(match_id: int):
    url = f"{BASE_URL}/mcenter/v1/{match_id}/hscard"
    try:
        response = requests.get(url, headers=HEADERS)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def fetch_match_summary(match_id: int):
    url = f"{BASE_URL}/mcenter/v1/{match_id}/hscard"
    try:
        response = requests.get(url, headers=HEADERS)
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
            "result": data.get("status"),
            "top_batsman": top_batsman["name"],
            "top_score": top_batsman["runs"],
            "top_bowler": top_bowler["name"],
            "wickets": top_bowler["wickets"]
        }
    except:
        return None

def fetch_recent_matches():
    url = f"{BASE_URL}/matches/v1/recent"
    try:
        response = requests.get(url, headers=HEADERS)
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

def fetch_home_feed():
    try:
        # -------- 1. LIVE MATCH --------
        live_res = requests.get(f"{BASE_URL}/matches/v1/live", headers=HEADERS).json()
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
                if live_match: break
            if live_match: break

        # -------- 2. RECENT MATCH --------
        recent_res = requests.get(f"{BASE_URL}/matches/v1/recent", headers=HEADERS).json()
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
                        summary = fetch_match_summary(match_id)
                        if summary:
                            recent_summary = summary
                            recent_match = {
                                "match_id": match_id,
                                "team1": info.get("team1", {}).get("teamName"),
                                "team2": info.get("team2", {}).get("teamName"),
                                "status": info.get("status")
                            }
                            break
                if recent_match: break
            if recent_match: break

        # -------- 3. UPCOMING MATCH --------
        upcoming_res = requests.get(f"{BASE_URL}/matches/v1/upcoming", headers=HEADERS).json()
        upcoming_match = None

        for match_type in upcoming_res.get("typeMatches", []):
            for series in match_type.get("seriesMatches", []):
                series_wrapper = series.get("seriesAdWrapper")
                if not series_wrapper:
                    continue

                for match in series_wrapper.get("matches", []):
                    info = match.get("matchInfo", {})
                    upcoming_match = {
                        "match_id": info.get("matchId"),
                        "team1": info.get("team1", {}).get("teamName"),
                        "team2": info.get("team2", {}).get("teamName"),
                        "status": info.get("status")
                    }
                    break
                if upcoming_match: break
            if upcoming_match: break

        # -------- ADD SUMMARIES --------
        live_summary = None
        if live_match:
            live_summary = fetch_match_summary(live_match["match_id"])

        return {
            "live": live_match,
            "live_summary": live_summary,
            "recent": recent_match,
            "recent_summary": recent_summary,
            "upcoming": upcoming_match
        }
    except Exception as e:
        return {"error": str(e)}
