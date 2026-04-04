import hashlib

def encode_teams(team1: str, team2: str) -> list:
    """
    Dummy feature engineering function.
    Converts team strings into predictable numerical hashes.
    """
    def team_to_int(t: str) -> float:
        if not t:
            return 0.0
        # Simple integer hashing of string based on MD5, normalized somewhat
        h = int(hashlib.md5(t.encode('utf-8')).hexdigest()[:8], 16)
        return float(h % 100) / 100.0

    t1_score = team_to_int(team1)
    t2_score = team_to_int(team2)
    
    # We will just return an array of 2 features representing the encoded teams.
    return [t1_score, t2_score]
