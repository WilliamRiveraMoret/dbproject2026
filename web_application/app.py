import streamlit as st
import requests

API_BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="Car Tracking System", layout="wide")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""

def login_page():
    st.title("Car Tracking System - Login")
    st.write("Please log in to access the dashboard.")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            if not username or not password:
                st.error("Please enter both username and password.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/authentication/login",
                        json={"username": username, "password": password}
                    )
                    if response.status_code == 200:
                        st.session_state.authenticated = True
                        st.session_state.username = username
                        st.success("Login successful!")
                        st.rerun()
                    elif response.status_code == 401:
                        st.error("Invalid username or password.")
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the API. Is the backend running?")

def signup_page():
    st.title("Car Tracking System - Sign Up")
    st.write("Create a new account.")
    
    with st.form("signup_form"):
        new_username = st.text_input("Choose a Username")
        new_password = st.text_input("Choose a Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submit = st.form_submit_button("Sign Up")

        if submit:
            if not new_username or not new_password:
                st.error("All fields are required.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/authentication/signup",
                        json={"username": new_username, "password": new_password}
                    )
                    if response.status_code == 201:
                        st.success("Account created successfully! You can now log in.")
                    elif response.status_code == 409:
                        st.error("Username already exists. Please choose another.")
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the API. Is the backend running?")

def main_app():
    st.sidebar.title(f"Welcome, {st.session_state.username}!")
    
    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.rerun()
    
    st.title("Dashboard")
    st.write("Welcome to the Car Tracking Dashboard. Use the sidebar to navigate.")
    
    st.info("Map, Tables, and Charts will be implemented here.")

if not st.session_state.authenticated:
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    with tab1:
        login_page()
    with tab2:
        signup_page()
else:
    main_app()