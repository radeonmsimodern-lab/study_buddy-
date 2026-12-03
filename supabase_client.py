import streamlit as st
from supabase import create_client
from services.ai import secret


def get_supabase():
    url = secret("SUPABASE_URL")
    key = secret("SUPABASE_ANON_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_ANON_KEY are missing. Add both to Streamlit Secrets.")
    client = create_client(url, key)
    access_token = st.session_state.get("sb_access_token")
    refresh_token = st.session_state.get("sb_refresh_token")
    if access_token and refresh_token:
        try:
            client.auth.set_session(access_token, refresh_token)
        except Exception:
            st.session_state.pop("sb_access_token", None)
            st.session_state.pop("sb_refresh_token", None)
            st.session_state.user = None
    return client


def save_row(client, table, payload):
    return client.table(table).insert(payload).execute()


def get_user_rows(client, table, user_id, order_column="created_at"):
    query = client.table(table).select("*").eq("user_id", user_id)
    if order_column:
        query = query.order(order_column, desc=True)
    return query.execute().data or []
