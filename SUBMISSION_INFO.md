# 🏆 AI Fitness Coach - Submission Information

## Team Information

**Team Members Emails**: [Your team emails here]

**Project Title**: AI Fitness Coach - Intelligent Personal Training Assistant

**Project Description**: 
An AI-powered fitness coaching application that provides personalized workout recommendations, exercise database integration with inline video/image rendering, real-time web search for latest fitness information, and comprehensive user memory management for truly personalized fitness guidance.

## Technology Stack

### Core Technologies
- **Python 3.13** - Backend programming language
- **FastAPI** - High-performance web framework with async support
- **OpenAI API (via OpenRouter)** - LLM integration using NVIDIA Nemotron model
- **LlamaIndex** - Advanced memory management and RAG capabilities
- **FAISS** - Vector database for long-term memory storage

### Frontend
- **HTML5/CSS3/JavaScript (ES6+)** - Modern web frontend
- **Server-Sent Events (SSE)** - Real-time streaming responses
- **Marked.js** - Markdown rendering with syntax highlighting
- **Responsive Design** - Mobile and desktop support

### APIs & Services
- **NVIDIA Nemotron (via OpenRouter)** - Free 9B parameter LLM
- **Tavily API** - Real-time web search integration
- **ExerciseDB API (RapidAPI)** - 1000+ exercises with images and MP4 videos

### AI/ML Features
- **Tool Calling** - Dynamic function execution based on user intent
- **Streaming Responses** - Token-by-token generation via SSE
- **Short-term Memory** - Conversation buffer for context
- **Long-term Memory** - Vector-based storage with FAISS
- **User Profiles** - Persistent personalization data
- **Bilingual Support** - Chinese query → English API call

## Repository & Deployment

**Repository Link**: [Your GitHub repository URL]

**Deployed Application Link**: http://localhost:8002 (Local deployment ready)

**Note**: The application runs locally with all features enabled. For production deployment, refer to `/outline/6_local_deployment_guide.md`.

## Key Features

✅ **Personalized AI Coaching** - Context-aware fitness advice based on user profile
✅ **Exercise Database** - 1000+ exercises with inline images and MP4 videos
✅ **Real-time Web Search** - Latest fitness trends and information
✅ **Smart Suggestions** - Context-aware recommendations (60+ variants)
✅ **User Memory System** - Short-term + long-term memory management
✅ **Streaming Responses** - Real-time token-by-token display
✅ **Profile Management** - Track fitness level, goals, and progress
✅ **Inline Media Rendering** - Automatic detection and display of images/videos

## Quick Start

```bash
# 1. Clone repository
git clone [your-repo-url]
cd fitness_app

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys in secrets.env
# OPENROUTER_API_KEY=your_key
# TAVILY_API_KEY=your_key
# RAPIDAPI_KEY=your_key

# 5. Start server
bash start_frontend.sh

# 6. Visit http://localhost:8002
```

## Project Structure

```
fitness_app/
├── backend/                 # AI Agent & Memory System
│   ├── fitness_agent.py    # Core AI agent
│   ├── user_memory.py      # User profiles
│   ├── llama_memory.py     # Long-term memory
│   └── rag_system.py       # RAG knowledge base
│
├── frontend_web/            # Web Interface
│   ├── frontend.py         # FastAPI server
│   └── static/             # HTML/CSS/JS
│
├── outline/                 # Documentation (10 files)
└── README.md               # Project overview
```

## Documentation

All documentation is in `/outline/`:
- `1_task.md` - Task tracking (71.4% complete, 20/28 tasks)
- `2_requirements.md` - Functional & technical requirements
- `3_quickstart.md` - Setup and usage guide
- `4_project_structure.md` - Architecture overview
- `5_completion_summary.md` - What's been built
- `6_local_deployment_guide.md` - Deployment instructions
- `7_enhanced_features.md` - Advanced features
- `USER_MEMORY_SYSTEM.md` - Memory architecture
- `TROUBLESHOOTING.md` - Common issues
- `DEMO_GUIDE.md` - Demo walkthrough

## Completion Status

**Overall Progress**: 71.4% (20/28 tasks completed)

### ✅ Completed Features
- Core AI agent with tool calling
- Exercise database integration (ExerciseDB API)
- Web search integration (Tavily API)
- Streaming web frontend (FastAPI + SSE)
- User memory management (short + long term)
- User profile system
- Inline media rendering (images + videos)
- Smart context-aware suggestions
- Bilingual query support
- Markdown rendering with syntax highlighting

### 🚧 Future Enhancements
- RAG knowledge base (optional)
- Voice input/output
- Image recognition for equipment detection
- Multi-language UI
- Mobile app version

## Testing

The application is fully functional and tested with:
- ✅ Exercise recommendations with inline media
- ✅ Real-time web search
- ✅ User profile management
- ✅ Memory persistence across sessions
- ✅ Streaming responses
- ✅ Error handling and recovery

## Demo Queries

Try these to see the system in action:
1. "Show me 3 back exercises" - Returns exercises with images and videos
2. "Create a workout plan for beginners" - Personalized based on profile
3. "What are the latest fitness trends?" - Real-time web search
4. "How do I improve my pull-up form?" - AI coaching advice

## Contact

For questions or demo requests, contact: [Your team contact info]

---

**Built with ❤️ using NVIDIA Nemotron AI**

