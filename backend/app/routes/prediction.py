from fastapi import APIRouter
from app.services.model import predictor
from app.services.feature_engineering import encode_teams

router = APIRouter()

@router.get("/predict")
def predict_match():
    # Dummy sample input for testing via browser
    team1 = "India"
    team2 = "Australia"
    
    # Extract numeric representation
    features = encode_teams(team1, team2)
    
    # Call baseline RandomForest
    prediction = predictor.predict_winner(features, team1, team2)
    
    return {
        "prediction": prediction
    }
