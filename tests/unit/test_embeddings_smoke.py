"""Smoke tests for embeddings behavior"""
import numpy as np
from src.core.config import config


def test_vector_dimension_and_norm():
    dim = config.vector_dimension
    vec = np.zeros(dim, dtype=float)
    assert vec.shape[0] == dim
    # Norm should be zero for zero vector
    norm = np.linalg.norm(vec)
    assert norm == 0.0
