import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai

load_dotenv()
print("API KEY FOUND:", bool(os.getenv("GEMINI_API_KEY")))
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise RuntimeError("Gemini API key missing in .env")

client = genai.Client(api_key=API_KEY)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    messages: list[dict]


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/chat")
def chat(data: ChatRequest):
    try:
        history = []

        for msg in data.messages:
            role = msg.get("role")
            content = msg.get("content", "")

            if role not in ["user", "model"]:
                raise HTTPException(400, "Invalid role")

            if not isinstance(content, str) or not content.strip():
                raise HTTPException(400, "Invalid message")

            history.append({
                "role": role,
                "parts": [{"text": content[:5000]}]
            })

        if not history or history[-1]["role"] != "user":
            raise HTTPException(400, "Send a user message")

        response = client.models.generate_content(
            model=MODEL,
            contents=history,
            config={
                "system_instruction": (
                    "You are a helpful AI chatbot. "
                    "Answer clearly and simply."
                )
            }
        )

        if not response.text:
            raise ValueError("Empty Gemini response")

        return {"reply": response.text}

    except HTTPException:
        raise

    except Exception as e:
        print("Gemini error:", e)
        raise HTTPException(
            status_code=502,
            detail="Gemini API error. Check your API key, model and quota."
        )


@app.get("/health")
def health():
    return {"status": "running", "model": MODEL}
