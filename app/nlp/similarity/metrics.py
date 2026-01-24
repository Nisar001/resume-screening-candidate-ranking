from typing import Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def cosine_pair(a, b) -> float:
    """Calculate cosine similarity between two vectors.
    
    Args:
        a: First vector (sparse or dense matrix)
        b: Second vector (sparse or dense matrix)
    
    Returns:
        Similarity score between 0.0 and 1.0
    """
    try:
        sim = cosine_similarity(a, b)
        if sim.size > 0:
            return float(sim[0][0])
        return 0.0
    except (ValueError, IndexError) as e:
        # Handle empty or malformed matrices
        return 0.0


def cosine_batch(matrix_a, matrix_b) -> Tuple[float, list]:
    """Calculate cosine similarity for batch of vectors.
    
    Args:
        matrix_a: First set of vectors
        matrix_b: Second set of vectors
    
    Returns:
        Tuple of (mean similarity, list of individual similarities)
    """
    try:
        sims = cosine_similarity(matrix_a, matrix_b)
        if sims.size == 0:
            return 0.0, []
        
        flattened = sims.diagonal() if sims.shape[0] == sims.shape[1] else sims.max(axis=1)
        if flattened.size > 0:
            return float(flattened.mean()), flattened.tolist()
        return 0.0, []
    except (ValueError, IndexError) as e:
        return 0.0, []
