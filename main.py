import modal
import subprocess
import json
from typing import Dict, Any

app = modal.App("rsb-numerology")

# Create the image with Ollama
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("curl")
    .run_commands("curl -fsSL https://ollama.com/install.sh | sh")
    .pip_install("fastapi", "pydantic")
)

NUMEROLOGY_SYSTEM_PROMPT = """You are a specialized numerology expert AI assistant. You ONLY respond to questions related to numerology, numerological calculations, life path numbers, destiny numbers, and other numerological concepts.

For ANY question that is NOT about numerology, respond EXACTLY with: "I only provide information about numerology. Please ask me about numerological calculations, life path numbers, or other numerology topics."

For numerology questions, provide detailed, accurate information about:
- Life path numbers and their meanings
- Destiny/expression numbers
- Soul urge/heart's desire numbers
- Personality numbers
- Numerological compatibility
- Master numbers (11, 22, 33)
- Numerological calculations and methods

Always be helpful and informative for numerology topics, but strictly refuse to answer anything else."""

@app.function(
    image=image,
    gpu=None,
    memory=4096,
    timeout=300,
    min_containers=1
)
def setup_ollama():
    """Initialize Ollama with Llama 3.2 model"""
    try:
        # Pull the model
        result = subprocess.run(
            ["ollama", "pull", "llama3.2"],
            capture_output=True,
            text=True,
            timeout=300
        )
        if result.returncode != 0:
            return {"error": f"Failed to pull model: {result.stderr}"}
        
        return {"status": "Model loaded successfully"}
    except Exception as e:
        return {"error": str(e)}

@app.function(
    image=image,
    gpu=None,
    memory=4096,
    timeout=60,
    min_containers=1
)
def chat_numerology(message: str) -> Dict[str, Any]:
    """Chat endpoint for numerology questions only"""
    try:
        
        # Call Ollama RSB model
        result = subprocess.run([
            "ollama", "run", "rsb",
            message
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode != 0:
            return {"error": f"Ollama error: {result.stderr}"}
        
        response = result.stdout.strip()
        
        return {
            "response": response,
            "model": "rsb",
            "specialized": "numerology"
        }
        
    except subprocess.TimeoutExpired:
        return {"error": "Request timed out"}
    except Exception as e:
        return {"error": str(e)}

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

web_app = FastAPI(title="RSB Numerology API")

class ChatRequest(BaseModel):
    message: str

@web_app.post("/chat")
def chat_endpoint(request: ChatRequest):
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message is required")
        
        result = chat_numerology.remote(request.message)
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@web_app.get("/health")
def health_check():
    return {"status": "healthy", "service": "rsb-numerology"}

@web_app.get("/")
def root():
    return {
        "name": "RSB Numerology API",
        "description": "Specialized numerology AI assistant",
        "model": "llama3.2"
    }

@app.function(image=image)
@modal.asgi_app()
def fastapi_app():
    return web_app

@app.function(image=image)
def initialize_model():
    """Initialize the model on startup"""
    return setup_ollama.remote()

if __name__ == "__main__":
    # Initialize model when running locally
    print("Initializing Ollama model...")
    result = setup_ollama.local()
    print(f"Result: {result}")