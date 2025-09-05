#!/usr/bin/env python3
"""
Local RSB Numerology Chat using Ollama 3.2
No Modal token required - runs locally
"""

import subprocess
import json
import sys

NUMEROLOGY_SYSTEM_PROMPT = """You are a specialized numerology expert AI assistant named RSB. You ONLY respond to questions related to numerology, numerological calculations, life path numbers, destiny numbers, and other numerological concepts.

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

def setup_ollama():
    """Pull Llama 3.2 model if not already available"""
    print("Setting up Ollama with Llama 3.2...")
    try:
        result = subprocess.run(
            ["ollama", "pull", "llama3.2"],
            capture_output=True,
            text=True,
            timeout=300
        )
        if result.returncode == 0:
            print("✅ Llama 3.2 model ready")
            return True
        else:
            print(f"❌ Failed to pull model: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ Ollama not found. Install from https://ollama.com")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def chat_numerology(message: str):
    """Chat with numerology specialization using RSB model"""
    
    try:
        result = subprocess.run([
            "ollama", "run", "rsb", message
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            return {"response": result.stdout.strip(), "model": "rsb"}
        else:
            return {"error": f"Ollama error: {result.stderr}"}
    
    except subprocess.TimeoutExpired:
        return {"error": "Request timed out"}
    except Exception as e:
        return {"error": str(e)}

def main():
    print("🔮 RSB Numerology Assistant")
    print("=" * 30)
    
    if not setup_ollama():
        sys.exit(1)
    
    print("\nReady! Ask me anything about numerology (type 'quit' to exit)")
    print("-" * 50)
    
    while True:
        try:
            question = input("\n🔮 You: ").strip()
            if question.lower() in ['quit', 'exit', 'bye']:
                print("Goodbye! ✨")
                break
            
            if not question:
                continue
                
            print("🤖 RSB: Thinking...")
            result = chat_numerology(question)
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"🤖 RSB: {result['response']}")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! ✨")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()