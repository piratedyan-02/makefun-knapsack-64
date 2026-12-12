[![make.fun](https://make.fun/badge/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5.svg)](https://make.fun/bounty/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5)
[![Rank](https://make.fun/badge/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5/piratedyan-02/makefun-knapsack-64/rank.svg)](https://make.fun/bounty/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5)
[![Reward](https://make.fun/badge/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5/piratedyan-02/makefun-knapsack-64/reward.svg)](https://make.fun/bounty/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5)

# Exact 0/1 Knapsack: Fast 64-Instance Solver

Entry for the make.fun bounty **"Exact 0/1 Knapsack: Fast 64-Instance Solver"** ($10, https://make.fun/bounty/u-bryanphan-exact-0-1-knapsack-fast-64-instance-solver-23ac13f5), by @piratedyan-02.

An exact 0/1 knapsack batch solver in standard-library-only Python for up to 64 instances of N<=36, W<=10^12. Small capacity/value shapes use DP; otherwise branch-and-bound over density-sorted items with a fractional-knapsack bound and greedy + 1-swap lower bound. Reads /input/<id>.in -> /output/<id>.out when present, else stdin -> stdout.

Verified: public sample prints 46 and 220; 100 random small cases match brute force on every path; 64 random N=36 instances solve in ~0.05s locally; deterministic.

## Run

```sh
python3 main.py < sample.txt
# 46
# 220
```
