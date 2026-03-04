import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import json
import sqlite3
import numpy as np
from embedding_utils import generate_embedding, compare_embeddings
from db import create_tables, save_vote, count_votes, get_candidates

create_tables()

st.sidebar.title("🧭 Navigation")
menu = st.sidebar.selectbox(
    "Go to",
    ["Register Page", "Voting Page"]
)

# ======================================
# 📝 REGISTER PAGE
# ======================================
if menu == "Register Page":

    st.title("📝 Voter Registration")

    voter_id = st.text_input("Voter ID").strip().lower()
    name = st.text_input("Full Name")
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    age = st.number_input("Age", min_value=18, max_value=120)
    aadhaar = st.text_input("Aadhaar ID")

    image = st.camera_input("Capture Face")

    if image is not None:

        with open("temp.jpg", "wb") as f:
            f.write(image.getbuffer())

        embedding = generate_embedding("temp.jpg")

        if embedding is None:
            st.error("❌ Face not detected properly")
            st.warning("👉 Move closer to camera and ensure full face is visible.")
            st.stop()

        # 🔥 Convert numpy array → list
        embedding_list = embedding.tolist()

        # 🔥 DUPLICATE FACE CHECK
        conn = sqlite3.connect("voters.db")
        c = conn.cursor()
        c.execute("SELECT voter_id, face_embedding FROM voters")
        rows = c.fetchall()

        for vid, stored_emb in rows:
            stored_emb = json.loads(stored_emb)
            distance = compare_embeddings(embedding_list, stored_emb)

            if distance < 0.42:
                st.error("⚠ Face already registered!")
                conn.close()
                st.stop()

        conn.close()

        st.session_state.embedding = embedding_list
        st.success("Face Captured Successfully")

        if voter_id and name and aadhaar:

            embedding_json = json.dumps(st.session_state.embedding)

            conn = sqlite3.connect("voters.db")
            c = conn.cursor()

            c.execute("""
                INSERT INTO voters(voter_id,name,gender,age,aadhaar,face_embedding)
                VALUES(?,?,?,?,?,?)
            """, (voter_id, name, gender, age, aadhaar, embedding_json))

            conn.commit()
            conn.close()

            st.success("✅ Registered Successfully")

        else:
            st.warning("Complete all fields")

# ======================================
# 🗳 VOTING PAGE
# ======================================
elif menu == "Voting Page":

    st.title("🗳 Cast Your Vote")

    voter_id = st.text_input("Enter Registered Voter ID").strip().lower()

    if voter_id:

        conn = sqlite3.connect("voters.db")
        c = conn.cursor()
        c.execute("SELECT name, has_voted, face_embedding FROM voters WHERE voter_id=?", (voter_id,))
        data = c.fetchone()
        conn.close()

        if not data:
            st.error("Voter not registered")

        else:
            name, has_voted, stored_embedding = data
            st.write(f"👤 Name: {name}")

            if has_voted:
                st.warning("⚠ Already voted")
            else:
                image = st.camera_input("Verify Your Face")

                if image is not None:

                    with open("verify.jpg", "wb") as f:
                        f.write(image.getbuffer())

                    new_embedding = generate_embedding("verify.jpg")

                    if new_embedding is None:
                        st.error("❌ Face not detected properly")
                        st.stop()

                    new_embedding = new_embedding.tolist()
                    stored_embedding = json.loads(stored_embedding)

                    distance = compare_embeddings(new_embedding, stored_embedding)

                    if distance < 0.35:
                        st.success("✅ Face Verified")

                        candidates = get_candidates()
                        candidate = st.radio("Select Team", candidates)

                        if st.button("Submit Vote"):
                            save_vote(voter_id, candidate)
                            st.success("🎉 Vote submitted successfully")

                    else:
                        st.error("❌ Face does not match registered user")

# ======================================
# 🔐 ADMIN LOGIN PAGE
# ======================================
elif menu == "Admin Login":

    st.title("🔐 Admin Login")

    admin_user = st.text_input("Admin User ID")
    admin_pass = st.text_input("Admin Password", type="password")

    if st.button("Login"):

        if admin_user == "Sara123" and admin_pass == "2418":

            st.success("Login Successful")

            conn = sqlite3.connect("voters.db")
            c = conn.cursor()

            # Registered voters
            st.subheader("📊 Registered Voters")
            c.execute("SELECT voter_id, name, gender, age, aadhaar, has_voted FROM voters")
            voters = c.fetchall()
            df_voters = pd.DataFrame(
                voters,
                columns=["Voter ID", "Name", "Gender", "Age", "Aadhaar", "Has Voted"]
            )
            st.dataframe(df_voters)

            # Vote results
            st.subheader("📊 Vote Results")
            vote_counts = count_votes()

            if vote_counts:
                df_votes = pd.DataFrame(
                    vote_counts.items(),
                    columns=["Team", "Vote Count"]
                )
                st.dataframe(df_votes)

                winner = df_votes.loc[df_votes["Vote Count"].idxmax()]
                st.success(f"🏆 Winner: {winner['Team']}")

                # Chart
                st.subheader("📊 Live Vote Chart")
                fig, ax = plt.subplots()
                ax.bar(df_votes["Team"], df_votes["Vote Count"])
                st.pyplot(fig)

            else:
                st.info("No votes yet")

            conn.close()

        else:
            st.error("Invalid Credentials")