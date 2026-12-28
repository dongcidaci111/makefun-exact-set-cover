# Exact Set Cover Benchmark (Python)

[![make.fun competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/dongcidaci111/makefun-exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/dongcidaci111/makefun-exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

An exact minimum set cover solver for the make.fun bounty
[Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918):
a batch of instances (universe up to 40 elements, up to 64 subsets
each) in, the fewest subsets covering each universe — or -1 when some
element is in no subset — out, one answer per line. It reads the
single file in the input directory (`MAKEFUN_INPUT_DIR`, default
`/input`) and writes the answers to the matching `.out` file in the
output directory (`MAKEFUN_OUTPUT_DIR`, default `/output`).

Subsets are int bitmasks. Dominated subsets are dropped first. A
greedy packing of elements no two of which share a subset gives a
lower bound; a greedy cover with redundant subsets removed, tightened
by a width-20 beam search, gives an upper bound. The exact optimum is
then proved by iterative-deepening depth-first search branching on
the uncovered element contained in the fewest subsets, pruned by the
packing bound and a memo of failed uncovered masks.

Run it:

```sh
python3 main.py
```
