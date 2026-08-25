from faster_whisper import WhisperModel
import os

class ASRClient:
    def __init__(self, model_size="tiny.en", device="cpu", compute_type="int8"):
        """
        model_size: tiny.en, base.en, small.en, etc.
        device: cpu or cuda
        """
        print(f"Loading ASR model {model_size}...")
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio_data):
        """
        audio_data: numpy array of floats (16kHz)
        """
        if len(audio_data) == 0:
            return ""

        segments, info = self.model.transcribe(audio_data, beam_size=5)
        text = " ".join([segment.text for segment in segments])
        return text.strip()
