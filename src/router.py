from FlagEmbedding import FlagModel
import numpy as np

class SemanticRouter:
    def __init__(self, model_name: str = 'BAAI/bge-m3'):
        print(f"Loading embedding model: {model_name}...")
        self.model = FlagModel(model_name, use_fp16=True)
        self.canonical_intents = {
            "Reset Password": "I need to reset my password. Can you help me change my password?",
            "Check Status": "What is the status of my order? Can you check the status?",
            "General Greeting": "Hello, how are you? Hi there."
        }
        self.intent_embeddings = {}
        self._encode_intents()
        print("Model loaded and intents encoded.")

    def _normalize(self, vector):
        """Normalize a vector to unit length."""
        norm = np.linalg.norm(vector)
        if norm == 0:
            return vector
        return vector / norm

    def _encode_intents(self):
        """Pre-encodes the canonical intents and normalizes them."""
        for intent, description in self.canonical_intents.items():
            # We encode the description/examples
            embedding = self.model.encode(description)
            self.intent_embeddings[intent] = self._normalize(embedding)

    def route(self, query: str, threshold: float = 0.85):
        """
        Routes the query to a specific intent if similarity > threshold.
        Returns the intent name if matched, else None.
        """
        query_embedding = self.model.encode(query)
        query_embedding = self._normalize(query_embedding)

        max_similarity = -1.0
        best_intent = None

        for intent, embedding in self.intent_embeddings.items():
            # Dot product of normalized vectors = Cosine Similarity
            similarity = query_embedding @ embedding.T
            # similarity is a numpy array or float, ensure we get a float
            if isinstance(similarity, np.ndarray):
                similarity = float(similarity)

            if similarity > max_similarity:
                max_similarity = similarity
                best_intent = intent

        print(f"Best intent: {best_intent} with similarity: {max_similarity:.4f}")

        if max_similarity > threshold:
            return best_intent
        return None
