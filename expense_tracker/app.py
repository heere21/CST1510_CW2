"""Streamlit web app for expense tracking with authentication and SQLite CRUD."""

import os
import streamlit as st
from auth import hash_password, verify_password
from data_loader import load_and_clean_data
from database import (
    add_expense,
    create_user,
    delete_expense,
    get_expenses,
    get_user_hash,
    init_db,
    update_expense,
)
from models import Expense

st.set_page_config(page_title="Personal Expense Tracker", layout="wide")

# Ensure tables exist before handling requests
init_db()

# Initialize session state across Streamlit reruns
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

st.title("Personal Expense Tracker")

page = st.sidebar.radio("Navigation", ["Login / Register", "Protected Dashboard"])

if page == "Login / Register":
    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        login_user = st.text_input("Username", key="login_username").strip()
        login_pass = st.text_input("Password", type="password", key="login_password")
        if st.button("Log In"):
            stored_hash = get_user_hash(login_user)
            if stored_hash and verify_password(login_pass, stored_hash):
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.success(f"Logged in as {login_user}.")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab_register:
        reg_user = st.text_input("New Username", key="reg_username").strip()
        reg_pass = st.text_input("New Password", type="password", key="reg_password")
        if st.button("Register"):
            if not reg_user or not reg_pass:
                st.warning("Please enter both a username and password.")
            else:
                hashed_pw = hash_password(reg_pass)
                if create_user(reg_user, hashed_pw):
                    csv_path = os.path.join(os.path.dirname(__file__), "sample_expenses.csv")
                    cleaned_df = load_and_clean_data(csv_path)
                    for _, row in cleaned_df.iterrows():
                        exp = Expense(
                            category=row["category"],
                            amount=row["amount"],
                            description=row["description"],
                            date=row["date"],
                        )
                        if exp.is_valid():
                            add_expense(reg_user, exp)
                    st.success("Registration complete! Switch to Login to sign in.")
                else:
                    st.error("That username already exists.")

elif page == "Protected Dashboard":
    if not st.session_state.logged_in or not st.session_state.username:
        st.warning("Protected page: please log in first.")
        st.stop()

    current_user = st.session_state.username
    st.subheader(f"Expense Dashboard — {current_user}")

    if st.sidebar.button("Log Out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    df = get_expenses(current_user)

    # Summary metrics & visualization
    col_m1, col_m2 = st.columns(2)
    total_amount = float(df["amount"].sum()) if not df.empty else 0.0
    entry_count = int(len(df))
    col_m1.metric("Total Spending (Rs)", f"{total_amount:.2f}")
    col_m2.metric("Number of Entries", entry_count)

    if not df.empty:
        category_totals = df.groupby("category", as_index=True)["amount"].sum()
        st.markdown("### Spending by Category")
        st.bar_chart(category_totals)

        st.markdown("### Saved Expenses")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No expenses recorded yet. Add your first expense below.")

    # CREATE
    st.markdown("### Add Expense")
    with st.form("add_expense_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            category = st.selectbox("Category", ["Food", "Transport", "Books", "Bills", "Other"])
            amount = st.number_input("Amount (Rs)", min_value=0.0, step=10.0)
        with c2:
            exp_date = st.date_input("Date")
            description = st.text_input("Description")

        submitted = st.form_submit_button("Add Expense")
        if submitted:
            expense_obj = Expense(category, amount, description, str(exp_date))
            if expense_obj.is_valid():
                add_expense(current_user, expense_obj)
                st.success(f"Added: {expense_obj.summary_text()}")
                st.rerun()
            else:
                st.error("Please enter a valid amount greater than 0.")

    # UPDATE & DELETE
    if not df.empty:
        st.markdown("### Update or Delete Expense")
        expense_ids = df["id"].tolist()
        selected_id = st.selectbox("Select Expense ID", expense_ids)
        selected_row = df[df["id"] == selected_id].iloc[0]

        categories = ["Food", "Transport", "Books", "Bills", "Other"]
        default_cat_idx = categories.index(selected_row["category"]) if selected_row["category"] in categories else len(categories) - 1

        u1, u2, u3 = st.columns(3)
        with u1:
            upd_category = st.selectbox("New Category", categories, index=default_cat_idx, key="upd_cat")
        with u2:
            upd_amount = st.number_input(
                "New Amount (Rs)",
                min_value=0.01,
                value=float(selected_row["amount"]),
                step=10.0,
                key="upd_amt",
            )
        with u3:
            upd_desc = st.text_input("New Description", value=str(selected_row["description"]), key="upd_desc")

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Update Selected"):
                update_expense(int(selected_id), current_user, upd_amount, upd_category, upd_desc)
                st.success(f"Updated expense #{selected_id}.")
                st.rerun()
        with b2:
            if st.button("Delete Selected"):
                delete_expense(int(selected_id), current_user)
                st.success(f"Deleted expense #{selected_id}.")
                st.rerun()
