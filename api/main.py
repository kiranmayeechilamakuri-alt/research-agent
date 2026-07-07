from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from services.research_service import ResearchService

app = FastAPI(
    title="AI Research Assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],   # React
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = ResearchService()


class BuildRequest(BaseModel):
    topic: str
    max_papers: int = 5


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def home():

    return {
        "status": "running"
    }


@app.post("/build")
def build(request: BuildRequest):

    return service.build_knowledge_base(
        request.topic,
        request.max_papers
    )


@app.post("/chat")
def chat(request: ChatRequest):

    return service.ask_question(
        request.question
    )