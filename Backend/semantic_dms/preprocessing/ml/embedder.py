from sentence_transformers import SentenceTransformer

# Loaded once per process
model = SentenceTransformer("all-MiniLM-L6-v2")


def get_embedding(text: str):
    """
    Returns a 384-dim semantic embedding
    """
    return model.encode(text)
