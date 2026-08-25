import ollama
import asyncio

class LLMClient:
    def __init__(self, model="llama3.2"):
        self.model = model

    async def stream_chat(self, prompt, system_prompt):
        """Streams responses from Ollama."""
        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': prompt},
        ]
        
        try:
            # Note: ollama-python async support varies by version.
            # Assuming latest or using run_in_executor for safety if needed.
            response = ollama.chat(model=self.model, messages=messages, stream=True)
            for chunk in response:
                content = chunk['message']['content']
                if content:
                    yield content
        except Exception as e:
            print(f"Error in LLM stream: {e}")
            yield "Sorry, I had a bit of a brain freeze."

    def get_full_response(self, prompt, system_prompt):
        """Synchronous full response for non-streaming parts."""
        response = ollama.chat(model=self.model, messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': prompt},
        ])
        return response['message']['content']
