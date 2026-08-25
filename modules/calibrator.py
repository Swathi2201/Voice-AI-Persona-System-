import numpy as np
import json
import os
import librosa
from .audio_engine import AudioEngine

class Calibrator:
    def __init__(self, profile_dir="profiles"):
        self.profile_dir = profile_dir
        self.audio_engine = AudioEngine()
        os.makedirs(self.profile_dir, exist_ok=True)

    def calibrate(self, profile_name="default"):
        print("Starting calibration...")
        print("Please speak naturally for 5 seconds after the prompt.")
        input("Press Enter to start recording...")
        
        self.audio_engine.start_recording()
        import time
        time.sleep(5)
        audio_data = self.audio_engine.stop_recording()
        
        print("Processing voice profile...")
        profile = self._extract_features(audio_data)
        
        profile_path = os.path.join(self.profile_dir, f"{profile_name}.json")
        with open(profile_path, 'w') as f:
            json.dump(profile, f, indent=4)
        
        print(f"Calibration complete. Profile saved to {profile_path}")
        return profile

    def _extract_features(self, audio_data):
        # Flatten if needed
        audio_data = audio_data.flatten()
        
        # 1. Background Noise (RMS of quiet parts - approximation here)
        rms = np.sqrt(np.mean(audio_data**2))
        
        # 2. Pitch (Fundamental Frequency)
        # Using librosa for simple pitch tracking
        pitches, magnitudes = librosa.piptrack(y=audio_data, sr=self.audio_engine.sample_rate)
        # Select the pitch with highest magnitude
        avg_pitch = np.mean(pitches[pitches > 0]) if np.any(pitches > 0) else 0
        
        # 4. Silence Ratio
        # Simple thresholding to find silent frames
        frame_length = 2048
        hop_length = 512
        rms_frames = librosa.feature.rms(y=audio_data, frame_length=frame_length, hop_length=hop_length)[0]
        # Assume silence if RMS is below a noise floor or 10% of max
        silence_threshold = max(np.mean(rms_frames) * 0.5, 0.005)
        silent_frames = np.sum(rms_frames < silence_threshold)
        silence_ratio = silent_frames / len(rms_frames) if len(rms_frames) > 0 else 0
        
        # 3. Speaking Rate (Rough estimate)
        onsets = librosa.onset.onset_detect(y=audio_data, sr=self.audio_engine.sample_rate)
        speaking_rate = len(onsets) / 5.0 # per second
        
        return {
            "average_pitch_hz": float(avg_pitch),
            "speaking_rate_syllables_sec": float(speaking_rate),
            "rms_energy": float(rms),
            "noise_floor": float(np.min(np.abs(audio_data))),
            "silence_ratio": float(silence_ratio)
        }
