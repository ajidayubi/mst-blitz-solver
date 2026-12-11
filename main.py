#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz: fastest exact solver.

Reads one undirected weighted graph and writes the total weight of its
minimum spanning tree, or -1 when the graph is not connected.

Input layout (per the bounty rules): the graph lives in /input/<id>.in,
the only file in /input; the answer goes to /output/<id>.out. The first
line holds n (vertices) and m (edges); each of the next m lines holds
u, v and w, an undirected edge between vertices u and v (0-based) of
weight w, 0 <= w < 2**62. n >= 1, m may be 0, loops and repeated edges
may occur. A one-vertex graph is connected and its answer is 0.

Method: Kruskal. Every non-loop edge is packed into a single integer
(w << 32) | (u << 16) | (v << 0) -- n is at most 50000, so 16 bits hold
a vertex -- and the packed edges are sorted with one C-level sort, so
the order is by weight first. A union-find with path halving and union
by size then takes the edges lightest first, skipping any edge whose
ends are already connected, and stops as soon as n - 1 edges are taken.
If fewer are taken the graph is disconnected and the answer is -1.
Weights are kept as exact Python integers throughout, so totals past
2**63 are exact.

For local testing only, two arguments name the input and output files
directly (python3 main.py in.txt out.txt); the grader runs it with no
arguments and the /input + /output layout above applies.
"""

import os
import sys


def solve_file(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1] if len(nums) > 1 else 0
    if n == 1:
        total = 0
    elif m < n - 1:
        # A tree on n vertices needs n - 1 edges; fewer edges cannot
        # connect the graph, whatever they are.
        total = -1
    else:
        # Pack edges: weight in the high bits, endpoints below it.
        # Skip loops (u == v): no spanning tree ever uses one.
        packed = []
        append = packed.append
        idx = 2
        end = 2 + 3 * m
        if end > len(nums):
            end = len(nums)
        while idx < end:
            u = nums[idx]
            v = nums[idx + 1]
            w = nums[idx + 2]
            idx += 3
            if u != v:
                append((w << 32) | (u << 16) | v)
        packed.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for key in packed:
            u = (key >> 16) & 0xFFFF
            v = key & 0xFFFF
            # Find with path halving, inlined for speed.
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                # Union by size.
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += key >> 32
                taken += 1
                if taken == need:
                    break
        if taken != need:
            total = -1
    with open(out_path, "w") as f:
        f.write(str(total))
        f.write("\n")


def main():
    if len(sys.argv) >= 3:
        solve_file(sys.argv[1], sys.argv[2])
        return
    in_dir = "/input"
    out_dir = "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        # No /input layout (local stdin/stdout use): read the graph
        # from stdin and print the answer.
        import tempfile

        data = sys.stdin.buffer.read()
        with tempfile.NamedTemporaryFile(
            "wb", suffix=".in", delete=False
        ) as tmp:
            tmp.write(data)
            tmp_path = tmp.name
        out_path = tmp_path + ".out"
        solve_file(tmp_path, out_path)
        with open(out_path) as f:
            sys.stdout.write(f.read())
        os.unlink(tmp_path)
        os.unlink(out_path)
        return
    in_names = [nm for nm in names if nm.endswith(".in")]
    in_name = in_names[0]
    case_id = in_name[:-3]
    solve_file(
        os.path.join(in_dir, in_name),
        os.path.join(out_dir, case_id + ".out"),
    )


if __name__ == "__main__":
    main()
