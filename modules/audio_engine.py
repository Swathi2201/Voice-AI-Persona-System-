import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import threading
import queue

class AudioEngine:
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = False
        self.stream = None
        self.audio_queue = queue.Queue()

    def start_recording(self):
        self.recording = True
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=self._audio_callback
        )
        self.stream.start()

    def stop_recording(self):
        self.recording = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
        
        frames = []
        while not self.audio_queue.empty():
            frames.append(self.audio_queue.get())
        
        if not frames:
            return np.array([], dtype=np.float32)
        
        return np.concatenate(frames, axis=0)

    def _audio_callback(self, indata, frames, time, status):
        if status:
            print(status)
        if self.recording:
            self.audio_queue.put(indata.copy())

    def save_wav(self, filename, data):
        wav.write(filename, self.sample_rate, data)

    def play_audio(self, data):
        sd.play(data, 22050) # Assuming Piper's 22050Hz for playback
        # sd.wait() # We don't want to wait in a non-blocking system

    def stop_playback(self):
        """Stops any currently playing audio immediately."""
        sd.stop()
