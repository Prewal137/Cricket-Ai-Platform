def extract_features(summary: dict) -> list:
    """
    Input: summary dictionary with:
      {
        "score1": "160/9",
        "score2": "144/8"
      }
    Extract: runs1, wickets1, runs2, wickets2
    Add: score_diff, wickets_diff, run_rate1, run_rate2
    Output: [[runs1, wickets1, runs2, wickets2, score_diff, wickets_diff, run_rate1, run_rate2]]
    Handle errors safely (fallback to zeros)
    """
    try:
        score1 = summary.get("score1", "0/0").split("/")
        runs1 = int(score1[0]) if len(score1) > 0 else 0
        wickets1 = int(score1[1]) if len(score1) > 1 else 0
    except Exception:
        runs1, wickets1 = 0, 0

    try:
        score2 = summary.get("score2", "0/0").split("/")
        runs2 = int(score2[0]) if len(score2) > 0 else 0
        wickets2 = int(score2[1]) if len(score2) > 1 else 0
    except Exception:
        runs2, wickets2 = 0, 0
        
    score_diff = runs1 - runs2
    wickets_diff = wickets1 - wickets2
    run_rate1 = runs1 / 20.0
    run_rate2 = runs2 / 20.0
        
    return [[runs1, wickets1, runs2, wickets2, score_diff, wickets_diff, run_rate1, run_rate2]]
