"""Run:  uvicorn chat_api:app --reload   then open http://127.0.0.1:8000/docs"""
import os
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel, Field

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("LLM_MODEL", "llama3.2")
client = AsyncOpenAI(base_url=BASE_URL, api_key=os.getenv("LLM_API_KEY", "ollama"), timeout=60)

SYSTEM = "You are a helpful assistant for an Airline called FlightAI. Give short, courteous answers."

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["POST"], allow_headers=["*"])


class Message(BaseModel):
    role: Literal["user", "assistant"]          # the browser may not send "system"
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=20)


@app.post("/chat")
async def chat(request: ChatRequest):
    messages = [{"role": "system", "content": SYSTEM}] + [m.model_dump() for m in request.messages]

    async def pieces():
        try:
            stream = await client.chat.completions.create(model=MODEL, messages=messages, stream=True)
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except OpenAIError:
            yield "\n[Sorry, the AI service had a problem. Please try again.]"

    return StreamingResponse(pieces(), media_type="text/plain")
