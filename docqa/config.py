"""All settings of the search index in one place."""
import os

from dotenv import load_dotenv

load_dotenv()  # reads the API keys from the .env file

# Pinecone stores the chunks. A namespace is a separate part of the index:
# use another one for experiments, so they do not mix with the real data.
INDEX_NAME = "docqa"
NAMESPACE = "main"

# This model turns text into numbers that describe its meaning. It runs at
# Hugging Face, and the provider is the company that runs it for them.
# A model with another size also needs a new INDEX_NAME.
EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-8B"
EMBEDDING_PROVIDER = "deepinfra"
EMBEDDING_SIZE = 4096  # how many numbers the model returns per text

# Qwen wants an instruction in front of questions, but not in front of passages.
QUESTION_PREFIX = "Instruct: Given a question, retrieve documentation passages that answer it\nQuery:"

BATCH_SIZE = 16  # chunks per request; Pinecone accepts at most 2 MB at once


def get_key(name):
    """Return an API key, or explain what is missing."""
    key = os.getenv(name)
    if not key:
        raise RuntimeError(f"{name} is missing. Add it to the .env file in the project folder.")
    return key
