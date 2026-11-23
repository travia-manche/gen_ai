from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_community.utilities import GoogleSerperAPIWrapper
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

import streamlit as st
st.subheader("QnA Chat Bot powered by Google and Chatgpt")


model = ChatGroq(model="openai/gpt-oss-20b", streaming=True)
search = GoogleSerperAPIWrapper()
tools = [search.run]
if "memory" not in st.session_state:
    st.session_state.memory = MemorySaver()
    st.session_state.history = []

for message in st.session_state.history:
    role = message["role"]
    content = message["content"]
    st.chat_message(role).markdown(content)

agent = create_agent(model, tools, checkpointer=st.session_state.memory, system_prompt="You are a chatbot which uses tools to do web search as well.")
query = st.chat_input("Ask Anything..💬")
if query:
    st.chat_message("user").markdown(query)
    prompt = {"messages": [
                        {"role": "user",
                         "content": query}
                    ]
                }
    st.session_state.history.append({"role": "user", "content": query})

    config = {
                "configurable": {"thread_id": "1"}
             }
    resp = agent.stream(prompt, config, streaming_mode="messages")
    ai_container = st.chat_message("ai")
    with ai_container:
        space = st.empty()
        messages = ""

        for chunk in resp:
            messages += chunk['model']['messages'][0].content

        space.write(messages)

        # ai_resp = resp['messages'][-1].content
        # st.chat_message("ai").markdown(ai_resp)
        st.session_state.history.append({"role": "ai", "content": messages})
