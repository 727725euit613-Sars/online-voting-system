import sqlite3
from crypto_utils import encrypt_vote, decrypt_vote

# ================================
# DATABASE CONNECTION
# ================================
def get_db():
    return sqlite3.connect("voters.db", check_same_thread=False)


# ================================
# CREATE TABLES
# ================================
def create_tables():
    conn = get_db()
    c = conn.cursor()

    # ---------------- voters table ----------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS voters(
            voter_id TEXT PRIMARY KEY,
            name TEXT,
            gender TEXT,
            age INTEGER,
            aadhaar TEXT UNIQUE,
            face_embedding TEXT,
            has_voted INTEGER DEFAULT 0
        )
    """)

    # ---------------- votes table ----------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS votes(
            voter_id TEXT UNIQUE,
            candidate BLOB,
            FOREIGN KEY(voter_id) REFERENCES voters(voter_id)
        )
    """)

    # ---------------- candidates table ----------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS candidates(
            candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT UNIQUE
        )
    """)

    # ---------------- fraud logs table ----------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS fraud_logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT,
            action TEXT,
            risk_score INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Insert default teams
    default_teams = ["RCB", "CSK", "GT", "MI"]

    for team in default_teams:
        c.execute(
            "INSERT OR IGNORE INTO candidates(candidate_name) VALUES(?)",
            (team,)
        )

    conn.commit()
    conn.close()


# ================================
# REGISTER VOTER
# ================================
def register_voter(voter_id, name, gender, age, aadhaar, face_embedding):
    voter_id = voter_id.strip().lower()

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        INSERT INTO voters(voter_id, name, gender, age, aadhaar, face_embedding)
        VALUES(?,?,?,?,?,?)
    """, (voter_id, name, gender, age, aadhaar, face_embedding))

    conn.commit()
    conn.close()


# ================================
# CHECK IF CAN VOTE
# ================================
def can_vote(voter_id):
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT has_voted FROM voters WHERE voter_id=?", (voter_id,))
    result = c.fetchone()

    conn.close()

    return result and result[0] == 0


# ================================
# SAVE VOTE
# ================================
def save_vote(voter_id, candidate):
    encrypted_candidate = encrypt_vote(candidate)

    conn = get_db()
    c = conn.cursor()

    c.execute(
        "INSERT INTO votes(voter_id, candidate) VALUES(?,?)",
        (voter_id, encrypted_candidate)
    )

    c.execute(
        "UPDATE voters SET has_voted=1 WHERE voter_id=?",
        (voter_id,)
    )

    conn.commit()
    conn.close()


# ================================
# COUNT VOTES
# ================================
def count_votes():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT candidate FROM votes")
    rows = c.fetchall()

    conn.close()

    counts = {}

    for (enc_vote,) in rows:
        try:
            vote = decrypt_vote(enc_vote)
            counts[vote] = counts.get(vote, 0) + 1
        except Exception:
            continue

    return counts


# ================================
# GET CANDIDATES
# ================================
def get_candidates():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT candidate_name FROM candidates ORDER BY candidate_name")
    rows = c.fetchall()

    conn.close()

    return [row[0] for row in rows]


# ================================
# FRAUD ANALYSIS
# ================================
def fraud_analysis(voter_id, action):
    risk_score = 0

    if action == "multiple_vote_attempt":
        risk_score += 70

    if action == "face_mismatch":
        risk_score += 50

    if action == "too_many_failures":
        risk_score += 80

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        INSERT INTO fraud_logs(voter_id, action, risk_score)
        VALUES(?,?,?)
    """, (voter_id, action, risk_score))

    conn.commit()
    conn.close()

    if risk_score >= 80:
        print("🚨 HIGH RISK USER")

    return risk_score