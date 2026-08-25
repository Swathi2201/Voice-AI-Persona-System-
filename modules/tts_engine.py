import subprocess
import os
import io
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav

class TTSEngine:
    def __init__(self, piper_path="piper", model_path="models/en_US-lessac-medium.onnx"):
        self.piper_path = piper_path
        self.model_path = model_path
        
        if not os.path.exists(model_path):
            print(f"Warning: Piper model not found at {model_path}. TTS will fail.")

    def speak(self, text, speed=1.0):
        """Generates and plays speech using Piper."""
        if not text.strip():
            return

        try:
            # Piper command: echo "text" | piper --model model.onnx --output_raw
            # We use --output_raw to capture the PCM data directly
            command = [
                self.piper_path,
                "--model", self.model_path,
                "--output_raw",
                "--length_scale", str(1.0 / speed) # Piper uses length_scale (lower is faster)
            ]
            
            process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            stdout, stderr = process.communicate(input=text.encode('utf-8'))
            
            if process.returncode != 0:
                print(f"Piper error: {stderr.decode()}")
                return

            # Piper raw output is 22050Hz 16-bit mono by default
            audio_data = np.frombuffer(stdout, dtype=np.int16)
            
            # Simple latency trick: Play immediately
            sd.play(audio_data, 22050)
            sd.wait()
            
        except Exception as e:
            print(f"TTS Synthesis error: {e}")

    async def speak_async(self, text, audio_engine, speed=1.0):
        """Asynchronous version using the shared audio engine."""
        if not text.strip():
            return

        def run_tts():
            try:
                command = [
                    self.piper_path,
                    "--model", self.model_path,
                    "--output_raw",
                    "--length_scale", str(1.0 / speed)
                ]
                process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                stdout, stderr = process.communicate(input=text.encode('utf-8'))
                if process.returncode == 0:
                    audio_data = np.frombuffer(stdout, dtype=np.int16)
                    audio_engine.play_audio(audio_data)
            except Exception as e:
                print(f"TTS error: {e}")

        import threading
        thread = threading.Thread(target=run_tts)
        thread.start()

    def stop_speech(self, audio_engine):
        audio_engine.stop_playback()
