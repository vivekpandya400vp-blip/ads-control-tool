import streamlit as st
import pandas as pd
import datetime
from auth import login, logout
from data import load_data, filter_by_brand
from config import get_brand

st.set_page_config(page_title="Ads Control Tool", layout="wide")

# ---------------- LOGIN ----------------
user = login()

if not user:
    st.title("Please login to continue")
    st.stop()

logout()

st.title(f"Welcome {user['email']}")
st.subheader(f"Brand Access: {user['brand']}")

# ---------------- FILE UPLOAD ----------------
uploaded_file = st.file_uploader("Upload Amazon Ads Report", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    df = load_data()

# Ensure brand column
if "brand" not in df.columns:
    df["brand"] = df["campaign_name"].apply(get_brand)

# ---------------- FILTER ----------------
df = filter_by_brand(df, user)

# ---------------- SEARCH ----------------
search = st.text_input("Search Campaign / Keyword")

if search:
    df = df[
        df["campaign_name"].str.contains(search, case=False) |
        df["keyword"].str.contains(search, case=False)
    ]

# ---------------- METRICS ----------------
df["acos"] = (df["spend"] / df["sales"]) * 100

st.metric("Total Spend", round(df["spend"].sum(), 2))
st.metric("Total Sales", round(df["sales"].sum(), 2))
st.metric("Avg ACOS", round(df["acos"].mean(), 2))

# ---------------- EDIT TABLE ----------------
st.subheader("Campaign Manager")

df["new_bid"] = df["bid"]

edited_df = st.data_editor(df, num_rows="dynamic")

# Safety restriction
if user["role"] != "admin":
    edited_df = edited_df[edited_df["brand"] == user["brand"]]

# ---------------- SHOW CHANGES ----------------
st.subheader("Changed Bids")

changes = edited_df[edited_df["bid"] != edited_df["new_bid"]]

if not changes.empty:
    st.dataframe(changes)
else:
    st.info("No changes yet")

# ---------------- CONFIRM + EXPORT ----------------
confirm = st.checkbox("I confirm these bid changes")

if confirm:
    if st.button("Generate Bulk File"):

        logs = []

        for i, row in edited_df.iterrows():
            if row["bid"] != row["new_bid"]:
                logs.append({
                    "user": user["email"],
                    "campaign": row["campaign_name"],
                    "keyword": row["keyword"],
                    "old_bid": row["bid"],
                    "new_bid": row["new_bid"],
                    "timestamp": datetime.datetime.now()
                })

        # Save logs
        if logs:
            log_df = pd.DataFrame(logs)
            log_df.to_csv("logs.csv", mode="a", header=False, index=False)

        # Prepare export
        export_df = edited_df.copy()

        export_df["Operation"] = "update"

        export_df.rename(columns={
            "campaign_name": "Campaign",
            "keyword": "Keyword",
            "new_bid": "Bid"
        }, inplace=True)

        export_df = export_df[["Operation", "Campaign", "Keyword", "Bid"]]

        csv = export_df.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="Download Amazon Bulk File",
            data=csv,
            file_name="bulk_upload.csv",
            mime="text/csv"
        )

        st.success("✅ File ready + changes logged")

# ---------------- LOG VIEWER ----------------
st.subheader("Recent Activity Logs")

try:
    logs = pd.read_csv("logs.csv")
    st.dataframe(logs.tail(20))
except:
    st.info("No logs available")
