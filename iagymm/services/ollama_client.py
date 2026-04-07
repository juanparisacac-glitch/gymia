import requests
import json

OLLAMA_URL = "http://localhost:11434/api/chat"

def ask_ollama(prompt, system="You are a helpful fitness assistant."):
    payload = {
        "model": "llama3.2:3b",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }

    response = requests.post(OLLAMA_URL, json=payload)
    data = response.json()

    return data["message"]["content"]
