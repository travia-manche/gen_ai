from dotenv import load_dotenv
load_dotenv()

from state import BlogState
from agent import GetLLM, research_agent, writer_agent, editor_agent

obj = GetLLM()
llm = obj.get_llm()

research_blog_topic = research_agent(llm=llm, topic="What is LLM", audience="Old age man")
print(research_blog_topic)