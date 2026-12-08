# 0/1 Knapsack Blitz — Fastest Solver Wins

Entry for the make.fun bounty
[u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313):
a 0/1 knapsack solver in Python 3.13 (standard library only) that must pass
ALL hidden test cases, then win on lowest CPU time.

## How it works

`main.py` reads each case from `/input/<id>.in` and writes the optimal value
to `/output/<id>.out` (file I/O — stdin is closed, stdout is unread).
It picks the cheapest method per case:

- **all-fit** — every item fits: answer is the sum of values;
- **DP-capacity** — plain `list` DP with an inline descending loop when
  `n * W` is smallest;
- **DP-value** — `dp[v]` = minimum weight when total value is smallest;
- **MITM** — meet-in-the-middle with Pareto compression + `bisect_right`
  when `n <= 30`;
- **Pareto fallback** — otherwise.

Validated: 4/4 public examples byte-identical, 10/10 hand-made hidden
instances correct, 300-case fuzz vs brute force with 0 mismatches,
2 runs byte-identical (deterministic).
