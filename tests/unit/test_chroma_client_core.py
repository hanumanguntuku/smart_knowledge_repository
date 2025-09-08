"""
Unit tests for src/search/chroma_client.py core logic (mocked, no external dependencies)
"""
import unittest
from unittest.mock import patch, MagicMock


from src.search.chroma_client import ChromaDBClient

class TestChromaClientCore(unittest.TestCase):
    @patch("src.search.chroma_client.ChromaDBClient._get_client")
    def test_fallback_to_no_chromadb(self, mock_get_client):
        mock_get_client.return_value = None
        client = ChromaDBClient()
        self.assertIsNone(client._get_client())
        # Should not raise error on add
        try:
            client.add_document("test", "text", [0.0]*10, {"meta":1})
        except Exception as e:
            self.fail(f"add_document raised {e}")

    @patch("src.search.chroma_client.ChromaDBClient._get_client")
    def test_search_returns_empty_without_chromadb(self, mock_get_client):
        mock_get_client.return_value = None
        client = ChromaDBClient()
        results = client.search("test", [0.0]*10)
        self.assertEqual(results, [])

if __name__ == "__main__":
    unittest.main()
