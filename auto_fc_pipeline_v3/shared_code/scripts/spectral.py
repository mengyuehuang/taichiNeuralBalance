"""Recursive leading-eigenvector partition for an undirected binary graph."""
import networkx as nx
import numpy as np


def spectral_partition(graph):
    """Split only when the split increases Newman modularity on the full graph."""
    nodes = list(graph)
    adjacency = nx.to_numpy_array(graph, nodelist=nodes, weight=None)
    degree = adjacency.sum(axis=1)
    twice_m = degree.sum()
    if not twice_m:
        raise ValueError("Newman Q is undefined for an edgeless graph")
    B = adjacency - np.outer(degree, degree) / twice_m
    # Isolates contribute exactly zero to Q and remain singleton communities.
    parts = [{nodes[i]} for i in np.flatnonzero(degree == 0)]
    pending = [np.flatnonzero(degree > 0)]
    tol = 1e-10
    accumulated = 0.0
    while pending:
        idx = pending.pop()
        block = B[np.ix_(idx, idx)]
        # Use the full-graph null model even when dividing a subgroup.
        block -= np.diag(block.sum(axis=1))
        values, vectors = np.linalg.eigh(block)
        if values[-1] > tol:
            # Resolve repeated leading eigenvalues without random starts.
            basis = vectors[:, values >= values[-1] - tol]
            pivot = np.flatnonzero(np.linalg.norm(basis, axis=1) > tol)[0]
            direction = basis @ basis[pivot]
            signs = np.where(direction < -tol, -1, 1)
            gain = float(signs @ block @ signs) / (2 * twice_m)
            if gain > tol:
                pending.extend([idx[signs > 0], idx[signs < 0]])
                accumulated += gain
                continue
        parts.append({nodes[i] for i in idx})
    score = nx.community.modularity(graph, parts, weight=None)
    if abs(score - accumulated) > tol:
        raise ArithmeticError("Spectral split gains disagree with full-graph Q")
    return parts
