import streamlit as st
import requests
import pandas as pd

st.title("🔐 Admin Panel")

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# LOGIN PAGE
if not st.session_state.admin_logged_in:

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        try:
            response = requests.post(
                "http://127.0.0.1:5000/admin_login",
                json={"username": username, "password": password}
            )

            if response.status_code == 200:
                result = response.json()

                if result.get("status") == "success":
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("Invalid Credentials")
            else:
                st.error("Backend Error")

        except Exception:
            st.error("Backend not running")


# DASHBOARD
else:

    st.success("Login Successful 🎉")

    if st.button("Logout"):
        st.session_state.admin_logged_in = False
        st.rerun()

    st.subheader("📊 Registered Voters")

    try:
        voters_response = requests.get("http://127.0.0.1:5000/get_voters")

        if voters_response.status_code == 200:
            voters_data = voters_response.json()

            if isinstance(voters_data, list) and len(voters_data) > 0:
                df = pd.DataFrame(voters_data)
                st.dataframe(df)
            else:
                st.info("No voters found.")
        else:
            st.error("Failed to fetch data")

    except Exception:
        st.error("Failed to connect to backend")