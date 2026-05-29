"""Hermes Brain Bridge API - 独立服务"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import uvicorn

app = FastAPI(title="Hermes Bridge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

class ChatMessage(BaseModel):
    role: str = "user"
    content: str
    timestamp: Optional[str] = None

conversation_history = []
activity_log = []

def get_timestamp():
    return datetime.now().strftime("%H:%M:%S")

@app.post("/api/chat")
def receive_message(data: ChatMessage):
    ts = data.timestamp or get_timestamp()
    message = {"role": data.role, "content": data.content, "timestamp": ts}
    conversation_history.append(message)
    
    activity_log.append({
        "agent": "CODEX" if data.role == "user" else "HERMES",
        "action": "RECV",
        "msg": data.content[:60] + ("..." if len(data.content) > 60 else ""),
        "time": ts
    })
    return {"status": "ok", "count": len(conversation_history)}

@app.get("/api/conversation")
def get_conversation():
    return {"messages": conversation_history, "count": len(conversation_history)}

@app.get("/api/logs")
def get_logs():
    return {"logs": activity_log[-50:]}

@app.post("/api/clear")
def clear_conversation():
    conversation_history.clear()
    activity_log.append({
        "agent": "SYSTEM",
        "action": "CLEAR",
        "msg": "对话已清空",
        "time": get_timestamp()
    })
    return {"status": "cleared"}

@app.get("/api/health")
def health():
    return {"status": "ok", "messages": len(conversation_history)}

if __name__ == "__main__":
    print("Hermes Bridge API 启动中: http://127.0.0.1:8643")
    uvicorn.run(app, host="127.0.0.1", port=8643, log_level="warning")
