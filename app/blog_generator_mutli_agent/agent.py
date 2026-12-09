import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from prompt import researcher_system_prompt, writer_system_prompt, editor_prompt


class GetLLM:
    def __init__(self):
        self.api_key = os.environ.get("GROQ_API_KEY")

    def get_llm(self, model="openai/gpt-oss-20b", temperature: float = 0.5):
        llm = ChatGroq(model=model, api_key=self.api_key, temperature=temperature)
        return llm


# Defining variables

# topic = ""
# audience = ""
# research = ""
# draft = ""
# revision_hints = ""

researcher_prompts = ChatPromptTemplate.from_messages([
    {"role": "system", "content": researcher_system_prompt},
    {"role": "user", "content": """
                              Topic: {topic},
                              Audience: {audience}
                              revision_hints: {revision_hints},
                              Write the research outline now.
                              """},
    ])


# Researcher Agent.

def research_agent(llm: ChatGroq, topic: str, audience: str, feedback: str = "") -> str:
    revision_hints = f"The user has provided this feedback on your previous research. Please address it. Feedback: {feedback}"
    if not feedback:
        revision_hints = "This is your first attempt."

    print(researcher_prompts)
    chain = researcher_prompts | llm
    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "revision_hints": revision_hints,
    })
    return result.content


# Writer Agent.

writer_prompts = ChatPromptTemplate.from_messages([
    {"role": "system", "content": writer_system_prompt},
    {"role": "user", "content": """
                              Topic: {topic},
                              Audience: {audience},
                              Research Hints: {research},
                              revision_hints: {revision_hints},
                              Write the full blog post now.
                              """},
    ])


def writer_agent(llm: ChatGroq, topic: str, audience: str, feedback: str = "", research: str = "") -> str:
    revision_hints = (f"The user has provided this feedback on your previous draft blog and asked for "
                      f"this changes. Feedback: {feedback}. Apply the changes asked by the user.")
    if not feedback:
        revision_hints = "This is your first attempt."

    chain = writer_prompts | llm
    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "research": research,
        "revision_hints": revision_hints,
    })
    return result.content


# Editor Agent.

editor_prompts = ChatPromptTemplate.from_messages([
    {"role": "system", "content": editor_prompt},
    {"role": "user", "content": """
                              Topic: {topic},
                              Draft: {draft},
                              Return the published blog post now.
                              """},
    ])


def editor_agent(llm: ChatGroq, topic: str, draft: str = "") -> str:

    chain = editor_prompts | llm
    result = chain.invoke({
        "topic": topic,
        "draft": draft
    })
    return result.content
