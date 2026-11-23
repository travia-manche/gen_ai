from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
import streamlit as st

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
st.title("QnA Chatbot with Gemini")
st.markdown("My First AI Chat bot Project with Langchain and Gemini")
user_query = st.chat_input("Ask Anything!!")

if "message" not in st.session_state:
    st.session_state.message = []

for message in st.session_state.message:
    role = message["role"]
    content = message["content"]
    st.chat_message(role).markdown(content)

if user_query:
    st.chat_message("user").markdown(user_query)
    st.session_state.message.append({"role": "user", "content": user_query})
    resp = llm.invoke(user_query)
    st.chat_message("ai").markdown(resp.content[0]['text'])
    st.session_state.message.append({"role": "ai", "content": resp.content[0]['text']})
#
# while True:
#     query = input("User: ")
#     resp = llm.invoke(query)
#     print("Gemini: ", resp.content[0]['text'])
#     if query == "quit":
#         break
