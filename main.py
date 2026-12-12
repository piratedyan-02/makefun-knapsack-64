#!/usr/bin/env python3
"""Exact 0/1 knapsack batch solver.

Entry for the make.fun bounty "Exact 0/1 Knapsack: Fast 64-Instance
Solver" (https://make.fun/bounty/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5),
by @piratedyan-02. Standard library only, no network.

Input: line 1 is T (1..64); each instance is "N W" (N<=36, W<=10^12)
followed by N lines "w v". Output: one exact maximum total value per
instance. Reads /input/<id>.in and writes /output/<id>.out when that
mount is present (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR honored);
otherwise stdin -> stdout, matching the public sample.

Method, exact on every path: drop items heavier than W; if everything
fits, take all; small capacity or small total value uses DP with a
list-comprehension inner loop; otherwise branch-and-bound over items
sorted by value density, with a fractional-knapsack upper bound and a
greedy lower bound to start. Least CPU wins, so the common paths avoid
per-item Python loops where a comprehension will do.
"""

import os
import sys
sys.setrecursionlimit(10000)


def solve_dp_weight(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def solve_dp_value(items, W, total_v):
    INF = W + 1
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:total_v + 1 - v])]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def solve_bnb(items, W):
    # Sort by density descending (cross-multiplication via float key is
    # exact enough for ordering; the bound stays a valid upper bound
    # only if the order is truly by density, so sort with fractions
    # through a key of v/w as float and then verify adjacent order,
    # falling back to exact comparison sort if any inversion is found).
    items = sorted(items, key=lambda x: x[1] / x[0], reverse=True)
    for i in range(len(items) - 1):
        w1, v1 = items[i]
        w2, v2 = items[i + 1]
        if v1 * w2 < v2 * w1:  # float ordering inverted a close pair
            from functools import cmp_to_key
            items.sort(key=cmp_to_key(
                lambda a, b: (b[1] * a[0]) - (a[1] * b[0])))
            break
    n = len(items)
    ws = [w for w, v in items]
    vs = [v for w, v in items]
    # Lower bound: best of several greedy fills (density order, each
    # optionally forced to start from one item), then 1-swap local
    # improvement. A tight lower bound prunes most of the tree.
    best = 0
    best_set = None
    for forced in range(-1, n):
        cap = W
        val = 0
        chosen = [False] * n
        order = ([forced] if forced >= 0 else []) + list(range(n))
        for i in order:
            if not chosen[i] and ws[i] <= cap:
                chosen[i] = True
                cap -= ws[i]
                val += vs[i]
        if val > best:
            best = val
            best_set = chosen
    improved = True
    while improved:
        improved = False
        used_w = sum(ws[i] for i in range(n) if best_set[i])
        for i in range(n):
            if best_set[i]:
                continue
            if used_w + ws[i] <= W:
                best_set[i] = True
                best += vs[i]
                used_w += ws[i]
                improved = True
                continue
            for j in range(n):
                if (best_set[j] and vs[i] > vs[j]
                        and used_w - ws[j] + ws[i] <= W):
                    best_set[j] = False
                    best_set[i] = True
                    best += vs[i] - vs[j]
                    used_w += ws[i] - ws[j]
                    improved = True
                    break
    # Suffix value sums for a cheap bound check before the fractional one.
    suffix_v = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_v[i] = suffix_v[i + 1] + vs[i]

    def dfs(i, cap, val):
        nonlocal best
        if val > best:
            best = val
        if i == n or val + suffix_v[i] <= best:
            return
        # Fractional-knapsack upper bound from item i.
        bound = val
        c = cap
        j = i
        while j < n:
            if ws[j] <= c:
                c -= ws[j]
                bound += vs[j]
                j += 1
            else:
                # Floor of the fractional fill: still a valid upper
                # bound for the integer optimum, with no float error.
                bound += vs[j] * c // ws[j]
                break
        if bound <= best:
            return
        if ws[i] <= cap:
            dfs(i + 1, cap - ws[i], val + vs[i])
        dfs(i + 1, cap, val)

    dfs(0, W, 0)
    return best


def solve_case(items, W):
    base = 0
    kept = []
    for w, v in items:
        if w <= 0:
            if v > 0:
                base += v
        elif w <= W and v > 0:
            kept.append((w, v))
    if not kept:
        return base
    if sum(w for w, v in kept) <= W:
        return base + sum(v for w, v in kept)
    n = len(kept)
    total_v = sum(v for w, v in kept)
    if W <= 300000 and n * W <= 3000000:
        return base + solve_dp_weight(kept, W)
    if total_v <= 300000 and n * total_v <= 3000000:
        return base + solve_dp_value(kept, W, total_v)
    return base + solve_bnb(kept, W)


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n, W = nums[idx], nums[idx + 1]
        idx += 2
        items = [(nums[idx + 2 * i], nums[idx + 2 * i + 1])
                 for i in range(n)]
        idx += 2 * n
        out.append(str(solve_case(items, W)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = run(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
