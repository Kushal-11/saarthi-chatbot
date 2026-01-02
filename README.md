# Saarthi AI - Divine Guide Chatbot

A premium chat interface for Saarthi AI, powered by Bhagavad Gita wisdom. Choose between local Ollama models or Google Gemini API.

## Getting Started

Welcome! This guide will help you get Saarthi AI running in just a few minutes.

### Quick Start (3 Steps)

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install fastapi uvicorn chromadb sentence-transformers pandas huggingface-hub python-dotenv
```

#### 2. Run Setup Wizard

```bash
python setup.py
```

The wizard will:
- Check and install missing dependencies
- Initialize the database
- Guide you through AI provider setup (Ollama or Gemini)
- Create your `.env` configuration file

#### 3. Start the App

**Terminal 1 - Backend:**
```bash
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd saarthi-ui
npm install
npm run dev
```

**Open Browser:**
Visit `http://localhost:3000`

## Choose Your AI Provider

### Option 1: Ollama (Local - Free & Private)

**Best for:** Privacy, offline use, no API limits

1. Install [Ollama](https://ollama.ai/)
2. Pull a model: `ollama pull qwen3:1.7b`
3. In setup wizard, choose option 1 (Ollama)

**Recommended Models:**
- `qwen3:1.7b` - Good balance (default)
- `qwen2.5:1.5b` - Faster
- `phi3:mini` - Very fast

### Option 2: Gemini API (Cloud - Fast & Free)

**Best for:** Speed, quality, ease of setup

1. Get API key: https://makersuite.google.com/app/apikey
2. In setup wizard, choose option 2 (Gemini)
3. Paste your API key when prompted

## Manual Setup

If you prefer manual setup, follow these steps:

### Step 1: Install Dependencies

```bash
# Core dependencies
pip install fastapi uvicorn chromadb sentence-transformers pandas huggingface-hub python-dotenv

# Choose one or both AI providers:
pip install ollama              # For local models
pip install -U google-genai    # For Gemini API
```

### Step 2: Initialize Database

```bash
python ingest.py
```

This downloads and indexes the Bhagavad Gita dataset (~2-3 minutes).

### Step 3: Configure AI Provider

Create a `.env` file in the project root. You have two options:

#### Option A: Ollama (Local - Recommended for Privacy)

```env
AI_PROVIDER=ollama
OLLAMA_MODEL=qwen3:1.7b
MAX_RESPONSE_TOKENS=50
```

**Setup Ollama:**
1. Install [Ollama](https://ollama.ai/)
2. Pull a model: `ollama pull qwen3:1.7b`
3. Ensure Ollama service is running

#### Option B: Gemini API (Cloud - Recommended for Speed)

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GEMINI_MAX_TOKENS=500
GEMINI_TEMPERATURE=0.4
```

**Get API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a free API key
3. Copy it to your `.env` file

### Step 4: Start the Application

**Terminal 1 - Backend:**
```bash
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd saarthi-ui
npm install  # First time only
npm run dev
```

**Open Browser:**
Visit `http://localhost:3000`

## Which AI Provider Should I Choose?

### Choose Ollama if:
- You want complete privacy (runs locally)
- You want to use it offline
- You don't want API rate limits
- You have a decent CPU/GPU

### Choose Gemini if:
- You want the fastest responses (1-3 seconds)
- You want the highest quality responses
- You don't mind using an API key
- You want free tier access

**You can switch anytime** by changing `AI_PROVIDER` in your `.env` file!

## Verify Setup

Check if everything is configured correctly:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "ai_provider": "ollama",
  "database": "connected",
  "ollama": "connected"
}
```

## Troubleshooting

### Backend Issues

**"Ollama not found"**
- Install Ollama: https://ollama.ai/
- Ensure service is running: `ollama serve`
- Check model is installed: `ollama list`

**"Gemini API error"**
- Verify `GEMINI_API_KEY` in `.env` file
- Get a new key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- Check API key has proper permissions

**"Database not initialized"**
- Run: `python ingest.py`
- This may take 2-3 minutes on first run

**"Port already in use"**
- Change port: `uvicorn main:app --reload --port 8001`
- Update frontend API URL if needed

### Frontend Issues

**"Cannot connect to backend"**
- Ensure backend is running on `http://localhost:8000`
- Check for CORS errors in browser console
- Verify backend health: `curl http://localhost:8000/health`

**"npm install fails"**
- Update Node.js: `node --version` (need 18+)
- Clear cache: `npm cache clean --force`
- Try: `npm install --legacy-peer-deps`

## Project Structure

```
Saarthi chatbot/
├── main.py              # FastAPI backend
├── ingest.py            # Database initialization
├── setup.py             # Setup wizard
├── .env                 # Configuration (create this)
├── .env.example         # Example configuration
├── saarthi_db/          # ChromaDB database (auto-created)
└── saarthi-ui/          # Next.js frontend
    ├── app/
    │   ├── page.tsx     # Main chat interface
    │   └── components/  # React components
    └── package.json
```

## Configuration Options

All configuration is done via `.env` file:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `AI_PROVIDER` | `'ollama'` or `'gemini'` | `ollama` | No |
| `OLLAMA_MODEL` | Ollama model name | `qwen3:1.7b` | If using Ollama |
| `MAX_RESPONSE_TOKENS` | Max tokens for Ollama | `50` | No |
| `GEMINI_API_KEY` | Your Gemini API key | - | If using Gemini |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` | No |
| `GEMINI_MAX_TOKENS` | Max tokens for Gemini | `500` | No |
| `GEMINI_TEMPERATURE` | Temperature (0-1) | `0.4` | No |

## Features

- Modern Divine theme with Sacred Ivory background
- Verse Card component for Gita citations
- Animated message bubbles with Framer Motion
- Typing indicator with pulsing gold dots
- Quick action buttons for common queries
- Glass-morphism input bar with hover effects
- Hybrid AI system (Ollama or Gemini)
- Privacy-first with local Ollama option

## API Endpoints

- `GET /health` - Check system status
- `POST /chat` - Send a message to Saarthi

**Example:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_message": "What is the meaning of life?"}'
```

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## License

This project is open source and available for personal and educational use.

## Acknowledgments

- Bhagavad Gita dataset from HuggingFace
- Powered by Ollama and Google Gemini
- Built with FastAPI, Next.js, and Tailwind CSS

---

**Need help?** Run `python setup.py` for interactive setup, or check the troubleshooting section above.
