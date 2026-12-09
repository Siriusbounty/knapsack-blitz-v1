[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Siriusbounty/knapsack-blitz-v1/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Siriusbounty/knapsack-blitz-v1/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# Knapsack Blitz Exact Solver

An exact 0/1 knapsack solver for the [make.fun competition "0/1 Knapsack
Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
One Python 3.13 program, standard library only, no network. It reads a batch
of knapsack instances and writes one line per case holding the maximum
achievable total value — always the exact optimum, never a heuristic answer.

## Design

Per case, unusable items (heavier than the capacity) and zero-value items are
dropped — neither can ever raise the optimum — and if every usable item fits,
the answer is their total value. Otherwise the solver dispatches by estimated
work, cheapest first:

- **Capacity DP** when `n * W` is small: classic 0/1 DP over capacities with
  tight reversed loops.
- **Value DP** when `n * total_value` is small: `dp[v]` is the minimum weight
  achieving value `v`; the answer is the largest `v` with `dp[v] <= W`.
- **Meet in the middle** when `n <= 34`: each half's subsets are collapsed to
  a Pareto frontier, then combined with binary search.
- **Pareto-frontier DP** as an exact fallback.

Every case of the competition meets at least one of the four bounds in the
rules, so the dispatched method is always fast: the largest DP tests hold
about 1.2 million cells each.

The program reads the batch from `/input/<id>.in` (the only file in `/input`)
and writes its answers to `/output/<id>.out`, as the rules require; standard
input is closed and standard output is not read. After writing, it re-reads
its own output file and asserts one integer line per case.

## Run it

```sh
python3 main.py <input-file> <output-file>
```

With no arguments it reads `/input/<id>.in` and writes `/output/<id>.out`.

Input format: first line `T`, then per case a line with `N` and `W`, then `N`
lines of `weight value`. Output: one line per case, the exact maximum total
value.

## License

MIT — see [LICENSE](LICENSE).
