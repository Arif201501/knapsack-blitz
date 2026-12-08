"""Exact 0/1 knapsack solver — 0/1 Knapsack Blitz (make.fun).

Reads one batch from /input/<id>.in (the only file in /input) and writes
one optimum per case to /output/<id>.out. Standard input is closed and
standard output is not read by the grader, so this program never prints
answers; it writes the output file. For local testing, when /input does
not exist it falls back to reading stdin and writing stdout.

Per case it picks the cheapest exact method from the four bounds the
competition guarantees:
  * every usable item fits  -> sum of values (O(n))
  * n * W small             -> DP over capacity
  * n * sum(value) small    -> DP over value (dp[v] = min weight)
  * n <= 30                 -> meet-in-the-middle (Pareto + bisect)
Anything else falls back to an exact Pareto-frontier DP.
Only the Python standard library is used.
"""

import os
from bisect import bisect_right


def _solve_cap(items, W, sum_v):
    """DP over capacity. items: list of (weight, value), all usable, v > 0.

    Only capacities up to the total weight seen so far are reachable, so
    the scan is truncated to lim = min(W, sum_w so far). The truncation
    must not leave dp[c] stale for c above the previous lim: any subset
    of the items seen so far weighs at most the old lim, so before each
    item's scan the newly reachable slice is backfilled with dp[old_lim]
    (the best value so far) in one C-speed slice assignment. Each index
    is backfilled once, so the fill costs O(W) in total.
    """
    dp = [0] * (W + 1)
    sw = 0
    lim = 0
    for w, v in items:
        sw += w
        new_lim = W if sw > W else sw
        if new_lim > lim:
            dp[lim + 1:new_lim + 1] = [dp[lim]] * (new_lim - lim)
            lim = new_lim
        # Descending scan so each item is used at most once.
        for c in range(lim, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
        if dp[lim] == sum_v:
            break
    return dp[lim]


def _solve_val(items, W, sum_v):
    """DP over value. dp[v] = minimum weight achieving exactly value v.

    Items are processed in ascending-value order: the inner scan length
    is the running value sum, so small values first minimises total work.
    """
    items = sorted(items, key=lambda t: t[1])
    INF = 1 << 62
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    s = 0
    for w, v in items:
        s += v
        for cur in range(s, v - 1, -1):
            nw = dp[cur - v] + w
            if nw < dp[cur]:
                dp[cur] = nw
    for ans in range(sum_v, -1, -1):
        if dp[ans] <= W:
            return ans
    return 0


def _solve_mitm(items, W):
    """Meet-in-the-middle for n <= 30. Right half Pareto-compressed."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(a + w, b + v) for a, b in left if a + w <= W]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(a + w, b + v) for a, b in right if a + w <= W]
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for a, b in left:
        i = bisect_right(rw, W - a) - 1
        if i >= 0:
            tot = b + rv[i]
            if tot > ans:
                ans = tot
    return ans


def _solve_pareto(items, W):
    """Exact fallback: frontier of (weight, value) pairs none dominates."""
    front = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in front if a + w <= W]
        merged = sorted(front + cand)
        new = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                new.append((a, b))
        front = new
    return front[-1][1] if front else 0


def solve_case(items, W, sum_v, sum_w):
    """items: usable (weight <= W), value > 0. Returns the optimum."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if sum_w <= W:
        return sum_v
    # Safe same-weight pruning: a feasible set holds at most floor(W/w)
    # items of weight w, so keeping only the floor(W/w) most valuable of
    # each weight can never hurt the optimum (exchange argument, per
    # weight group independently). This collapses dense cases such as
    # N=20000, W=60 (20000 items -> ~280 kept). Sorting by (weight, -value)
    # also leaves the survivors in ascending-weight order, which minimises
    # the DP-over-capacity scan lengths (small weights first).
    items.sort(key=lambda t: (t[0], -t[1]))
    kept = []
    i = 0
    total = len(items)
    while i < total:
        w = items[i][0]
        m = W // w
        j = i
        while j < total and items[j][0] == w and j - i < m:
            kept.append(items[j])
            j += 1
        while j < total and items[j][0] == w:
            j += 1
        i = j
    items = kept
    n = len(items)
    sum_v = 0
    for _, v in items:
        sum_v += v
    cap_work = n * W
    val_work = n * sum_v
    if n <= 30:
        mitm_work = (1 << (n // 2)) + (1 << (n - n // 2))
    else:
        mitm_work = 1 << 62
    # Cheapest method wins; tie-break: value-DP over capacity-DP over MITM.
    if val_work <= cap_work and val_work <= mitm_work:
        return _solve_val(items, W, sum_v)
    if cap_work <= mitm_work:
        return _solve_cap(items, W, sum_v)
    if n <= 30:
        return _solve_mitm(items, W)
    return _solve_pareto(items, W)


def main():
    in_path = None
    out_path = None
    use_files = False
    try:
        names = sorted(os.listdir("/input"))
    except OSError:
        names = []
    if names:
        base = names[0]
        in_path = os.path.join("/input", base)
        out_name = base[:-3] + ".out" if base.endswith(".in") else base + ".out"
        out_path = os.path.join("/output", out_name)
        use_files = True
    if use_files:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        import sys
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        if use_files:
            os.makedirs("/output", exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(b"")
        return
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        sum_v = 0
        sum_w = 0
        for _ in range(n):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
                sum_v += v
                sum_w += w
        out.append(str(solve_case(items, W, sum_v, sum_w)))
    blob = ("\n".join(out) + "\n").encode()
    if use_files:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(blob)
    else:
        import sys
        sys.stdout.buffer.write(blob)


if __name__ == "__main__":
    main()
