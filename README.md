# Local Ollama Chat

A small FastAPI chat app that sends messages to a locally running Ollama model.
The browser conversation uses a generated session ID, and the server keeps the
last ten messages for each session in memory.

## Requirements

- Python 3.10+
- Ollama installed and running
- A model pulled in Ollama (the default is `llama3.2`)

## Run

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull llama3.2
uvicorn app:app --reload
```

Open <http://127.0.0.1:8000>. Set `OLLAMA_MODEL` to use a different local model.
Conversation history is in-memory and is cleared when the server restarts.

## API

`POST /chat` accepts JSON with a non-empty `session_id` (up to 64 characters)
and a non-empty `message` (up to 1000 characters). It returns `{"reply": "..."}`.
Invalid requests receive a validation error; an unavailable Ollama model returns
HTTP 503.

## Tests

```sh
pytest
```
