"""
FastAPI server for AI Digital Twin — powered by AWS Bedrock.

Supports:
  - Local file-based memory or S3 for conversation persistence
  - AWS Bedrock Nova models for AI responses
  - CORS for frontend integration
  - Health check endpoint
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from typing import Optional, List, Dict
import json
import uuid
from datetime import datetime
import boto3
from botocore.exceptions import ClientError
from context import prompt

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Digital Twin API",
    description="Conversational AI Digital Twin powered by AWS Bedrock",
    version="1.0.0",
)

# ── CORS ────────────────────────────────────────────────────────────────────
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ── AWS Bedrock Client ──────────────────────────────────────────────────────
bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=os.getenv("DEFAULT_AWS_REGION", "us-east-1"),
)

BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "global.amazon.nova-2-lite-v1:0")

# ── Memory Storage ──────────────────────────────────────────────────────────
USE_S3 = os.getenv("USE_S3", "false").lower() == "true"
S3_BUCKET = os.getenv("S3_BUCKET", "")
MEMORY_DIR = os.getenv("MEMORY_DIR", "../memory")

if USE_S3:
    s3_client = boto3.client("s3")


# ── Models ──────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


# ── Memory Management ──────────────────────────────────────────────────────
def _memory_key(session_id: str) -> str:
    return f"{session_id}.json"


def load_conversation(session_id: str) -> List[Dict]:
    """Load conversation history from S3 or local filesystem."""
    if USE_S3:
        try:
            resp = s3_client.get_object(Bucket=S3_BUCKET, Key=_memory_key(session_id))
            return json.loads(resp["Body"].read().decode("utf-8"))
        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchKey":
                return []
            raise
    else:
        file_path = os.path.join(MEMORY_DIR, _memory_key(session_id))
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                return json.load(f)
        return []


def save_conversation(session_id: str, messages: List[Dict]):
    """Persist conversation history to S3 or local filesystem."""
    if USE_S3:
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=_memory_key(session_id),
            Body=json.dumps(messages, indent=2),
            ContentType="application/json",
        )
    else:
        os.makedirs(MEMORY_DIR, exist_ok=True)
        file_path = os.path.join(MEMORY_DIR, _memory_key(session_id))
        with open(file_path, "w") as f:
            json.dump(messages, f, indent=2)


# ── Bedrock Integration ────────────────────────────────────────────────────
def call_bedrock(conversation: List[Dict], user_message: str) -> str:
    """Send conversation + new message to AWS Bedrock and return response."""
    messages = []

    # System context as first user turn
    messages.append({
        "role": "user",
        "content": [{"text": f"System: {prompt()}"}],
    })

    # Conversation history (last 50 messages ≈ 25 exchanges)
    for msg in conversation[-50:]:
        messages.append({
            "role": msg["role"],
            "content": [{"text": msg["content"]}],
        })

    # Current user message
    messages.append({
        "role": "user",
        "content": [{"text": user_message}],
    })

    try:
        response = bedrock_client.converse(
            modelId=BEDROCK_MODEL_ID,
            messages=messages,
            inferenceConfig={
                "maxTokens": 2000,
                "temperature": 0.7,
                "topP": 0.9,
            },
        )
        return response["output"]["message"]["content"][0]["text"]

    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "ValidationException":
            raise HTTPException(status_code=400, detail="Invalid message format for Bedrock")
        elif code == "AccessDeniedException":
            raise HTTPException(status_code=403, detail="Access denied to Bedrock model")
        else:
            raise HTTPException(status_code=500, detail=f"Bedrock error: {str(e)}")


# ── Routes ──────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "message": "AI Digital Twin API (Powered by AWS Bedrock)",
        "memory_enabled": True,
        "storage": "S3" if USE_S3 else "local",
        "ai_model": BEDROCK_MODEL_ID,
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "use_s3": USE_S3,
        "bedrock_model": BEDROCK_MODEL_ID,
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        session_id = request.session_id or str(uuid.uuid4())
        conversation = load_conversation(session_id)

        assistant_response = call_bedrock(conversation, request.message)

        now = datetime.now().isoformat()
        conversation.append({"role": "user", "content": request.message, "timestamp": now})
        conversation.append({"role": "assistant", "content": assistant_response, "timestamp": now})
        save_conversation(session_id, conversation)

        return ChatResponse(response=assistant_response, session_id=session_id)

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversation/{session_id}")
async def get_conversation(session_id: str):
    """Retrieve full conversation history for a session."""
    try:
        conversation = load_conversation(session_id)
        return {"session_id": session_id, "messages": conversation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
