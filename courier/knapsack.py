"""Phase 2b - 0/1 Knapsack by Dynamic Programming (box filling)."""
from itertools import combinations


def knapsack_dp(weights, values, capacity):
    """Classic bottom-up 0/1 knapsack.

    dp[i][w] = best total value using the first i parcels with capacity w.
        dp[i][w] = dp[i-1][w]                                   (skip parcel i)
        dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt] + val)         (if wt <= w)
    Time O(n*W), space O(n*W) (table kept so we can backtrack the chosen set).

    Returns (best_value, chosen_indices, dp_table).
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val
    # backtrack to find which parcels were taken
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_value_only(weights, values, capacity):
    """Same answer in O(W) space (no backtracking). Used in the benchmark."""
    dp = [0] * (capacity + 1)
    for wt, val in zip(weights, values):
        for w in range(capacity, wt - 1, -1):
            dp[w] = max(dp[w], dp[w - wt] + val)
    return dp[capacity]


def knapsack_greedy(weights, values, capacity):
    """Greedy by value/weight ratio - fast but NOT always optimal (comparison)."""
    order = sorted(range(len(weights)), key=lambda i: values[i] / weights[i], reverse=True)
    total, used, chosen = 0, 0, []
    for i in order:
        if used + weights[i] <= capacity:
            used += weights[i]; total += values[i]; chosen.append(i)
    return total, sorted(chosen)


def knapsack_brute_force(weights, values, capacity):
    """Exhaustive check, O(2^n). Only for validating the DP on tiny inputs."""
    best = 0
    n = len(weights)
    for r in range(n + 1):
        for combo in combinations(range(n), r):
            if sum(weights[i] for i in combo) <= capacity:
                best = max(best, sum(values[i] for i in combo))
    return best
