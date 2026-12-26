import os
from pathlib import Path
from typing import Annotated

import httpx
import ollama
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
SYSTEM = {"role": "system", "content": "Answer briefly, in at most 3 sentences."}
MAX_REPLY_TOKENS = 400  # limits generation time
MAX_HISTORY = 10

app = FastAPI()
client = ollama.Client(timeout=240)  # seconds; this laptop is slow

Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]
SessionId = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
history: dict[str, list[dict[str, str]]] = {}


class ChatRequest(BaseModel):
    session_id: SessionId
    message: Message


@app.post("/chat")
def chat(request: ChatRequest):
    messages = history.get(request.session_id, [])
    pending_messages = [*messages, {"role": "user", "content": request.message}]
    try:
        response_stream = client.chat(
            model=MODEL,
            messages=[SYSTEM, *pending_messages],
            options={"num_predict": MAX_REPLY_TOKENS},
            stream=True,
        )
        stream_iterator = iter(response_stream)
        first_chunk = next(stream_iterator, None)
    except (ConnectionError, httpx.HTTPError, ollama.ResponseError) as error:
        print(f"Ollama error: {error}")  # details stay in your terminal
        raise HTTPException(status_code=503, detail="The model is unavailable.")

    def stream_reply():
        chunks = []
        try:
            if first_chunk is not None:
                text = first_chunk["message"]["content"]
                chunks.append(text)
                yield text

            for chunk in stream_iterator:
                text = chunk["message"]["content"]
                chunks.append(text)
                yield text
        except (ConnectionError, httpx.HTTPError, ollama.ResponseError) as error:
            print(f"Ollama error: {error}")
            raise
        else:
            reply = "".join(chunks)
            history[request.session_id] = [
                *pending_messages,
                {"role": "assistant", "content": reply},
            ][-MAX_HISTORY:]

    return StreamingResponse(stream_reply(), media_type="text/plain")


app.mount(
    "/",
    StaticFiles(directory=Path(__file__).resolve().parent / "static", html=True),
    name="static",
)