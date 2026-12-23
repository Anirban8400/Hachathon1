"""Turn text into vectors, so we can search by meaning.

"I can't get in" finds "Account lockout" although they share no words.
"""
from huggingface_hub import InferenceClient

from . import config


class Embedder:
    def __init__(self):
        self.client = InferenceClient(
            provider=config.EMBEDDING_PROVIDER, api_key=config.get_key("HF_TOKEN"), timeout=60)

    def embed_passages(self, texts):
        """Return one vector (a list of numbers) per text."""
        return self.client.feature_extraction(texts, model=config.EMBEDDING_MODEL).tolist()

    def embed_question(self, question):
        return self.embed_passages([config.QUESTION_PREFIX + question])[0]
