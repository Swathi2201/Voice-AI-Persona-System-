import json
import os
from pydantic import BaseModel

class RuntimePersonaConfig(BaseModel):
    name: str
    system_prompt: str
    voice_speed: float = 1.0
    voice_pitch: float = 1.0
    energy: float = 1.0
    verbosity_limit: int = 50 # max words per turn
    interruption_sensitivity: float = 0.5 # 0 to 1
    persona_hash: str = "" # Integrity lock

class Adjuster:
    def __init__(self, profiles_dir="profiles", personas_dir="personas"):
        self.profiles_dir = profiles_dir
        self.personas_dir = personas_dir
        os.makedirs(self.personas_dir, exist_ok=True)

    def generate_config(self, profile_name="default", persona_name="professional"):
        profile_path = os.path.join(self.profiles_dir, f"{profile_name}.json")
        if not os.path.exists(profile_path):
            raise FileNotFoundError(f"Profile {profile_name} not found.")

        with open(profile_path, 'r') as f:
            profile = json.load(f)

        # 1. Clamping user-derived parameters
        def clamp(val, min_v, max_v):
            return max(min_v, min(val, max_v))

        speaking_rate = profile.get("speaking_rate_syllables_sec", 3.0)
        voice_speed = 1.0
        if speaking_rate > 4.5:
            voice_speed = 1.15
        elif speaking_rate < 2.5:
            voice_speed = 0.85
        
        voice_speed = clamp(voice_speed, 0.85, 1.15)

        # Persona-specific logic
        prompts = {
            "professional": (
                "You are a professional, calm, and concise AI assistant. "
                "Respond in 1-2 short sentences. Never use lists or markdown. "
                "Keep the tone grounded and helpful."
            ),
            "friendly": (
                "You are a friendly and energetic conversational partner. "
                "Use casual backchannels like 'mm-hm' or 'got it'. "
                "Keep responses warm but very brief."
            )
        }

        system_prompt = prompts.get(persona_name, prompts["professional"])

        # 2. Persona Integrity Lock
        import hashlib
        persona_hash = hashlib.md5(system_prompt.encode()).hexdigest()

        config = RuntimePersonaConfig(
            name=persona_name,
            system_prompt=system_prompt,
            voice_speed=voice_speed,
            voice_pitch=1.0, 
            energy=clamp(1.0, 0.6, 1.2),
            verbosity_limit=50,
            interruption_sensitivity=0.6,
            persona_hash=persona_hash
        )

        config_path = os.path.join(self.personas_dir, f"{persona_name}_config.json")
        with open(config_path, 'w') as f:
            f.write(config.model_dump_json(indent=4))

        print(f"Persona config generated: {config_path}")
        return config
