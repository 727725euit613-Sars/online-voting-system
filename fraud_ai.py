import sqlite3

def log_fraud(voter_id, action, risk_score):

    conn = sqlite3.connect("voters.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO fraud_logs(voter_id, action, risk_score)
    VALUES(?,?,?)
    """, (voter_id, action, risk_score))

    conn.commit()
    conn.close()


def fraud_analysis(voter_id, action):

    risk_score = 0

    if action == "multiple_vote_attempt":
        risk_score += 80

    if action == "face_mismatch":
        risk_score += 60

    if action == "too_many_failures":
        risk_score += 70

    log_fraud(voter_id, action, risk_score)

    if risk_score >= 80:
        print("🚨 HIGH RISK USER DETECTED")

    return risk_score