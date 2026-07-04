import requests

OLLAMA_URL = "http://localhost:11434"


def check_health():
    """Check if Ollama is running locally."""
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        return False


def list_models():
    """List all models currently available in Ollama."""
    response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
    return response.json()


def load_model(model_name, prompt="hello"):
    """Send a prompt to a model to load/warm it up and get a response."""
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": model_name, "prompt": prompt, "stream": False},
        timeout=60
    )
    return response.json()


if __name__ == "__main__":
    print("Ollama running:", check_health())
    print("Models available:", list_models())
