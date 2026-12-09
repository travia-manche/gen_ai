from pydantic import BaseModel


class BlogState(BaseModel):

    # User Input
    topic: str = ""
    audience: str = "General Readers"

    # Researcher
    research: str = ""
    research_feedback: str = ""

    # Writer
    draft: str = ""
    draft_feedback: str = ""

    # Metadata
    revision_count: int = 0
