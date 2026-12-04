"""Exact triangular-lattice templates for overlapping equal-circle motifs.

Coordinates are axial lattice coordinates (q, r) on basis vectors separated by
60 degrees.  With unit center spacing / unit circle radius, the exact squared
Euclidean distance between two centers is:

    dq^2 + dq*dr + dr^2

No historical or symbolic meaning is attached to these templates.
"""
from __future__ import annotations


def hex_cluster(radius: int) -> list[tuple[int, int]]:
    if radius < 0:
        raise ValueError("radius must be nonnegative")
    out = []
    for q in range(-radius, radius + 1):
        for r in range(-radius, radius + 1):
            s = -q - r
            if max(abs(q), abs(r), abs(s)) <= radius:
                out.append((q, r))
    return sorted(out)


def squared_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    dq = a[0] - b[0]
    dr = a[1] - b[1]
    return dq * dq + dq * dr + dr * dr


def neighbor_edges(points: list[tuple[int, int]]) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    edges = []
    for i, a in enumerate(points):
        for b in points[i + 1:]:
            if squared_distance(a, b) == 1:
                edges.append((a, b))
    return edges


def invariants(radius: int) -> dict:
    pts = hex_cluster(radius)
    edges = neighbor_edges(pts)
    return {
        "template_id": f"TRIANGULAR_CIRCLE_CLUSTER_HEXR{radius}",
        "circle_count": len(pts),
        "expected_circle_count": 1 + 3 * radius * (radius + 1),
        "axial_centers": pts,
        "neighbor_edge_count": len(edges),
        "unit_neighbor_squared_distance": 1,
        "claim_scope": "exact equal-circle center geometry only",
        "does_not_establish": [
            "historical transmission",
            "ancient use of the name Flower of Life",
            "shared religious meaning",
            "physical efficacy",
        ],
    }


if __name__ == "__main__":
    import json
    print(json.dumps({"r1": invariants(1), "r2": invariants(2)}, indent=2))
