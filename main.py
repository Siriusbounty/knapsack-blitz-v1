#!/usr/bin/env python3
"""Exact 0/1 knapsack solver for the make.fun competition
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads a batch of knapsack instances and writes one line per case holding the
maximum achievable total value. Every answer is the EXACT optimum.

File I/O (per the competition rules, which override the brief's stdin/stdout):
the program reads the batch from /input/<id>.in -- the only file in /input --
and writes its answers to /output/<id>.out. For local runs the input and
output paths may be given as command-line arguments instead.

Method, chosen per case by estimated work (cheapest first):
  * drop items heavier than the capacity, and zero-value items (neither can
    ever raise the optimum);
  * if every usable item fits, the answer is their total value;
  * capacity DP when n * W is small;
  * value DP (dp[v] = minimum weight achieving value v) when
    n * total_value is small;
  * meet in the middle when n is at most 34;
  * a Pareto-frontier DP as an exact fallback.

Standard library only, no network, deterministic: the same input always
produces the same output bytes.

SPDX-License-Identifier: MIT
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Classic 0/1 DP over capacities. dp[c] = best value with weight <= c."""
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def dp_value(items, W, total_v):
    """DP over values. dp[x] = minimum weight achieving value x exactly."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        for x in range(total_v, v - 1, -1):
            nw = dp[x - v] + w
            if nw < dp[x]:
                dp[x] = nw
    for x in range(total_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _pareto(pairs):
    """Collapse (weight, value) pairs to the Pareto frontier: sorted by
    weight, strictly increasing value. A pair is dropped only when another
    pair has weight <= and value >= it, which for a frontier of achievable
    (weight, value) pairs is exact."""
    pairs.sort()
    fw = []
    fv = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            fw.append(w)
            fv.append(v)
    return fw, fv


def _subsets(part, W):
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def meet_in_middle(items, W):
    """Split in half, enumerate each half's subsets, keep each half's Pareto
    frontier, then combine with binary search."""
    half = len(items) // 2
    lw, lv = _pareto(_subsets(items[:half], W))
    rw, rv = _pareto(_subsets(items[half:], W))
    ans = 0
    for w, v in zip(lw, lv):
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def pareto_dp(items, W):
    """Exact fallback: keep the Pareto frontier of achievable (weight, value)
    pairs, extended item by item. Used only when no other method applies."""
    frontier = [(0, 0)]
    for w, v in items:
        merged = frontier + [(fw + w, fv + v)
                             for fw, fv in frontier if fw + w <= W]
        merged.sort()
        new = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                new.append((fw, fv))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_one(items, W, total_w, total_v):
    """Exact optimum for one case. items holds usable, positive-value
    (weight, value) pairs; total_w / total_v are their sums."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if total_w <= W:
        return total_v
    if n == 1:
        return items[0][1]
    work_cap = n * W
    work_val = n * total_v
    work_mitm = 1 << (n // 2 + 3)
    if work_cap <= 2000000 and work_cap <= work_val and work_cap <= work_mitm:
        return dp_capacity(items, W)
    if work_val <= 2000000 and work_val <= work_mitm:
        return dp_value(items, W, total_v)
    if n <= 34:
        return meet_in_middle(items, W)
    return pareto_dp(items, W)


def solve_batch(nums):
    """Parse the flat int list [T, N, W, w, v, ...] and solve every case."""
    if not nums:
        return []
    t = nums[0]
    idx = 1
    answers = []
    for _ in range(t):
        n_in = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n_in):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v:
                items.append((w, v))
                total_w += w
                total_v += v
        answers.append(solve_one(items, W, total_w, total_v))
    return answers


def find_paths(argv):
    """Return (input_path, output_path)."""
    if len(argv) >= 3:
        return argv[1], argv[2]
    if len(argv) == 2:
        in_path = argv[1]
        if in_path.endswith(".in"):
            return in_path, in_path[:-3] + ".out"
        return in_path, in_path + ".out"
    names = [f for f in os.listdir("/input") if f.endswith(".in")]
    if not names:
        raise FileNotFoundError("no .in file found in /input")
    in_path = os.path.join("/input", names[0])
    out_path = os.path.join("/output", names[0][:-3] + ".out")
    return in_path, out_path


def self_check(out_path, answers):
    """Re-read the written output and assert one integer line per case,
    equal to the computed answer. Guards against a truncated or garbled
    write before the program exits."""
    with open(out_path, "r") as f:
        lines = f.read().splitlines()
    assert len(lines) == len(answers), (
        "self-check: %d lines written, %d cases"
        % (len(lines), len(answers)))
    for line, ans in zip(lines, answers):
        assert int(line) == ans, (
            "self-check: output line %r != %d" % (line, ans))


def main(argv):
    in_path, out_path = find_paths(argv)
    with open(in_path, "rb") as f:
        data = f.read()
    answers = solve_batch(list(map(int, data.split())))
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    text = "\n".join(map(str, answers))
    if text:
        text += "\n"
    with open(out_path, "w") as f:
        f.write(text)
    self_check(out_path, answers)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
