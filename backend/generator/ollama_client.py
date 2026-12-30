import ollama

from backend.config import OLLAMA_HOST, OLLAMA_MODEL


class OllamaGenerator:
    def __init__(self):
        self.client = ollama.Client(host=OLLAMA_HOST, timeout=120)
        self.model = OLLAMA_MODEL

    def check_connection(self):
        try:
            response = self.client.list()
            models = getattr(response, "models", response)
            available = [
                getattr(model, "model", getattr(model, "name", ""))
                for model in models
                if getattr(model, "model", getattr(model, "name", ""))
            ]
            return True, available
        except Exception as error:
            return False, str(error)

    def generate(self, prompt):
        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a MongoDB query generation assistant. "
                        "Return only valid JSON."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            format="json",
            keep_alive="30m",
            options={
                "temperature": 0,
                "num_predict": 512,
                "num_ctx": 4096,
            },
        )
        return response.message.content


llm = OllamaGenerator()
