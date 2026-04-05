from fastapi import APIRouter
from app.services.model import predictor
from app.services.feature_engineering import extract_features
from app.services.api_service import fetch_scorecard, fetch_live_matches, fetch_recent_matches

router = APIRouter()

@router.get("/predict")
def predict():
    return {
        "prediction": "boundary"
    }

@router.get("/predict/{match_id}")
def predict_match(match_id: int):
    # Call RapidAPI
    data = fetch_scorecard(match_id)
    
    if "error" in data:
        return {"error": "API failed"}
        
    try:
        scorecard = data.get("scorecard", [])
        if len(scorecard) < 2:
            return {"error": "Invalid match data"}
            
        innings1 = scorecard[0]
        innings2 = scorecard[1]
        
        summary = {
            "score1": f"{innings1.get('score', 0)}/{innings1.get('wickets', 0)}",
            "score2": f"{innings2.get('score', 0)}/{innings2.get('wickets', 0)}",
            "team1": innings1.get("batteamname", "Unknown 1"),
            "team2": innings2.get("batteamname", "Unknown 2")
        }
    except Exception:
        return {"error": "Invalid match data"}
        
    features = extract_features(summary)
    
    # Predict
    winner, prob = predictor.predict_winner(features, summary["team1"], summary["team2"])
    
    return {
        "team1": summary["team1"],
        "team2": summary["team2"],
        "predicted_winner": winner,
        "probability": f"{prob}%"
    }

@router.get("/predict-live")
def predict_live():
    # 1. Try to get LIVE match
    live_data = fetch_live_matches()
    
    if "error" in live_data:
        return {"error": "API failed"}
        
    match_id = None
    if live_data.get("matches"):
        for match in live_data["matches"]:
            if match.get("state") == "In Progress":
                match_id = match.get("match_id")
                break
        
    # 3. Fallback to RECENT match
    if not match_id:
        recent_data = fetch_recent_matches()
        if "error" in recent_data:
            return {"error": "API failed"}
            
        if recent_data.get("matches"):
            match_id = recent_data["matches"][0].get("match_id")
            
    # If still no match found
    if not match_id:
        return {"error": "No match found"}
        
    # 4. Reuse existing logic
    return predict_match(match_id)
