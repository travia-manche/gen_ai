from dotenv import load_dotenv
load_dotenv()

from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
llm = ChatGroq(model="openai/gpt-oss-20b")
search_agent = GoogleSerperAPIWrapper()

agent = create_agent(model=llm,
                     tools=[search_agent.run],
                     system_prompt="You are a agent and can search data in web",
                     checkpointer=MemorySaver())

while True:
    query = input("User: ")
    if query == "quit" or query == "exit":
        print("Goodbye!👋")
        break

    resp = agent.invoke({"messages": [{"role": "user", "content": query}]},
                        {"configurable": {"thread_id": "first_history"}})

    print(resp['messages'][-1].content)

