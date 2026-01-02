from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chromadb
from chromadb.utils import embedding_functions
import logging
import asyncio
import time
import os
from concurrent.futures import ThreadPoolExecutor

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    logging.warning("python-dotenv not installed. Install with: pip install python-dotenv")

# Try to import httpx for faster HTTP API calls
try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION - Choose your AI provider
# ============================================================================
# AI_PROVIDER options:
#   'ollama'  - Use local Ollama models (requires Ollama installed)
#   'gemini'  - Use Google Gemini API (requires GEMINI_API_KEY in .env)
AI_PROVIDER = os.getenv("AI_PROVIDER", "ollama").lower()  # Default to ollama

# Ollama Configuration (only used if AI_PROVIDER='ollama')
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:1.7b")  # Model to use
MAX_RESPONSE_TOKENS = int(os.getenv("MAX_RESPONSE_TOKENS", "50"))  # Response length limit
REQUEST_TIMEOUT = None  # Timeout disabled - requests can take as long as needed

# Gemini Configuration (only used if AI_PROVIDER='gemini')
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")  # Fast and free tier
GEMINI_MAX_TOKENS = int(os.getenv("GEMINI_MAX_TOKENS", "500"))
GEMINI_TEMPERATURE = float(os.getenv("GEMINI_TEMPERATURE", "0.4"))
# ============================================================================

# Thread pool for running synchronous Ollama calls
executor = ThreadPoolExecutor(max_workers=2)

# Try to import Ollama
try:
    import ollama
    HAS_OLLAMA = True
    logger.info("Ollama library imported successfully")
except ImportError:
    HAS_OLLAMA = False
    ollama = None
    logger.warning("Ollama library not found. Install with: pip install ollama")

# Try to import Gemini
try:
    from google import genai
    HAS_GEMINI = True
    logger.info("Google Gemini library imported successfully")
except ImportError:
    HAS_GEMINI = False
    genai = None
    logger.warning("Google Gemini library not found. Install with: pip install -U google-genai")

# Initialize Gemini client if using Gemini
gemini_client = None
if AI_PROVIDER == "gemini" and HAS_GEMINI:
    if GEMINI_API_KEY:
        try:
            gemini_client = genai.Client(api_key=GEMINI_API_KEY)
            logger.info("Gemini client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            gemini_client = None
    else:
        logger.warning("GEMINI_API_KEY not found in environment. Set it in .env file")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# Use the same LOCAL embedding function as ingest.py
local_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Initialize ChromaDB
try:
    client = chromadb.PersistentClient(path="./saarthi_db")
    collection = client.get_collection(name="gita_wisdom", embedding_function=local_ef)
    logger.info("ChromaDB collection loaded successfully")
except Exception as e:
    logger.error(f"Error loading ChromaDB: {e}")
    collection = None

class ChatRequest(BaseModel):
    user_message: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    health_status = {
        "status": "ok",
        "ai_provider": AI_PROVIDER,
        "database": "connected" if collection else "not initialized"
    }
    
    if AI_PROVIDER == "ollama":
        try:
            if HAS_OLLAMA and ollama:
                loop = asyncio.get_event_loop()
                models = await loop.run_in_executor(executor, ollama.list)
                health_status["ollama"] = "connected"
                health_status["ollama_model"] = OLLAMA_MODEL
            else:
                health_status["ollama"] = "not installed"
        except Exception as e:
            health_status["ollama"] = f"error: {str(e)}"
    
    elif AI_PROVIDER == "gemini":
        if HAS_GEMINI and gemini_client:
            health_status["gemini"] = "connected"
            health_status["gemini_model"] = GEMINI_MODEL
        else:
            health_status["gemini"] = "not configured" if not GEMINI_API_KEY else "error"
    
    return health_status

@app.post("/chat")
async def chat_with_saarthi(request: ChatRequest):
    try:
        # Validate input
        if not request.user_message or not request.user_message.strip():
            raise HTTPException(status_code=400, detail="User message cannot be empty")
        
        # Retrieve relevant context from database
        verse = ""
        if collection:
            try:
                results = collection.query(query_texts=[request.user_message], n_results=1)
                if results['documents'] and len(results['documents'][0]) > 0:
                    verse = results['documents'][0][0]
                    logger.info(f"Found verse context: {verse[:50]}...")
                else:
                    verse = "Bhagavad Gita wisdom"
                    logger.warning("No verse found in database, using default context")
            except Exception as e:
                logger.error(f"Database query error: {e}")
                verse = "Bhagavad Gita wisdom"
        else:
            verse = "Bhagavad Gita wisdom"
            logger.warning("Database not initialized, using default context")

        # Create system prompt
        verse_short = verse[:150] if len(verse) > 150 else verse
        system_prompt = f"""You are Saarthi, a spiritual guide. Give brief, compassionate answers (2-3 sentences max).
Gita context: {verse_short}
Answer in the same language as the question.
Respond directly and concisely. Do not use internal reasoning or <thought> tags. Speak immediately as Saarthi."""

        start_time = time.time()
        reply_content = ""
        
        # Route to appropriate AI provider
        if AI_PROVIDER == "gemini":
            # Use Gemini API
            if not HAS_GEMINI:
                raise HTTPException(
                    status_code=500, 
                    detail="Google Gemini library not installed. Install with: pip install -U google-genai"
                )
            if not gemini_client:
                error_msg = "Gemini client not initialized. "
                if not GEMINI_API_KEY:
                    error_msg += "GEMINI_API_KEY not found in .env file. Get your key from: https://makersuite.google.com/app/apikey"
                else:
                    error_msg += "Failed to initialize client. Check your GEMINI_API_KEY in .env file."
                raise HTTPException(status_code=500, detail=error_msg)
            
            logger.info(f"Using Gemini API with model: {GEMINI_MODEL}")
            
            try:
                # Call Gemini API
                prompt = f"{system_prompt}\n\nUser: {request.user_message}\n\nAnswer directly as Saarthi:"
                
                response = gemini_client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config={
                        "temperature": GEMINI_TEMPERATURE,
                        "max_output_tokens": GEMINI_MAX_TOKENS,
                    }
                )
                
                reply_content = response.text
                elapsed = time.time() - start_time
                logger.info(f"Received response from Gemini in {elapsed:.2f} seconds")
                
            except Exception as e:
                logger.error(f"Gemini API error: {str(e)}", exc_info=True)
                raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")
        
        elif AI_PROVIDER == "ollama":
            # Use Ollama (local models)
            if not HAS_OLLAMA or not ollama:
                raise HTTPException(
                    status_code=500, 
                    detail="Ollama not installed. Install with: pip install ollama and ensure Ollama service is running"
                )
            
            timeout_str = f"{REQUEST_TIMEOUT}s" if REQUEST_TIMEOUT is not None else "disabled"
            logger.info(f"Using Ollama with model: {OLLAMA_MODEL}, max_tokens: {MAX_RESPONSE_TOKENS}, timeout: {timeout_str}")
            
            loop = asyncio.get_event_loop()
            response = None
            
            try:
                # Try using HTTP API directly first (often faster and more reliable)
                if HAS_HTTPX:
                    try:
                        async def call_ollama_http():
                            timeout_config = httpx.Timeout(None, connect=10.0)
                            async with httpx.AsyncClient(timeout=timeout_config) as client:
                                resp = await client.post(
                                    "http://localhost:11434/api/chat",
                                    json={
                                        "model": OLLAMA_MODEL,
                                        "messages": [
                                            {"role": "system", "content": system_prompt},
                                            {"role": "user", "content": request.user_message}
                                        ],
                                        "options": {
                                            "num_predict": MAX_RESPONSE_TOKENS,
                                            "temperature": 0.5,
                                            "top_p": 0.85,
                                            "repeat_penalty": 1.1,
                                        },
                                        "stream": False
                                    }
                                )
                                resp.raise_for_status()
                                return resp.json()
                        
                        if REQUEST_TIMEOUT is not None:
                            response = await asyncio.wait_for(call_ollama_http(), timeout=REQUEST_TIMEOUT)
                        else:
                            response = await call_ollama_http()
                        logger.info("Successfully used HTTP API for Ollama call")
                    except Exception as e:
                        logger.warning(f"HTTP API error: {type(e).__name__}: {str(e)}, trying Python library")
                        response = None
                
                # Fallback to Python library if HTTP failed or not available
                if response is None:
                    logger.info("Using Python ollama library")
                    def call_ollama():
                        try:
                            return ollama.chat(
                                model=OLLAMA_MODEL,
                                messages=[
                                    {'role': 'system', 'content': system_prompt},
                                    {'role': 'user', 'content': request.user_message}
                                ],
                                options={
                                    'num_predict': MAX_RESPONSE_TOKENS,
                                    'temperature': 0.5,
                                    'top_p': 0.85,
                                    'repeat_penalty': 1.1,
                                }
                            )
                        except TypeError:
                            try:
                                return ollama.chat(
                                    model=OLLAMA_MODEL,
                                    messages=[
                                        {'role': 'system', 'content': system_prompt},
                                        {'role': 'user', 'content': request.user_message}
                                    ],
                                    options={'num_predict': MAX_RESPONSE_TOKENS}
                                )
                            except:
                                return ollama.chat(
                                    model=OLLAMA_MODEL,
                                    messages=[
                                        {'role': 'system', 'content': system_prompt},
                                        {'role': 'user', 'content': request.user_message}
                                    ]
                                )
                    
                    if REQUEST_TIMEOUT is not None:
                        response = await asyncio.wait_for(
                            loop.run_in_executor(executor, call_ollama),
                            timeout=REQUEST_TIMEOUT
                        )
                    else:
                        response = await loop.run_in_executor(executor, call_ollama)
                
                elapsed = time.time() - start_time
                logger.info(f"Received response from Ollama in {elapsed:.2f} seconds")
                
                # Extract response content
                if not isinstance(response, dict):
                    logger.error(f"Unexpected response type: {type(response)}")
                    raise HTTPException(status_code=500, detail="Unexpected response format from Ollama")
                
                reply_content = response.get('message', {}).get('content', '')
                if not reply_content:
                    reply_content = response.get('content', '')
                
            except asyncio.TimeoutError:
                if REQUEST_TIMEOUT is not None:
                    elapsed = time.time() - start_time
                    logger.error(f"Ollama request timed out after {elapsed:.2f} seconds")
                    raise HTTPException(status_code=504, detail="Response generation timed out. Please try a shorter question.")
                else:
                    raise
        else:
            raise HTTPException(
                status_code=500, 
                detail=f"Invalid AI_PROVIDER: '{AI_PROVIDER}'. Must be 'ollama' or 'gemini'. Check your .env file or run 'python setup.py' to configure."
            )
        
        if not reply_content:
            logger.error("Empty response from AI model")
            raise HTTPException(status_code=500, detail="Empty response from AI model")
        
        # Truncate if response is too long (safety check)
        if len(reply_content) > 1000:
            reply_content = reply_content[:1000] + "..."
            logger.warning("Response truncated to 1000 characters")
        
        return {
            "reply": reply_content,
            "source": verse
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat_with_saarthi: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
