# 💪 AI Fitness Coach

An intelligent fitness coaching application powered by AI agents, featuring personalized workout recommendations, exercise database integration, and user memory management.

## 🌟 Features

- **AI-Powered Coaching**: Natural language interaction for fitness guidance
- **Exercise Database**: Integration with ExerciseDB API for 1000+ exercises with images and videos
- **User Memory**: Short-term and long-term memory for personalized recommendations
- **Web Search**: Real-time fitness information via Tavily API
- **Streaming Responses**: Real-time SSE-based chat interface
- **User Profiles**: Track fitness level, goals, equipment, and progress

## 🛠️ Tech Stack

### Backend
- **Python 3.13**
- **FastAPI**: Web framework with SSE streaming
- **OpenAI API**: LLM integration via OpenRouter (NVIDIA Nemotron)
- **LlamaIndex**: User memory and context management
- **FAISS**: Vector storage for long-term memory

### Frontend
- **HTML/CSS/JavaScript**
- **Server-Sent Events (SSE)**: Real-time streaming
- **Marked.js**: Markdown rendering
- **Responsive Design**: Mobile and desktop support

### APIs
- **OpenRouter**: NVIDIA Nemotron model access
- **Tavily API**: Web search integration
- **ExerciseDB API**: Exercise database with media

## 📦 Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/fitness_app.git
cd fitness_app
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# or
.\venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create `secrets.env` file:
```env
OPENROUTER_API_KEY=your_openrouter_api_key
TAVILY_API_KEY=your_tavily_api_key
RAPIDAPI_KEY=your_rapidapi_key
```

## 🚀 Quick Start

### Start Web Frontend
```bash
bash start_frontend.sh
```

Then visit: **http://localhost:8002**

### Or Run Manually
```bash
source venv/bin/activate
python3 frontend.py
```

## 📁 Project Structure

```
fitness_app/
├── backend/                 # Backend AI Agent
│   ├── fitness_agent.py    # Core AI agent with tool calling
│   ├── user_memory.py      # User profile management
│   ├── llama_memory.py     # LlamaIndex memory integration
│   └── rag_system.py       # RAG knowledge base (optional)
│
├── frontend_web/            # Web Frontend
│   ├── frontend.py         # FastAPI server with SSE
│   └── static/
│       ├── chat.html       # Main chat interface
│       └── profile.html    # User profile settings
│
├── data/                    # Data Storage
│   ├── fitness-knowledge-base/  # RAG documents
│   └── vector_store/            # FAISS indexes
│
├── user_data/               # User Data
│   ├── *_profile.json      # User profiles
│   └── *_conversations.json # Conversation history
│
├── outline/                 # Documentation
│   ├── 1_task.md           # Task tracking
│   ├── 2_requirements.md   # Requirements spec
│   ├── 3_quickstart.md     # Quick start guide
│   └── ...
│
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── secrets.env.example     # Environment variables template
└── start_frontend.sh       # Quick start script
```

## 🎯 Usage Examples

### Basic Workout Recommendations
```
User: "Recommend 3 back exercises"
AI: [Returns exercises with images and videos inline]
```

### Search Latest Information
```
User: "What are the latest fitness trends in 2025?"
AI: [Searches web and provides up-to-date information]
```

### Personalized Advice
```
User: "Create a beginner workout plan for me"
AI: [Uses your profile (fitness level, equipment, goals) to generate custom plan]
```

## 🔧 Key Components

### FitnessAgent (`fitness_agent.py`)
- Tool calling: `search_exercises`, `search_web`, `search_exercise_videos`
- Memory management: Short-term conversation buffer
- Streaming responses: Async generator for SSE
- Bilingual support: Chinese query → English API call

### UserProfile (`user_memory.py`)
- Basic info: Name, age, gender, height, weight
- Fitness info: Level, goals, equipment, schedule
- Progress tracking: Weight, body fat, workout completions

### LlamaMemory (`llama_memory.py`)
- Long-term memory: Vector-based storage with FAISS
- Context retrieval: Relevant past conversations
- User-specific: Separate storage per user

### RAGSystem (`rag_system.py`)
- Knowledge base: Fitness, nutrition, recovery documents
- Vector search: FAISS-based retrieval
- Optional: Can run without RAG

## 📚 Documentation

- **[Task Tracking](outline/1_task.md)**: Project progress and completed tasks
- **[Requirements](outline/2_requirements.md)**: Functional and technical requirements
- **[Quick Start](outline/3_quickstart.md)**: Detailed setup guide
- **[Project Structure](outline/4_project_structure.md)**: Architecture overview
- **[Completion Summary](outline/5_completion_summary.md)**: What's been built
- **[Local Deployment](outline/6_local_deployment_guide.md)**: Production deployment
- **[Enhanced Features](outline/7_enhanced_features.md)**: Advanced capabilities
- **[User Memory System](outline/USER_MEMORY_SYSTEM.md)**: Memory architecture
- **[Troubleshooting](outline/TROUBLESHOOTING.md)**: Common issues and fixes
- **[Demo Guide](outline/DEMO_GUIDE.md)**: Demo walkthrough

## 🚀 Deployment

### Quick Deploy to Cloud

**Option 1: Railway (Recommended)** ⭐
```bash
# 1. Visit https://railway.app/
# 2. Connect GitHub repo
# 3. Add environment variables
# 4. Deploy! (2 minutes)
```

**Option 2: Vercel (Current)** 
```bash
# If you're seeing 404 errors, run:
bash deploy_vercel.sh

# Or manually:
git add api/ vercel.json requirements.txt
git commit -m "Fix Vercel deployment"
git push origin main
```

**Option 3: Render.com**
```bash
# 1. Visit https://render.com/
# 2. New Web Service → Connect repo
# 3. Build: pip install -r requirements.txt
# 4. Start: uvicorn frontend_web.frontend:app --host 0.0.0.0 --port $PORT
```

📚 **Deployment Guides:**
- **Quick Deploy**: [QUICK_DEPLOY.md](QUICK_DEPLOY.md)
- **Vercel Specific**: [VERCEL_DEPLOY.md](VERCEL_DEPLOY.md)
- **All Platforms**: [outline/8_deployment_guide.md](outline/8_deployment_guide.md)

---

## 🔐 API Keys Setup

### 1. OpenRouter (NVIDIA Nemotron)
- Sign up: https://openrouter.ai/
- Free tier available
- Get API key from dashboard

### 2. Tavily API (Web Search)
- Sign up: https://tavily.com/
- Free tier: 1000 requests/month
- Get API key from account settings

### 3. RapidAPI (ExerciseDB)
- Sign up: https://rapidapi.com/
- Subscribe to ExerciseDB API (free tier available)
- Get API key from dashboard

## 🎨 Features Highlights

### Inline Media Rendering
- Images and videos appear **directly below** exercise descriptions
- Automatic URL detection and rendering
- Lazy loading for performance
- Error handling with fallback messages

### Smart Suggestions
- Context-aware suggestions based on last AI response
- 60+ suggestion variants across 15+ categories
- Detects: body parts, exercise types, goals, nutrition, recovery

### Streaming Responses
- Real-time token-by-token display
- Server-Sent Events (SSE) for reliable streaming
- Markdown rendering with syntax highlighting
- Smooth user experience

### User Memory
- **Short-term**: Current conversation context (last 10 messages)
- **Long-term**: Vector-based storage of all conversations
- **Profile**: Persistent user data (fitness level, goals, progress)

## 🧪 Testing

The system is ready to use! Test with these queries:
- "Show me 3 back exercises"
- "Create a workout plan for beginners"
- "What are the best stretches for lower back pain?"
- "Search for latest fitness trends"

## 📊 Progress

**Completion**: 71.4% (20/28 tasks)

✅ **Completed**:
- MVP Features (7/7)
- User memory system
- Exercise database integration
- Web search integration
- Streaming frontend
- User profile management
- Inline media rendering

⏳ **Pending**:
- RAG knowledge base (optional)
- Voice input/output
- Image recognition
- Multi-language UI

## 🤝 Team Information

**Project**: AI Fitness Coach
**Description**: Intelligent fitness coaching with AI agents, exercise database, and personalized recommendations
**Technology Stack**: Python, FastAPI, OpenAI API, LlamaIndex, FAISS, NVIDIA Nemotron, Tavily API, ExerciseDB API
**Repository**: [Link to your repo]
**Deployed Link**: [If deployed]

## 📝 License

[Your License Here]

## 👥 Contributors

[Your Team Members Here]

---

**Built with ❤️ using NVIDIA Nemotron AI**
# fitness_ai_agent_app
# Vercel Deployment
