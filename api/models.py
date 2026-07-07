from pydantic import BaseModel


class BuildRequest(BaseModel):
    topic: str
    max_papers: int = 5


class ChatRequest(BaseModel):
    question: str


class BuildResponse(BaseModel):
    literature_review: str
    cross_paper_analysis: str
    research_gaps: str

