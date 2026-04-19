import streamlit as st
import os
import uuid
from datetime import datetime
from config import OPENAI_API_KEY, DB_TYPE
from modules.auth import AuthManager
from modules.chat_manager import ChatManager
from modules.ai_service import AIService

st.set_page_config(page_title="AI Python CodeBot", layout="wide")

@st.cache_resource
def init_services():
    return AuthManager(), ChatManager()

auth_mgr, chat_mgr = init_services()

# Initialize Session State
if "user" not in st.session_state:
    st.session_state.user = auth_mgr.ensure_guest()
    st.session_state.authenticated = False
if "db_adapter" not in st.session_state:
    st.session_state.db_adapter = DB_TYPE
if "api_key" not in st.session_state:
    settings = chat_mgr.get_settings(st.session_state.user["id"])
    st.session_state.api_key = settings.get("api_key") or OPENAI_API_KEY
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
st.sidebar.title("🤖 Python CodeBot")
if st.session_state.authenticated:
    st.sidebar.write(f"👤 **{st.session_state.user['username']}**")
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()
else:
    with st.sidebar.form("login"):
        st.subheader("Login / Register")
        tab_action = st.radio("Action", ["Login", "Register"])
        usr = st.text_input("Username", key="login_usr")
        pwd = st.text_input("Password", type="password", key="login_pwd")
        email = st.text_input("Email (required for Register)", key="login_email")
        submitted = st.form_submit_button("Submit")
        if submitted:
            if tab_action == "Login":
                ok, u, msg = auth_mgr.login(usr, pwd)
                if ok:
                    st.session_state.user = u
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error(msg)
            else:
                if email:
                    ok, uid = auth_mgr.register(usr, email, pwd)
                    if ok:
                        st.success("Registered. Please login.")
                    else:
                        st.error(uid)
                else:
                    st.error("Email is required for registration.")
    if st.sidebar.button("Continue as Guest"):
        st.session_state.user = auth_mgr.ensure_guest()
        st.session_state.authenticated = False
        st.rerun()

# Settings & DB Switch
with st.sidebar.expander("⚙️ Settings"):
    new_db = st.selectbox("Database", ["sqlite", "mysql", "mongo"], index=["sqlite","mysql","mongo"].index(st.session_state.db_adapter))
    theme = st.selectbox("Theme", ["light", "dark"])
    api_in = st.text_input("OpenAI API Key", type="password", value=st.session_state.api_key)
    if st.button("Save & Apply"):
        st.session_state.db_adapter = new_db
        os.environ["DB_TYPE"] = new_db
        st.session_state.api_key = api_in
        chat_mgr.update_settings(st.session_state.user["id"], new_db, theme, api_in)
        st.success("Saved! Refresh to apply DB changes.")

# Main Tabs
tabs = st.tabs(["📝 Generate", "🔍 Analyze", "🐛 Errors", "📜 History"])

# AI Service
ai = AIService(api_key=st.session_state.api_key)

def display_chat_area():
    with st.container(height=400, border=True):
        for m in st.session_state.messages:
            role = "👤 You" if m["role"] == "user" else "🤖 AI"
            st.markdown(f"**{role}**: {m['content']}")

def process_input(mode, input_text):
    if not input_text.strip():
        return st.warning("Enter Python code or prompt first.")
    with st.spinner(f"{mode.capitalize()}ing..."):
        resp = ai.query(mode, input_text)
        st.session_state.messages.append({"role": "user", "content": input_text})
        st.session_state.messages.append({"role": "assistant", "content": resp})
        chat_mgr.save(st.session_state.user["id"], mode, input_text, resp)

# Tab 1: Generate
with tabs[0]:
    st.header("Python Code Generation")
    prompt = st.text_area("Describe your task", key="gen_prompt", height=100)
    c1, c2 = st.columns([3, 1])
    with c1: display_chat_area()
    with c2:
        if st.button("🚀 Generate", key="gen_btn"): process_input("generation", prompt)
        if st.session_state.messages and st.session_state.messages[-1]["role"] == "assistant":
            st.download_button("📥 Download .py", st.session_state.messages[-1]["content"], file_name="generated_code.py", key="dl_gen")

# Tab 2: Analyze
with tabs[1]:
    st.header("Code Analysis")
    code = st.text_area("Paste Python Code", key="ana_code", height=150)
    c1, c2 = st.columns([3, 1])
    with c1: display_chat_area()
    with c2:
        if st.button("🔎 Analyze", key="ana_btn"): process_input("analysis", code)

# Tab 3: Errors
with tabs[2]:
    st.header("Error Detection & Fix")
    code_err = st.text_area("Paste Code or Error Traceback", key="err_code", height=150)
    c1, c2 = st.columns([3, 1])
    with c1: display_chat_area()
    with c2:
        if st.button("🩺 Diagnose", key="err_btn"): process_input("errors", code_err)

# Tab 4: History
with tabs[3]:
    st.header("Chat History")
    filter_mode = st.selectbox("Filter by Mode", ["all", "generation", "analysis", "errors"])
    keyword = st.text_input("Search Keyword")
    if st.button("Load History"):
        history = chat_mgr.fetch(st.session_state.user["id"], mode=filter_mode, keyword=keyword)
        st.dataframe(history)
        for h in history:
            st.markdown(f"**ID**: {h['id']} | **{h['mode']}** | {h['timestamp']}")
            with st.expander("View"):
                st.code(f"User: {h['user_message']}\n\nAI: {h['ai_response']}")
            if st.button("🗑 Delete", key=f"del_{h['id']}"):
                chat_mgr.delete(st.session_state.user["id"], h["id"])
                st.rerun()