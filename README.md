# AI Chatbot

A local chat web app. You type a message in the browser and Llama 3.2, running on your own computer through Ollama, replies.

**Built with Llama**

## Features

- Web chat page (HTML, CSS, JavaScript)
- FastAPI backend
- Replies stream to the page as they are generated
- Short conversation memory, kept separately per session
- Input validation and error handling
- Automated tests with pytest
- Docker support

## How it works

```text
Browser -> FastAPI (app.py) -> Ollama -> Llama 3.2
```

The model was not trained in this project. The app is built around an existing model.

## Requirements

- [Ollama](https://ollama.com) installed and running
- To run without Docker: Python 3 (developed with 3.12 on Ubuntu)
- To run with Docker: Docker Engine on Linux

## Get the code

```bash
git clone https://github.com/NTWARICEDRICK5/ai-chatbot.git
cd ai-chatbot
ollama pull llama3.2
```

## Run with Docker

Ollama runs on your computer, outside the container.

```bash
sudo docker build -t ai-chatbot .
sudo docker run --rm --network host ai-chatbot
```

Open http://127.0.0.1:8000. Press Ctrl+C to stop.

## Run without Docker

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000. The `--reload` option is for development.

To use a different model that you have already pulled:

```bash
OLLAMA_MODEL=llama3.2:1b uvicorn app:app --reload
```

## Tests

After the setup in "Run without Docker":

```bash
python -m pytest
```

The tests use a fake model, so they do not check answer quality or speed.

## Limitations

- Replies can be slow on a computer without a GPU.
- Replies are length-limited and may stop mid-sentence.
- Chat history is lost when the server restarts.
- There is no authentication. Do not expose the app to a network or the internet.
- The model can give wrong answers. Verify important information.

## Credits

Developed by NTCED. Llama 3.2 is made by Meta and has its own [license](https://developer.meta.com/ai/llama3_2/license/).