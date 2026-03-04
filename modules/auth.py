import streamlit as st
from modules.database import register_user, verify_user

def render_auth_page():
    st.title("🧠 Mental Health Analysis System")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.header("Welcome Back")
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        
        if st.button("Login"):
            if login_user and login_pass:
                user = verify_user(login_user, login_pass)
                if user:
                    st.session_state['logged_in'] = True
                    st.session_state['user_id'] = user[0]
                    st.session_state['username'] = user[1]
                    st.success(f"Welcome, {user[1]}!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
            else:
                st.warning("Please fill in all fields")

    with tab2:
        st.header("Create an Account")
        reg_user = st.text_input("Choose Username", key="reg_user")
        reg_pass = st.text_input("Choose Password", type="password", key="reg_pass")
        reg_pass2 = st.text_input("Confirm Password", type="password", key="reg_pass2")
        
        if st.button("Register"):
            if reg_user and reg_pass:
                if reg_pass == reg_pass2:
                    success = register_user(reg_user, reg_pass)
                    if success:
                        st.success("Account created successfully! Please login.")
                    else:
                        st.error("Username already exists.")
                else:
                    st.error("Passwords do not match.")
            else:
                st.warning("Please fill in all fields")
