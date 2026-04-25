import streamlit as st
import os

st.title("M.O.T:Api keys")

st.markdown("### 🔑 Setup")

st.markdown("""
👉 Create your API key here:  
https://platform.openai.com/api-keys  

👉 Add billing here:  
https://platform.openai.com/billing  
""")

api_key = st.text_input("Enter your OpenAI API Key", type="password")

if not api_key:
    st.warning("Please enter your API key to continue")
    st.stop()

# Use the key safely (only in memory)
os.environ["OPENAI_API_KEY"] = api_key
st.info("🔒 Your API key is never saved. It is only used for this session.")