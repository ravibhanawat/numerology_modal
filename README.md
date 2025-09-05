# Ollama API Wrapper

A complete FastAPI implementation of the Ollama REST API with all endpoints and features.

## Features

- **Complete API Coverage**: All Ollama API endpoints implemented
- **Streaming Support**: Real-time streaming for generate, chat, pull, and push operations
- **Model Management**: Create, copy, delete, pull, and push models
- **Chat Interface**: Full chat API with message history support
- **Embeddings**: Generate text embeddings
- **Health Monitoring**: Health checks and running model status
- **Async Support**: Built with FastAPI for high performance
- **Type Safety**: Full Pydantic models for request/response validation

## API Endpoints

### Text Generation
- `POST /api/generate` - Generate text completion
- `POST /api/chat` - Chat with model using messages

### Model Management
- `GET /api/tags` - List available models
- `POST /api/show` - Show model information
- `POST /api/create` - Create model from Modelfile
- `POST /api/copy` - Copy a model
- `POST /api/delete` - Delete a model
- `POST /api/pull` - Pull model from registry
- `POST /api/push` - Push model to registry

### Utilities
- `POST /api/embed` - Generate embeddings
- `GET /api/ps` - List running models
- `GET /api/version` - Get Ollama version
- `GET /health` - Health check
- `GET /` - API information

## Installation

### Local Installation

1. **Install Ollama**:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Pull a model** (optional):
   ```bash
   ollama pull llama3.2
   ```

4. **Start the API**:
   ```bash
   python ollama_api.py
   ```

The API will be available at `http://localhost:8000`

### Docker Installation

1. **Build the image**:
   ```bash
   docker build -t ollama-api .
   ```

2. **Run the container**:
   ```bash
   docker run -p 8000:8000 ollama-api
   ```

## Usage Examples

### Generate Text
```python
import requests

response = requests.post("http://localhost:8000/api/generate", json={
    "model": "llama3.2",
    "prompt": "What is artificial intelligence?",
    "stream": False
})

print(response.json()["response"])
```

### Chat Interface
```python
response = requests.post("http://localhost:8000/api/chat", json={
    "model": "llama3.2",
    "messages": [
        {"role": "user", "content": "Hello, how are you?"}
    ],
    "stream": False
})

print(response.json()["response"])
```

### List Models
```python
response = requests.get("http://localhost:8000/api/tags")
models = response.json()["models"]

for model in models:
    print(f"Model: {model['name']} - Size: {model['size']} bytes")
```

### Pull Model
```python
response = requests.post("http://localhost:8000/api/pull", json={
    "model": "llama3.2",
    "stream": False
})

print(response.json())
```

### Create Custom Model
```python
modelfile = """
FROM llama3.2
SYSTEM You are a helpful assistant specialized in Python programming.
"""

response = requests.post("http://localhost:8000/api/create", json={
    "model": "python-helper",
    "modelfile": modelfile,
    "stream": False
})

print(response.json())
```

### Generate Embeddings
```python
response = requests.post("http://localhost:8000/api/embed", json={
    "model": "llama3.2",
    "input": ["Hello world", "How are you?"]
})

embeddings = response.json()["embeddings"]
print(f"Generated {len(embeddings)} embeddings")
```

## Streaming Examples

### Streaming Generation
```python
import requests

response = requests.post("http://localhost:8000/api/generate", json={
    "model": "llama3.2",
    "prompt": "Tell me a story",
    "stream": True
}, stream=True)

for line in response.iter_lines():
    if line:
        print(line.decode())
```

### Streaming Chat
```python
response = requests.post("http://localhost:8000/api/chat", json={
    "model": "llama3.2", 
    "messages": [{"role": "user", "content": "Write a poem"}],
    "stream": True
}, stream=True)

for line in response.iter_lines():
    if line:
        print(line.decode())
```

## Testing

Run the test suite to verify all endpoints:

```bash
python test_ollama_api.py
```

This will test:
- Health checks
- Model listing and information
- Text generation
- Chat functionality
- Model management operations
- Version and status endpoints

## Configuration

### Environment Variables

- `OLLAMA_HOST` - Ollama server host (default: localhost)
- `OLLAMA_PORT` - Ollama server port (default: 11434)

### Request Options

All generation endpoints support these options:
- `temperature` - Controls randomness (0.0-1.0)
- `top_k` - Top-k sampling
- `top_p` - Top-p sampling
- `repeat_penalty` - Repetition penalty
- `seed` - Random seed for reproducible outputs

Example:
```python
response = requests.post("http://localhost:8000/api/generate", json={
    "model": "llama3.2",
    "prompt": "Write a creative story",
    "options": {
        "temperature": 0.8,
        "top_k": 40,
        "top_p": 0.9,
        "repeat_penalty": 1.1
    }
})
```

## API Documentation

Once the server is running, visit:
- `http://localhost:8000/docs` - Interactive Swagger UI
- `http://localhost:8000/redoc` - ReDoc documentation

## Error Handling

The API returns appropriate HTTP status codes:
- `200` - Success
- `400` - Bad Request (invalid parameters)
- `404` - Model not found
- `408` - Request timeout
- `500` - Internal server error

Error responses include detailed error messages:
```json
{
    "detail": "Model 'nonexistent-model' not found"
}
```

## Performance

- **Async**: Built on FastAPI for high concurrency
- **Streaming**: Efficient streaming for real-time responses
- **Connection Pooling**: Automatic connection management
- **Timeout Handling**: Configurable timeouts for long operations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
1. Check the documentation
2. Run the test suite
3. Check Ollama logs: `ollama logs`
4. Create an issue with detailed information