from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime
from groq import Groq

load_dotenv()

app = FastAPI(title="Study Bot API", description="AI Study Assistant with Memory")

# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)
db = client["studybot"]
chats_collection = db["chat_history"]

# Groq client (no LangChain)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are StudyBot, a helpful AI study assistant. 
Your role is to help students understand academic concepts, answer study-related questions, 
explain difficult topics clearly, provide examples, and support learning across all subjects.
Always be encouraging, patient, and educational in your responses.
If a question is not study-related, politely redirect the user to academic topics."""


class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    user_id: str
    session_id: str
    user_message: str
    bot_response: str
    timestamp: str


def get_chat_history(user_id: str, session_id: str, limit: int = 10):
    """Retrieve recent chat history from MongoDB."""
    history = list(
        chats_collection.find(
            {"user_id": user_id, "session_id": session_id},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)
    )
    return list(reversed(history))


def save_message(user_id: str, session_id: str, user_msg: str, bot_msg: str):
    """Save a chat exchange to MongoDB."""
    chats_collection.insert_one({
        "user_id": user_id,
        "session_id": session_id,
        "user_message": user_msg,
        "bot_response": bot_msg,
        "timestamp": datetime.utcnow().isoformat()
    })


def build_messages(history: list, new_message: str):
    """Build Groq-compatible message list with history for context-aware responses."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for chat in history:
        messages.append({"role": "user", "content": chat["user_message"]})
        messages.append({"role": "assistant", "content": chat["bot_response"]})
    messages.append({"role": "user", "content": new_message})
    return messages


@app.get("/")
def root():
    return {"message": "Welcome to Study Bot API!", "status": "running"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        # Get past conversation history
        history = get_chat_history(request.user_id, request.session_id)

        # Build messages with context
        messages = build_messages(history, request.message)

        # Get response from Groq directly
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
        )
        bot_reply = completion.choices[0].message.content

        # Save to MongoDB
        timestamp = datetime.utcnow().isoformat()
        save_message(request.user_id, request.session_id, request.message, bot_reply)

        return ChatResponse(
            user_id=request.user_id,
            session_id=request.session_id,
            user_message=request.message,
            bot_response=bot_reply,
            timestamp=timestamp
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history/{user_id}")
def get_history(user_id: str, session_id: str = "default", limit: int = 10):
    """Retrieve chat history for a user."""
    history = get_chat_history(user_id, session_id, limit)
    return {"user_id": user_id, "session_id": session_id, "history": history}


@app.delete("/history/{user_id}")
def clear_history(user_id: str, session_id: str = "default"):
    """Clear chat history for a user session."""
    result = chats_collection.delete_many({"user_id": user_id, "session_id": session_id})
    return {"message": f"Deleted {result.deleted_count} messages"}


@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}
