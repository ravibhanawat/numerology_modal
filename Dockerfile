# Dockerfile for Ollama API
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl -fsSL https://ollama.com/install.sh | sh

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY ollama_api.py .
COPY test_ollama_api.py .

# Create ollama service user
RUN useradd -m -s /bin/bash ollama

# Start ollama service and run the API
EXPOSE 8000

# Create startup script
RUN echo '#!/bin/bash\n\
# Start Ollama service\n\
ollama serve &\n\
\n\
# Wait for Ollama to be ready\n\
sleep 5\n\
\n\
# Start the API\n\
python ollama_api.py\n\
' > /app/start.sh && chmod +x /app/start.sh

CMD ["/app/start.sh"]