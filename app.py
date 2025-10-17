from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

app = FastAPI()

# --- simple health check ---
@app.get("/ping")
def ping():
    return {"ok": True, "message": "hello from your server"}

# --- step 2: POST/ chat ----
# 1) Define the expected inptu JSON shape
class ChatIn(BaseModel):
    message: str

class ChatOut(BaseModel):
    original: str
    uppercased: str
    word_count: int


def to_upper(text: str) -> str:
    return text.upper()

def count_words(text: str) -> int:
    return len([w for w in text.split() if w.strip()])

@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn):
    # function 1
    up = to_upper(payload.message)
    # function 2
    wc = count_words(payload.message)
    # combine into a result JSON
    return ChatOut(original=payload.message, uppercased=up, word_count=wc)

# ---------- step 3: read a file from disk (input handling) ----------
# allow only files inside this base directory for safety
BASE_DIR = os.path.abspath(os.path.dirname(__file__))        # project root
ALLOW_DIR = os.path.join(BASE_DIR, "test_data")              # adjust if you want another folder

class ReadFileIn(BaseModel):
    path: str  # e.g. "test_data/person_bio.txt"

class ReadFileOut(BaseModel):
    resolved_path: str
    size_bytes: int
    preview: str  # first few hundred chars (so responses stay small)

def safe_resolve(user_path: str) -> str:
    """
    Join and normalize the user path and ensure it stays under ALLOW_DIR.
    Prevents path traversal like "../../etc/passwd".
    """
    # convert relative to absolute based on project root
    abs_path = os.path.abspath(os.path.join(BASE_DIR, user_path))
    # ensure it's inside ALLOW_DIR
    allow = os.path.commonpath([ALLOW_DIR])
    target = os.path.commonpath([ALLOW_DIR, abs_path])
    if allow != target:
        raise HTTPException(status_code=400, detail="Path not allowed. Must be under test_data/")
    return abs_path

@app.post("/read-file", response_model=ReadFileOut)
def read_file(body: ReadFileIn):
    abs_path = safe_resolve(body.path)
    if not os.path.isfile(abs_path):
        raise HTTPException(status_code=404, detail="File not found")
    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            data = f.read()
    except UnicodeDecodeError:
        raise HTTPException(status_code=415, detail="Not a UTF-8 text file")

    preview = data[:800]  # keep the response small
    return ReadFileOut(resolved_path=abs_path, size_bytes=len(data), preview=preview)


