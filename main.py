#!/usr/bin/env python3
"""Minimum spanning tree total weight -- Kruskal on packed-int edges.

Reads the graph from /input/<id>.in (the only file in /input) and writes
the MST total weight, or -1 when the graph is disconnected, to
/output/<id>.out.  Standard input is not used.  Local fallback for
testing: python3 main.py <in> <out>.

Method, from the brief:
  * Kruskal: sort all edges by weight once, then take an edge exactly
    when its endpoints sit in different components.
  * Each edge is packed into a single int, weight in the high bits and
    the two endpoints below it, so one built-in (C) sort orders the
    edges by weight.
  * Union-find with path halving and union by size; stop as soon as
    n-1 edges have been taken.
  * Weights are exact Python ints (totals may pass 2**63).
  * Shortcuts: a single vertex answers 0; fewer than n-1 edges can
    never connect n vertices, so the answer is -1.
"""

import os
import sys


def solve_from_bytes(data):
    nums = list(map(int, data.split()))
    if len(nums) < 2:
        return -1
    n = nums[0]
    m = nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    # Pack each edge into one int: (w << 32) | (u << 16) | v.
    # Vertices fit in 16 bits (n <= 50000); the weight rides above them,
    # so sorting the packed ints sorts by weight first.  The triples are
    # built with C-level strided slices + zip, not a Python index loop.
    packed = [(w << 32) | (u << 16) | v
              for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])]
    packed.sort()

    parent = list(range(n))
    size = [1] * n

    total = 0
    taken = 0
    need = n - 1
    for p in packed:
        w = p >> 32
        u = (p >> 16) & 0xFFFF
        v = p & 0xFFFF
        # Inline find with path halving (no call overhead per edge).
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            # Union by size: attach the smaller tree under the larger.
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main(argv):
    if len(argv) >= 3:
        in_path = argv[1]
        out_path = argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = os.listdir(in_dir)
        name = names[0]
        in_path = os.path.join(in_dir, name)
        stem = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join(out_dir, stem + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    answer = solve_from_bytes(data)
    with open(out_path, "w") as f:
        f.write(str(answer) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
