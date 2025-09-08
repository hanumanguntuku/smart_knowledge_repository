"""
Unit tests for src/search/embedding_engine.py core logic (mocked, no external dependencies)
"""
import unittest
from unittest.mock import patch, MagicMock
import numpy as np

from src.search import embedding_engine
from src.core import config


class TestEmbeddingEngineCore(unittest.TestCase):
    def setUp(self):
        self.texts = ["hello world", "test embedding", "another sentence"]

    def test_local_embedding_shape(self):
        engine = embedding_engine.EmbeddingGenerator()
        emb = engine.get_embedding(self.texts[0])
        self.assertIsInstance(emb, np.ndarray)
        self.assertEqual(emb.shape[0], config.config.vector_dimension)

    def test_local_embedding_batch(self):
        engine = embedding_engine.EmbeddingGenerator()
        embs = engine.get_embeddings(self.texts)
        self.assertEqual(len(embs), len(self.texts))
        for emb in embs:
            self.assertIsInstance(emb, np.ndarray)
            self.assertEqual(emb.shape[0], config.config.vector_dimension)

    def test_local_embedding_similarity(self):
        engine = embedding_engine.EmbeddingGenerator()
        emb1 = engine.get_embedding(self.texts[0])
        emb2 = engine.get_embedding(self.texts[1])
        sim = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        self.assertTrue(-1 <= sim <= 1)

    def test_local_embedding_nan_guard(self):
        engine = embedding_engine.EmbeddingGenerator()
        emb = engine.get_embedding("")  # Empty string
        self.assertTrue(np.all(np.isfinite(emb)))

if __name__ == "__main__":
    unittest.main()
