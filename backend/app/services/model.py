from sklearn.ensemble import RandomForestClassifier
import numpy as np

class CricketPredictor:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        # Train with dummy structured data
        # X = [[runs1, wickets1, runs2, wickets2, score_diff, wickets_diff, run_rate1, run_rate2]]
        X_dummy = np.array([
            [150, 8, 140, 9, 10, -1, 7.5, 7.0],
            [180, 5, 170, 6, 10, -1, 9.0, 8.5],
            [120, 10, 130, 8, -10, 2, 6.0, 6.5],
            [200, 6, 150, 10, 50, -4, 10.0, 7.5]
        ])
        y_dummy = np.array(["team1", "team1", "team2", "team1"])
        
        self.model.fit(X_dummy, y_dummy)

    def predict_winner(self, features: list, team1_name: str, team2_name: str):
        """
        Input: a list of features [[runs1, wickets1, runs2, wickets2, score_diff, wickets_diff, run_rate1, run_rate2]]
        Output: Predicted winning team name and probability
        """
        prediction = self.model.predict(features)[0]
        probs = self.model.predict_proba(features)[0]
        max_prob = max(probs)
        
        if prediction == "team1":
            winner_name = team1_name
        else:
            winner_name = team2_name
            
        return winner_name, round(max_prob * 100, 2)

# Instantiate model instance
predictor = CricketPredictor()
