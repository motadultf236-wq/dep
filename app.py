import streamlit as st
import os
import stripe
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

from auth import *
from payment import create_checkout_session

# -------------------------
# SESSION
# -------------------------
if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------
# PAYMENT VERIFY
# -------------------------
params = st.query_params

if "success" in params and "session_id" in params:
    sid = params["session_id"]

    if not payment_exists(sid):
        try:
            session = stripe.checkout.Session.retrieve(sid)

            if session.payment_status == "paid":
                user = session.metadata["username"]
                add_credits(user, 10)
                save_payment(sid)
                st.success("Payment successful!")
                st.query_params.clear()
        except:
            st.error("Payment error")

# -------------------------
# AUTH UI
# -------------------------
if st.session_state.user is None:
    st.title("🔐 Login System")

    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Reset"])

    with tab1:
        u = st.text_input("Username", key="l_u")
        p = st.text_input("Password", type="password", key="l_p")

        if st.button("Login", key="l_btn"):
            if login_user(u, p):
                st.session_state.user = u
                st.rerun()

    with tab2:
        u = st.text_input("New Username", key="r_u")
        p = st.text_input("New Password", type="password", key="r_p")

        if st.button("Register", key="r_btn"):
            if register_user(u, p):
                st.success("Account created")

    with tab3:
        u = st.text_input("Username", key="fp_u")

        if st.button("Get Token", key="fp_btn"):
            st.code(create_reset_token(u))

        t = st.text_input("Token", key="fp_t")
        np = st.text_input("New Password", type="password", key="fp_np")

        if st.button("Reset", key="fp_reset"):
            if reset_password(t, np):
                st.success("Password reset")

# -------------------------
# MAIN APP
# -------------------------
else:
    with st.sidebar:
        st.title("🤖 AI")

        if st.button("🗑 New Chat"):
            st.session_state.messages = []
            st.rerun()

        st.write("💰", get_credits(st.session_state.user))

        if st.button("💳 Buy Credits"):
            st.markdown(f"[Pay]({create_checkout_session(st.session_state.user)})")

        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()

    st.title("💬 Chat")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Type...")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-4o-mini")

        response = llm.invoke(prompt).content

        with st.chat_message("assistant"):
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})

        deduct_credit(st.session_state.user, 1)