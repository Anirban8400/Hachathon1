"""All settings in one place."""
import os

from dotenv import load_dotenv

load_dotenv()  # reads the API keys from the .env file

DOCUMENTS_FOLDER = "data_v2/raw"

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

# The reranker reads the question and a passage together, and sorts the passages again.
# On our dev questions, the best 15 passages contained every answer. 20 leaves some room.
RERANK_MODEL = "bge-reranker-v2-m3"  # runs at Pinecone, 500 free requests per month
CANDIDATES = 20  # passages that the reranker gets
TOP_K = 10       # the best ones, which the language model gets

# This model writes the answer. It is reached through Hugging Face.
# For another model, change these lines.
LLM_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1214:fireworks-ai"  # after ":" the company that runs it
LLM_URL = "https://router.huggingface.co/v1"
LLM_KEY = "HF_TOKEN"
LLM_EFFORT = "high"  # how long the model thinks before it answers

BATCH_SIZE = 16  # chunks per request; Pinecone accepts at most 2 MB at once


def get_key(name):
    """Return an API key, or explain what is missing."""
    key = os.getenv(name)
    if not key:
        raise RuntimeError(f"{name} is missing. Add it to the .env file in the project folder.")
    return key
