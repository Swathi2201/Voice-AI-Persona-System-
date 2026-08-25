import asyncio
import numpy as np
import torch
import time
import hashlib
from .audio_engine import AudioEngine
from .asr_client import ASRClient
from .llm_client import LLMClient
from .tts_engine import TTSEngine
from .failures import SuccessFailureHandler

class Tester:
    def __init__(self, persona_config):
        self.config = persona_config
        self.audio_engine = AudioEngine()
        self.asr = ASRClient()
        self.llm = LLMClient()
        self.tts = TTSEngine()
        self.failures = SuccessFailureHandler()
        
        print("Preloading Silero VAD...")
        self.vad_model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                                              model='silero_vad',
                                              force_reload=False)
        (self.get_speech_timestamps, _, self.read_audio, _, _) = utils
        
        self.is_running = False
        self.is_speaking = False
        self.backchannel_cooldown = 0
        self.interrupt_flag = asyncio.Event()

    async def start(self):
        print(f"--- Full-Duplex Interaction: {self.config.name} ---")
        self.llm.get_full_response("hi", "short reply")
        
        self.is_running = True
        self.audio_engine.start_recording()
        
        audio_buffer = []
        
        while self.is_running:
            await asyncio.sleep(0.05)
            
            while not self.audio_engine.audio_queue.empty():
                chunk = self.audio_engine.audio_queue.get()
                audio_buffer.append(chunk)

            if not audio_buffer:
                continue

            current_audio = np.concatenate(audio_buffer, axis=0).flatten()
            audio_tensor = torch.from_numpy(current_audio)
            
            # Active VAD Check with configurable threshold
            # Using interruption_sensitivity (0.0 to 1.0) to modulate the threshold
            # Silero-vad threshold is typically 0.5. We use (1.0 - sensitivity)
            threshold = 1.0 - self.config.interruption_sensitivity
            speech_timestamps = self.get_speech_timestamps(
                audio_tensor, 
                self.vad_model, 
                sampling_rate=16000,
                threshold=threshold
            )

            # --- INTERRUPTION LOGIC ---
            if len(speech_timestamps) > 0:
                # User is speaking
                if self.is_speaking:
                    print("\n[Interruption Detected]")
                    self.tts.stop_speech(self.audio_engine)
                    self.interrupt_flag.set() # Signals LLM stream to stop
                    self.is_speaking = False
                
                # Backchannel logic
                duration = (speech_timestamps[-1]['end'] - speech_timestamps[0]['start']) / 16000
                if duration > 2.5 and (time.time() - self.backchannel_cooldown) > 10:
                    await self.tts.speak_async("mm-hm", self.audio_engine, speed=self.config.voice_speed)
                    self.backchannel_cooldown = time.time()

            # --- TURN DETECTION ---
            # If silence detected after speaking
            if self._is_silence(current_audio[int(-0.4*16000):]) and len(current_audio) > 8000:
                start_time = time.time()
                transcription = self.asr.transcribe(current_audio)
                
                if self.failures.should_ignore_asr(transcription):
                    audio_buffer = [] 
                    continue

                print(f"\nYou: {transcription}")
                audio_buffer = [] 
                
                # Process response in a way that allows interruption
                self.interrupt_flag.clear()
                await self._process_response(transcription)

    def _is_silence(self, audio, threshold=0.01):
        if len(audio) == 0: return True
        return np.max(np.abs(audio)) < threshold

    async def _process_response(self, text):
        self.is_speaking = True
        sentence_buffer = ""
        
        try:
            async for chunk in self.llm.stream_chat(text, self.config.system_prompt):
                if self.interrupt_flag.is_set():
                    print("... [AI response truncated]")
                    break
                
                sentence_buffer += chunk
                print(chunk, end="", flush=True)

                if any(p in chunk for p in ".?!") or len(sentence_buffer.split()) > 15:
                    # 8. CPU Guardrail: Max TTS length per turn
                    if len(full_response.split()) > 100: # safety cap
                        print("... [Response capped for performance]")
                        break
                        
                    await self.tts.speak_async(sentence_buffer, self.audio_engine, speed=self.config.voice_speed)
                    sentence_buffer = ""
                    await asyncio.sleep(0.1)

            if sentence_buffer and not self.interrupt_flag.is_set():
                await self.tts.speak_async(sentence_buffer, self.audio_engine, speed=self.config.voice_speed)
            
            print("\n")
        except Exception as e:
            fallback = self.failures.get_fallback_phrase()
            await self.tts.speak_async(fallback, self.audio_engine, speed=self.config.voice_speed)
        finally:
            self.is_speaking = False
