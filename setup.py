#!/usr/bin/env python3
"""
Saarthi AI Setup Wizard
Helps users configure the chatbot with either Ollama (local) or Gemini (API)
"""

import os
import sys
import subprocess

def print_header():
    print("\n" + "="*60)
    print("  Saarthi AI - Setup Wizard")
    print("="*60 + "\n")

def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    required = {
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'chromadb': 'chromadb',
        'sentence_transformers': 'sentence-transformers',
        'dotenv': 'python-dotenv'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [MISSING] {package}")
            missing.append(package)
    
    if missing:
        print(f"\n[WARNING] Missing packages: {', '.join(missing)}")
        install = input("Install missing packages? (y/n): ").lower().strip()
        if install == 'y':
            print(f"\nInstalling: {', '.join(missing)}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)
            print("[OK] Installation complete!\n")
        else:
            print("[WARNING] Please install missing packages manually before continuing.\n")
            return False
    else:
        print("[OK] All core dependencies installed!\n")
    
    return True

def check_database():
    """Check if database is initialized"""
    db_path = "./saarthi_db"
    if os.path.exists(db_path) and os.listdir(db_path):
        print("[OK] Database already initialized\n")
        return True
    else:
        print("[WARNING] Database not found. You'll need to run 'python ingest.py' to initialize it.\n")
        return False

def setup_ai_provider():
    """Interactive setup for AI provider"""
    print("AI Provider Setup")
    print("-" * 60)
    print("Choose your AI provider:")
    print("  1. Ollama (Local) - Free, private, works offline")
    print("  2. Gemini API (Cloud) - Fast, requires API key")
    print("  3. Skip (configure manually in .env)")
    print()
    
    choice = input("Enter choice (1/2/3): ").strip()
    
    if choice == "1":
        return setup_ollama()
    elif choice == "2":
        return setup_gemini()
    else:
        print("[SKIP] Skipping AI provider setup. Configure manually in .env file.\n")
        return None

def setup_ollama():
    """Setup Ollama configuration"""
    print("\nSetting up Ollama...")
    
    # Check if Ollama is installed
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("[OK] Ollama is installed")
        else:
            print("[WARNING] Ollama command found but may not be working properly")
    except (subprocess.TimeoutError, FileNotFoundError):
        print("[ERROR] Ollama not found. Please install from https://ollama.ai/")
        install = input("Continue anyway? (y/n): ").lower().strip()
        if install != 'y':
            return None
    
    # Check available models
    print("\nChecking available models...")
    try:
        result = subprocess.run(['ollama', 'list'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(result.stdout)
            print("[TIP] If no models listed, run: ollama pull qwen3:1.7b")
        else:
            print("[WARNING] Could not list models. Make sure Ollama service is running.")
    except Exception as e:
        print(f"[WARNING] Could not check models: {e}")
    
    # Get model choice
    print("\nEnter Ollama model name (e.g., qwen3:1.7b, phi3:mini):")
    model = input("Model [qwen3:1.7b]: ").strip() or "qwen3:1.7b"
    
    max_tokens = input("Max response tokens [50]: ").strip() or "50"
    
    config = {
        'AI_PROVIDER': 'ollama',
        'OLLAMA_MODEL': model,
        'MAX_RESPONSE_TOKENS': max_tokens
    }
    
    print(f"\n[OK] Ollama configured: {model}\n")
    return config

def setup_gemini():
    """Setup Gemini API configuration"""
    print("\nSetting up Google Gemini API...")
    print("Get your API key from: https://makersuite.google.com/app/apikey\n")
    
    api_key = input("Enter your Gemini API key: ").strip()
    
    if not api_key:
        print("[ERROR] API key is required for Gemini")
        return None
    
    # Check if google-genai is installed
    try:
        import google.genai
        print("[OK] google-genai package is installed")
    except ImportError:
        print("[WARNING] google-genai package not found")
        install = input("Install it now? (y/n): ").lower().strip()
        if install == 'y':
            print("Installing google-genai...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", "google-genai"])
            print("[OK] Installation complete!\n")
        else:
            print("[WARNING] Please install: pip install -U google-genai\n")
            return None
    
    model = input("Gemini model [gemini-2.5-flash]: ").strip() or "gemini-2.5-flash"
    max_tokens = input("Max tokens [500]: ").strip() or "500"
    temperature = input("Temperature [0.4]: ").strip() or "0.4"
    
    config = {
        'AI_PROVIDER': 'gemini',
        'GEMINI_API_KEY': api_key,
        'GEMINI_MODEL': model,
        'GEMINI_MAX_TOKENS': max_tokens,
        'GEMINI_TEMPERATURE': temperature
    }
    
    print(f"\n[OK] Gemini configured: {model}\n")
    return config

def write_env_file(config):
    """Write configuration to .env file"""
    env_path = ".env"
    
    if config:
        print(f"Writing configuration to {env_path}...")
        with open(env_path, 'w') as f:
            f.write("# AI Provider Configuration\n")
            f.write(f"AI_PROVIDER={config.get('AI_PROVIDER', 'ollama')}\n\n")
            
            if config.get('AI_PROVIDER') == 'ollama':
                f.write("# Ollama Configuration\n")
                f.write(f"OLLAMA_MODEL={config.get('OLLAMA_MODEL', 'qwen3:1.7b')}\n")
                f.write(f"MAX_RESPONSE_TOKENS={config.get('MAX_RESPONSE_TOKENS', '50')}\n\n")
                f.write("# Gemini Configuration (not used)\n")
                f.write("# GEMINI_API_KEY=your_api_key_here\n")
                f.write("# GEMINI_MODEL=gemini-2.5-flash\n")
                f.write("# GEMINI_MAX_TOKENS=500\n")
                f.write("# GEMINI_TEMPERATURE=0.4\n")
            else:
                f.write("# Gemini Configuration\n")
                f.write(f"GEMINI_API_KEY={config.get('GEMINI_API_KEY')}\n")
                f.write(f"GEMINI_MODEL={config.get('GEMINI_MODEL', 'gemini-2.5-flash')}\n")
                f.write(f"GEMINI_MAX_TOKENS={config.get('GEMINI_MAX_TOKENS', '500')}\n")
                f.write(f"GEMINI_TEMPERATURE={config.get('GEMINI_TEMPERATURE', '0.4')}\n\n")
                f.write("# Ollama Configuration (not used)\n")
                f.write("# OLLAMA_MODEL=qwen3:1.7b\n")
                f.write("# MAX_RESPONSE_TOKENS=50\n")
        
        print(f"[OK] Configuration saved to {env_path}\n")
    else:
        print(f"[WARNING] No configuration to write. Create {env_path} manually.\n")

def main():
    print_header()
    
    print("This wizard will help you set up Saarthi AI chatbot.\n")
    
    # Check dependencies
    if not check_dependencies():
        print("[ERROR] Please install missing dependencies and run setup again.")
        return
    
    # Check database
    db_initialized = check_database()
    if not db_initialized:
        init_db = input("Initialize database now? (y/n): ").lower().strip()
        if init_db == 'y':
            print("\nInitializing database (this may take a few minutes)...")
            try:
                subprocess.check_call([sys.executable, "ingest.py"])
                print("[OK] Database initialized!\n")
            except Exception as e:
                print(f"[ERROR] Error initializing database: {e}\n")
                print("[WARNING] You can run 'python ingest.py' manually later.\n")
    
    # Setup AI provider
    config = setup_ai_provider()
    
    # Write .env file
    if config:
        write_env_file(config)
    
    # Final instructions
    print("="*60)
    print("[OK] Setup Complete!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Start backend:  uvicorn main:app --reload --port 8000")
    print("  2. Start frontend: cd saarthi-ui && npm run dev")
    print("  3. Open browser:  http://localhost:3000")
    print("\n[TIP] To change AI provider later, edit the .env file\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[WARNING] Setup cancelled by user.")
        sys.exit(1)

