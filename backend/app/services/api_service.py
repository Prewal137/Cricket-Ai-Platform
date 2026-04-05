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
                        "state": match_info.get("state"),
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

def fetch_intelligent_matches():
    try:
        live_res = requests.get(f"{BASE_URL}/matches/v1/live", headers=HEADERS).json()
        recent_res = requests.get(f"{BASE_URL}/matches/v1/recent", headers=HEADERS).json()
        upcoming_res = requests.get(f"{BASE_URL}/matches/v1/upcoming", headers=HEADERS).json()

        def extract_matches(data_json):
            matches = []
            for match_type in data_json.get("typeMatches", []):
                for series in match_type.get("seriesMatches", []):
                    series_name = series.get("seriesAdWrapper", {}).get("seriesName", "")
                    series_wrapper = series.get("seriesAdWrapper")
                    if not series_wrapper:
                        continue
                    for match in series_wrapper.get("matches", []):
                        info = match.get("matchInfo", {})
                        if info:
                            matches.append({
                                "match_id": info.get("matchId"),
                                "team1": info.get("team1", {}).get("teamName"),
                                "team2": info.get("team2", {}).get("teamName"),
                                "status": info.get("status"),
                                "state": info.get("state"),
                                "venue": info.get("venueInfo", {}).get("ground"),
                                "start_time": info.get("startDate"),
                                "series": info.get("seriesName", series_name)
                            })
            return matches

        live_matches = extract_matches(live_res)
        recent_matches = extract_matches(recent_res)
        upcoming_matches = extract_matches(upcoming_res)

        MAJOR_TEAMS = {"India", "Australia", "England", "Pakistan", "South Africa", 
                       "New Zealand", "Sri Lanka", "West Indies", "Bangladesh", "Afghanistan"}

        def is_intl(m):
            t1 = m.get("team1") or ""
            t2 = m.get("team2") or ""
            if t1 in MAJOR_TEAMS or t2 in MAJOR_TEAMS:
                return True
            s = str(m.get("series", "")).upper()
            return "T20I" in s or "ODI" in s or "TEST" in s

        def is_ipl(m):
            s = str(m.get("series", "")).upper()
            return "IPL" in s or "INDIAN PREMIER LEAGUE" in s
            
        def clean_match(m):
            return {
                "match_id": m.get("match_id"),
                "team1": m.get("team1"),
                "team2": m.get("team2"),
                "status": m.get("status"),
                "venue": m.get("venue"),
                "start_time": m.get("start_time")
            }

        result = {
            "live": [],
            "ipl": [],
            "international": [],
            "recent": [],
            "upcoming": []
        }
        
        seen_ids = set()

        def populate(matches_list, m_type):
            for m in matches_list:
                m_id = m.get("match_id")
                if not m_id or m_id in seen_ids:
                    continue
                
                ipl = is_ipl(m)
                intl = is_intl(m)
                state = str(m.get("state", ""))
                status = str(m.get("status", "")).lower()
                
                is_live_status = (state == "In Progress" or "live" in status)
                
                # Exclude low priority matches unless they are actively live
                if not (ipl or intl or is_live_status):
                    continue
                
                seen_ids.add(m_id)
                cleaned = clean_match(m)
                
                if ipl and len(result["ipl"]) < 5:
                    result["ipl"].append(cleaned)
                if intl and len(result["international"]) < 5:
                    result["international"].append(cleaned)
                    
                if m_type == "live" and is_live_status and len(result["live"]) < 5:
                    result["live"].append(cleaned)
                elif m_type == "recent" and len(result["recent"]) < 5:
                    result["recent"].append(cleaned)
                elif m_type == "upcoming" and len(result["upcoming"]) < 5:
                    result["upcoming"].append(cleaned)

        populate(live_matches, "live")
        populate(recent_matches, "recent")
        populate(upcoming_matches, "upcoming")
                
        return result

    except Exception as e:
        return {"error": str(e)}
