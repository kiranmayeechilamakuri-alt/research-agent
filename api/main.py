from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from services.research_service import ResearchService
import json
import time
from fastapi.responses import StreamingResponse
from utils.status_manager import status_queue
from utils.status_manager import reset

app = FastAPI(
    title="AI Research Assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # React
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

def event_stream():

    from utils.status_manager import current_status

    # Send current state immediately
    for agent, status in current_status.items():

        yield f"data: {json.dumps({'agent': agent, 'status': status})}\n\n"

    while True:

        data = status_queue.get()

        yield f"data: {json.dumps(data)}\n\n"

@app.get("/")
def home():

    return {
        "status": "running"
    }


@app.post("/build")
def build(request: BuildRequest):
    reset()
    return service.build_knowledge_base(
        request.topic,
        request.max_papers
    )


@app.post("/chat")
def chat(request: ChatRequest):

    return service.ask_question(
        request.question
    )

@app.get("/status")
def status():
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream"
    )