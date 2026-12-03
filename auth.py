import streamlit as st


def render_auth(supabase):
    st.subheader("Welcome to Study Buddy AI")
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            try:
                result = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                st.session_state.user = {"id": result.user.id, "email": result.user.email}
                if result.session:
                    st.session_state.sb_access_token = result.session.access_token
                    st.session_state.sb_refresh_token = result.session.refresh_token
                st.rerun()
            except Exception as exc:
                st.error(f"Login failed: {exc}")
    with signup_tab:
        with st.form("signup_form"):
            email = st.text_input("Email address", key="signup_email")
            password = st.text_input("Password (at least 8 characters)", type="password", key="signup_password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            if password != confirm:
                st.error("The passwords do not match.")
            elif len(password) < 8:
                st.error("Use a password with at least 8 characters.")
            else:
                try:
                    result = supabase.auth.sign_up({"email": email.strip(), "password": password})
                    if result.user and not result.session:
                        st.success("Account created. Check your email to confirm it, then log in.")
                    elif result.user:
                        st.session_state.user = {"id": result.user.id, "email": result.user.email}
                        st.session_state.sb_access_token = result.session.access_token
                        st.session_state.sb_refresh_token = result.session.refresh_token
                        st.rerun()
                except Exception as exc:
                    st.error(f"Could not create account: {exc}")


def render_logout(supabase):
    if st.button("Log out", use_container_width=True):
        try:
            supabase.auth.sign_out()
        finally:
            st.session_state.user = None
            st.session_state.pop("sb_access_token", None)
            st.session_state.pop("sb_refresh_token", None)
            st.rerun()
