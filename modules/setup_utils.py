import os
import urllib.request
import subprocess
import ollama

def setup_resources():
    print("--- Initializing Local Resources ---")
    
    # 1. Models Directory
    os.makedirs("models", exist_ok=True)
    
    # 2. Piper Check
    # In a real production script, we'd download the binary for the specific OS.
    # For this prototype, we'll check if it exists in the root.
    if not os.path.exists("piper.exe") and not os.path.exists("/usr/bin/piper"):
        print("Note: 'piper' binary not found in root. Please ensure it is installed.")
    
    # 3. Piper Model Download (Static URL for demo)
    model_path = "models/en_US-lessac-medium.onnx"
    if not os.path.exists(model_path):
        print(f"Downloading Piper model to {model_path}...")
        url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
        try:
            urllib.request.urlretrieve(url, model_path)
            urllib.request.urlretrieve(url + ".json", model_path + ".json")
            print("Download successful.")
        except Exception as e:
            print(f"Failed to download model: {e}")

    # 4. Whisper Preload Check
    print("Pre-fetching Faster-Whisper models...")
    from faster_whisper import WhisperModel
    try:
        WhisperModel("tiny.en", device="cpu", compute_type="int8")
        print("Whisper ready.")
    except Exception as e:
        print(f"Whisper setup failed: {e}")

    # 5. Ollama Model Pull
    print("Pulling Ollama model (llama3.2)...")
    try:
        ollama.pull("llama3.2")
        print("Ollama model ready.")
    except Exception as e:
        print(f"Ollama pull failed: {e}. Please ensure Ollama is running.")

    # 6. VAD Preload Check
    print("Pre-fetching Silero VAD...")
    import torch
    try:
        torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
        print("VAD ready.")
    except Exception as e:
        print(f"VAD setup failed: {e}")

    print("\n--- Setup Complete ---")
