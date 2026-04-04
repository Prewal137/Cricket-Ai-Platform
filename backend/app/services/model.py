from sklearn.ensemble import RandomForestClassifier
import numpy as np

class CricketPredictor:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        # Train with some dummy data initially so it's ready to predict
        # [[t1, t2]], y (0 for t1, 1 for t2)
        X_dummy = np.array([
            [0.1, 0.9],
            [0.9, 0.1],
            [0.5, 0.5],
            [0.2, 0.8],
            [0.8, 0.2]
        ])
        y_dummy = np.array([1, 0, 0, 1, 0])
        self.model.fit(X_dummy, y_dummy)

    def predict_winner(self, features: list, team1_name: str, team2_name: str):
        """
        Input: a list of features [t1_score, t2_score]
        Output: Prediction struct indicating winner and probability
        """
        prob = self.model.predict_proba([features])[0]
        winner_idx = np.argmax(prob)
        winner_name = team1_name if winner_idx == 0 else team2_name
        win_prob = prob[winner_idx] * 100

        return {
            "prediction": winner_name,
            "probability": f"{win_prob:.2f}%",
            "team1": team1_name,
            "team2": team2_name
        }

# Instantiate model instance
predictor = CricketPredictor()
