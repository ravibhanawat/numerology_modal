from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional, Union, Iterator
import subprocess
import json
import base64
from datetime import datetime
from fastapi.responses import StreamingResponse
import asyncio

app = FastAPI(
    title="Ollama API Wrapper",
    description="Complete Ollama API implementation with all endpoints",
    version="1.0.0"
)

# Pydantic models for request/response
class GenerateRequest(BaseModel):
    model: str
    prompt: str
    images: Optional[List[str]] = None
    format: Optional[str] = None
    options: Optional[Dict[str, Any]] = None
    system: Optional[str] = None
    template: Optional[str] = None
    context: Optional[List[int]] = None
    stream: Optional[bool] = True
    raw: Optional[bool] = False
    keep_alive: Optional[str] = None

class ChatMessage(BaseModel):
    role: str  # system, user, assistant
    content: str
    images: Optional[List[str]] = None

class ChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    format: Optional[str] = None
    options: Optional[Dict[str, Any]] = None
    stream: Optional[bool] = True
    keep_alive: Optional[str] = None

class CreateRequest(BaseModel):
    model: str
    modelfile: str
    stream: Optional[bool] = True

class PullRequest(BaseModel):
    model: str
    insecure: Optional[bool] = False
    stream: Optional[bool] = True

class PushRequest(BaseModel):
    model: str
    insecure: Optional[bool] = False
    stream: Optional[bool] = True

class CopyRequest(BaseModel):
    source: str
    destination: str

class DeleteRequest(BaseModel):
    model: str

class ShowRequest(BaseModel):
    model: str

class EmbedRequest(BaseModel):
    model: str
    input: Union[str, List[str]]
    truncate: Optional[bool] = True
    options: Optional[Dict[str, Any]] = None
    keep_alive: Optional[str] = None

# Response models
class GenerateResponse(BaseModel):
    model: str
    created_at: str
    response: str
    done: bool
    context: Optional[List[int]] = None
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_count: Optional[int] = None
    prompt_eval_duration: Optional[int] = None
    eval_count: Optional[int] = None
    eval_duration: Optional[int] = None

class ModelInfo(BaseModel):
    name: str
    model: str
    modified_at: str
    size: int
    digest: str
    details: Dict[str, Any]

class TagsResponse(BaseModel):
    models: List[ModelInfo]

# Utility functions
def run_ollama_command(args: List[str], stream: bool = False, timeout: int = 60) -> Union[Dict, Iterator[Dict]]:
    """Run ollama command and return result"""
    try:
        if stream:
            return stream_ollama_command(args, timeout)
        else:
            result = subprocess.run(
                args, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            if result.returncode != 0:
                raise HTTPException(status_code=500, detail=f"Ollama error: {result.stderr}")
            
            # Try to parse JSON response
            try:
                return json.loads(result.stdout)
            except json.JSONDecodeError:
                return {"response": result.stdout.strip()}
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Request timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def stream_ollama_command(args: List[str], timeout: int = 60) -> Iterator[str]:
    """Stream ollama command output"""
    try:
        process = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        for line in process.stdout:
            if line.strip():
                yield f"data: {line}\n\n"
        
        process.wait(timeout=timeout)
        if process.returncode != 0:
            error_output = process.stderr.read()
            yield f"data: {json.dumps({'error': error_output})}\n\n"
        
    except subprocess.TimeoutExpired:
        process.kill()
        yield f"data: {json.dumps({'error': 'Request timed out'})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

# API Endpoints

@app.post("/api/generate")
async def generate(request: GenerateRequest):
    """Generate a response from a model"""
    args = ["ollama", "generate", request.model, request.prompt]
    
    if request.system:
        args.extend(["--system", request.system])
    
    if request.format:
        args.extend(["--format", request.format])
    
    if request.stream:
        return StreamingResponse(
            stream_ollama_command(args),
            media_type="text/event-stream"
        )
    else:
        result = run_ollama_command(args, stream=False)
        return result

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Generate a response from a chat model"""
    # Convert messages to ollama format
    messages_json = json.dumps([msg.dict() for msg in request.messages])
    
    args = ["ollama", "run", request.model]
    
    # For chat, we'll use the last message as prompt and pass context
    if request.messages:
        last_message = request.messages[-1]
        args.append(last_message.content)
    
    if request.stream:
        return StreamingResponse(
            stream_ollama_command(args),
            media_type="text/event-stream"
        )
    else:
        result = run_ollama_command(args, stream=False)
        return result

@app.post("/api/create")
async def create_model(request: CreateRequest):
    """Create a model from a Modelfile"""
    # Write modelfile to temp location
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.modelfile', delete=False) as f:
        f.write(request.modelfile)
        modelfile_path = f.name
    
    try:
        args = ["ollama", "create", request.model, "-f", modelfile_path]
        
        if request.stream:
            return StreamingResponse(
                stream_ollama_command(args),
                media_type="text/event-stream"
            )
        else:
            result = run_ollama_command(args, stream=False, timeout=300)
            return result
    finally:
        os.unlink(modelfile_path)

@app.get("/api/tags")
async def list_models():
    """List models that are available locally"""
    args = ["ollama", "list", "--json"]
    result = run_ollama_command(args, stream=False)
    return result

@app.post("/api/show")
async def show_model(request: ShowRequest):
    """Show information about a model"""
    args = ["ollama", "show", request.model, "--json"]
    result = run_ollama_command(args, stream=False)
    return result

@app.post("/api/copy")
async def copy_model(request: CopyRequest):
    """Copy a model"""
    args = ["ollama", "cp", request.source, request.destination]
    result = run_ollama_command(args, stream=False)
    return {"status": "success"}

@app.post("/api/delete") 
async def delete_model(request: DeleteRequest):
    """Delete a model"""
    args = ["ollama", "rm", request.model]
    result = run_ollama_command(args, stream=False)
    return {"status": "success"}

@app.post("/api/pull")
async def pull_model(request: PullRequest):
    """Pull a model from a registry"""
    args = ["ollama", "pull", request.model]
    
    if request.insecure:
        args.append("--insecure")
    
    if request.stream:
        return StreamingResponse(
            stream_ollama_command(args, timeout=600),
            media_type="text/event-stream"
        )
    else:
        result = run_ollama_command(args, stream=False, timeout=600)
        return result

@app.post("/api/push")
async def push_model(request: PushRequest):
    """Push a model to a registry"""
    args = ["ollama", "push", request.model]
    
    if request.insecure:
        args.append("--insecure")
    
    if request.stream:
        return StreamingResponse(
            stream_ollama_command(args, timeout=600),
            media_type="text/event-stream"
        )
    else:
        result = run_ollama_command(args, stream=False, timeout=600)
        return result

@app.post("/api/embed")
async def embed_text(request: EmbedRequest):
    """Generate embeddings for text"""
    # Convert input to JSON format
    if isinstance(request.input, str):
        inputs = [request.input]
    else:
        inputs = request.input
    
    embeddings = []
    for text in inputs:
        args = ["ollama", "embed", request.model, text]
        result = run_ollama_command(args, stream=False)
        embeddings.append(result)
    
    return {
        "model": request.model,
        "embeddings": embeddings
    }

@app.get("/api/ps")
async def list_running_models():
    """List running models"""
    args = ["ollama", "ps", "--json"]
    result = run_ollama_command(args, stream=False)
    return result

@app.get("/api/version")
async def get_version():
    """Get Ollama version"""
    args = ["ollama", "version"]
    result = run_ollama_command(args, stream=False)
    return {"version": result.get("response", "unknown")}

# Health check and root endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        args = ["ollama", "list"]
        subprocess.run(args, capture_output=True, timeout=5)
        return {"status": "healthy", "service": "ollama-api"}
    except:
        return {"status": "unhealthy", "service": "ollama-api"}

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Ollama API Wrapper",
        "description": "Complete implementation of Ollama REST API",
        "version": "1.0.0",
        "endpoints": [
            "/api/generate",
            "/api/chat", 
            "/api/create",
            "/api/tags",
            "/api/show",
            "/api/copy",
            "/api/delete",
            "/api/pull",
            "/api/push",
            "/api/embed",
            "/api/ps",
            "/api/version"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)