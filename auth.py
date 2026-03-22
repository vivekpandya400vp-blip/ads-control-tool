import pandas as pd
import streamlit as st

def login():
    users = pd.read_csv("users.csv")

    st.sidebar.title("Login")

    email = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("Login"):
        user = users[(users.email == email) & (users.password == password)]

        if not user.empty:
            st.session_state["user"] = user.iloc[0].to_dict()
        else:
            st.sidebar.error("Invalid credentials")

    return st.session_state.get("user", None)


def logout():
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()
