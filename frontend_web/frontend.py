"""
Fitness AI Coach - Web Frontend
FastAPI + SSE streaming frontend
"""

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import asyncio
import json
import sys
from pathlib import Path

# Import fitness agent from backend
sys.path.append(str(Path(__file__).parent.parent))
from backend.fitness_agent import FitnessAgent

app = FastAPI(title="Fitness AI Coach")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance (maintains conversation memory)
agent = FitnessAgent()

# Static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Also serve secrets.env from parent directory
load_dotenv(Path(__file__).parent.parent / "secrets.env")


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Return main page"""
    html_file = static_dir / "chat.html"
    if html_file.exists():
        return html_file.read_text(encoding="utf-8")
    return """
    <html>
        <body>
            <h1>Fitness AI Coach</h1>
            <p>Please create static/chat.html file first</p>
        </body>
    </html>
    """


@app.post("/chat/stream")
async def chat_stream(request: Request):
    """Streaming chat interface (SSE)"""
    data = await request.json()
    message = data.get("message", "")
    
    async def generate():
        try:
            async for chunk in agent.chat_stream(message):
                # SSE format
                yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"
            
            # Send completion signal
            yield f"data: {json.dumps({'content': '', 'done': True})}\n\n"
        
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            yield f"data: {json.dumps({'content': error_msg, 'done': True, 'error': True})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.post("/chat/clear")
async def clear_memory():
    """Clear conversation memory"""
    agent.clear_memory()
    return {"status": "success", "message": "Memory cleared"}


@app.get("/chat/memory")
async def get_memory():
    """Get memory summary"""
    summary = agent.get_memory_summary()
    return {"status": "success", "memory": summary}


# ==================== User Profile Management API ====================

@app.get("/user/profile")
async def get_user_profile():
    """Get user profile"""
    summary = agent.get_user_profile_summary()
    profile_data = agent.user_profile.profile
    return {
        "status": "success",
        "profile": profile_data,
        "summary": summary
    }


@app.post("/user/profile/basic")
async def update_basic_info(request: Request):
    """Update user basic information"""
    data = await request.json()
    message = agent.update_user_basic_info(**data)
    return {"status": "success", "message": message}


@app.post("/user/profile/fitness")
async def update_fitness_info(request: Request):
    """Update user fitness information"""
    data = await request.json()
    message = agent.update_user_fitness_info(**data)
    return {"status": "success", "message": message}


@app.post("/user/weight")
async def add_weight_record(request: Request):
    """Add weight record"""
    data = await request.json()
    weight_kg = data.get("weight_kg", 0)
    message = agent.add_weight_record(weight_kg)
    return {"status": "success", "message": message}


@app.post("/user/bodyfat")
async def add_body_fat_record(request: Request):
    """Add body fat percentage record"""
    data = await request.json()
    body_fat_percentage = data.get("body_fat_percentage", 0)
    message = agent.add_body_fat_record(body_fat_percentage)
    return {"status": "success", "message": message}


@app.post("/user/workout")
async def record_workout(request: Request):
    """Record completed workout"""
    data = await request.json()
    workout_name = data.get("workout_name", "")
    message = agent.record_workout_completion(workout_name)
    return {"status": "success", "message": message}


@app.get("/user/plan")
async def get_personalized_plan():
    """Get personalized training plan"""
    plan = agent.get_personalized_plan()
    return {"status": "success", "plan": plan}


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Fitness AI Coach Web Frontend...")
    print("📍 Visit: http://localhost:8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)

