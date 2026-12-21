import os 
from dotenv import load_dotenv
from groq import Groq
import streamlit as st

load_dotenv()
st.set_page_config(
    page_title="Chatbot",
    page_icon="🤖"
)
st.title("🤖 Chatbot")
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("Groq API key not found in .env")
    st.stop()
client = Groq(api_key=api_key)
Model = os.getenv(
    "GROQ_MODEL", 
    "openai/gpt-oss-20b"
)
if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
question = st.chat_input("Ask me anything...")      
if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })
    with st.chat_message("user"):
        st.markdown(question)
    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = client.chat.completions.create(
                    model=Model,
                    messages=st.session_state.messages
                )
                answer = response.choices[0].message.content
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
                st.markdown(answer)
    except Exception as e:
        st.error(f"Error: {e}")
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()