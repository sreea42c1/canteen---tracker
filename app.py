import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- Initialize CSV files if missing ---
for file, header in [
    ("menu.csv", "date,meal_type,item\n"),
    ("checkins.csv", "timestamp\n"),
    ("feedback.csv", "timestamp,meal_type,rating,comment\n"),
]:
    if not os.path.exists(file):
        with open(file, "w") as f:
            f.write(header)

# --- Authentication Data ---
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# --- Load data ---
menu_df = pd.read_csv("menu.csv")
checkin_df = pd.read_csv("checkins.csv")
feedback_df = pd.read_csv("feedback.csv")

# --- Helper functions ---
def save_menu(df):
    df.to_csv("menu.csv", index=False)

def save_checkin(timestamp):
    with open("checkins.csv", "a") as f:
        f.write(f"{timestamp}\n")

def save_feedback(timestamp, meal_type, rating, comment):
    with open("feedback.csv", "a") as f:
        f.write(f"{timestamp},{meal_type},{rating},{comment}\n")

# --- Session State for login ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "username" not in st.session_state:
    st.session_state.username = ""

# --- Login Page ---
def login_page():
    st.title("Login to Canteen Tracker")
    role = st.selectbox("Login as", ["Student", "Admin"])

    if role == "Admin":
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login as Admin"):
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                st.session_state.logged_in = True
                st.session_state.user_role = "admin"
                st.session_state.username = username
                st.success("Admin logged in!")
            else:
                st.error("Incorrect admin username or password")
    else:
        username = st.text_input("Enter your name")
        if st.button("Login as Student"):
            if username.strip() == "":
                st.error("Please enter your name")
            else:
                st.session_state.logged_in = True
                st.session_state.user_role = "student"
                st.session_state.username = username
                st.success(f"Welcome, {username}!")

# --- Admin Page ---
def admin_page():
    st.title(f"Admin Panel - Welcome {st.session_state.username}")
    st.markdown("### Add Menu Item")

    with st.form("add_menu_form"):
        date = st.date_input("Date")
        meal_type = st.selectbox("Meal Type", ["breakfast", "lunch", "dinner"])
        item = st.text_input("Food Item")
        submitted = st.form_submit_button("Add Menu Item")

        if submitted:
            new_row = {"date": date.strftime("%Y-%m-%d"), "meal_type": meal_type, "item": item.strip()}
            if not new_row["item"]:
                st.error("Food item cannot be empty!")
            else:
                global menu_df
                menu_df = pd.concat([menu_df, pd.DataFrame([new_row])], ignore_index=True)
                save_menu(menu_df)
                st.success(f"Added menu item: {meal_type} - {item} on {date.strftime('%Y-%m-%d')}")

    st.markdown("---")
    st.markdown("### Current Menu Items")
    st.dataframe(menu_df.sort_values(["date", "meal_type"]))

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_role = None
        st.session_state.username = ""

# --- Student Page ---
def student_page():
    st.title(f"Welcome {st.session_state.username} to Canteen Tracker")

    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now()

    # Show today's menu
    st.markdown(f"### 🧾 Today's Menu ({today})")
    today_menu = menu_df[menu_df['date'] == today]
    if today_menu.empty:
        st.warning("No menu available for today.")
    else:
        for meal_type in ["breakfast", "lunch", "dinner"]:
            items = today_menu[today_menu['meal_type'] == meal_type]['item'].tolist()
            if items:
                st.markdown(f"**{meal_type.title()}**: {', '.join(items)}")

    # Check-in button
    if st.button("✅ I'm here at the canteen!"):
        save_checkin(now)
        st.success("You’ve been checked in!")

    # Live crowd tracking
    st.markdown("### 👥 Live Crowd Level")
    checkin_df = pd.read_csv("checkins.csv")
    checkin_df['timestamp'] = pd.to_datetime(checkin_df['timestamp'], errors='coerce')
    recent_checkins = checkin_df[checkin_df['timestamp'] > now - pd.Timedelta(minutes=30)]
    count = len(recent_checkins)

    if count < 10:
        st.success(f"🟢 Low crowd ({count} people in last 30 min)")
    elif count < 25:
        st.warning(f"🟡 Medium crowd ({count} people)")
    else:
        st.error(f"🔴 High crowd ({count} people)")

    # Feedback form
    st.markdown("### ⭐ Rate Today’s Food")
    with st.form("feedback_form"):
        meal_type = st.selectbox("Meal Type", ["breakfast", "lunch", "dinner"])
        rating = st.slider("Rating (1-5)", 1, 5)
        comment = st.text_input("Any comments?")
        submitted = st.form_submit_button("Submit")
        if submitted:
            save_feedback(now, meal_type, rating, comment)
            st.success("Thanks for your feedback!")

    # Feedback summary
    st.markdown("### 🧠 AI Feedback Summary (Basic Simulation)")
    if st.button("🔍 Summarize Feedback"):
        feedback_df = pd.read_csv("feedback.csv")
        feedback_df = feedback_df[feedback_df['timestamp'].str.startswith(today)]
        comments = feedback_df['comment'].dropna().tolist()

        if comments:
            combined = " ".join(comments).lower()
            summary = f"Common words: {', '.join(pd.Series(combined.split()).value_counts().head(5).index)}"
            st.info(summary)
        else:
            st.info("No feedback yet today.")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_role = None
        st.session_state.username = ""

# --- Main App ---
def main():
    if not st.session_state.logged_in:
        login_page()
    else:
        if st.session_state.user_role == "admin":
            admin_page()
        elif st.session_state.user_role == "student":
            student_page()
        else:
            st.error("Unknown role")

if __name__ == "__main__":
    main()
