import random
import time

class SuccessFailureHandler:
    @staticmethod
    def should_ignore_asr(text):
        """Ignore noise or very short inputs."""
        return not text or len(text.strip()) < 3

    @staticmethod
    def get_fallback_phrase(error_type="general"):
        """Returns short, human fallbacks instead of technical errors."""
        fallbacks = {
            "timeout": ["One second.", "Let me check.", "Hang on."],
            "tts_error": ["Just a moment.", "Right..."],
            "general": ["Wait...", "Mm-hm, one sec."]
        }
        return random.choice(fallbacks.get(error_type, fallbacks["general"]))

    @staticmethod
    def log_telemetry(data, filepath="telemetry.csv"):
        """Simple local CSV logging."""
        import os
        import csv
        
        file_exists = os.path.isfile(filepath)
        keys = data.keys()
        
        with open(filepath, 'a', newline='') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys)
            if not file_exists:
                dict_writer.writeheader()
            dict_writer.writerow(data)
