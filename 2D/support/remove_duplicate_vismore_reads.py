"""Deduplication helper recovered from the supplied 2D signal-extraction script.

Source: the original supplied 2D signal-extraction script; see the release source manifest for the historical filename and hash.
The originally imported remove_duplicate_vismore_reads.py was not found, so equivalence
to that missing module is unverified. The KD-tree radius is 2 in the supplied
coordinate units; no anisotropic voxel scaling is performed. Review before applying
to 3D coordinates. The retained algorithm chooses a greedy independent subset.
"""
import numpy as np
from scipy.spatial import KDTree

def remove_duplicates(coordinates):
    tree = KDTree(coordinates)
    pairs = tree.query_pairs(2)
    # print(f'{len(pairs)} duplicates pairs')
    neighbors = {}  # dictionary of neighbors
    for i, j in pairs:  # iterate over all pairs
        if i not in neighbors: neighbors[i] = set([j])
        else: neighbors[i].add(j)
        if j not in neighbors: neighbors[j] = set([i])
        else: neighbors[j].add(i)

    # print(f'{len(neighbors)} neighbor entries')
    keep = []
    discard = set()  # a list would work, but I use a set for fast member testing with `in`
    nodes = set([s[0] for s in pairs]+[s[1] for s in pairs])
    for node in nodes:
        if node not in discard:  # if node already in discard set: skip
            keep.append(node)  # add node to keep list
            # add node's neighbors to discard set
            discard.update(neighbors.get(node, set()))
    # print(f'{len(discard)} nodes discarded, {len(keep)} nodes kept')
    centroids_simplified = np.delete(coordinates, list(discard), axis=0)
    # print(f'{centroids_simplified.shape[0]} centroids after simplification')
    return centroids_simplified
