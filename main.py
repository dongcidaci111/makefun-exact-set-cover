"""Minimum set cover, exact, for a batch of small instances.

Input batch: T instances; each has a universe of U <= 40 elements and
M <= 64 subsets of it. Output per instance: the smallest number of
subsets whose union is the whole universe, or -1 if some element
belongs to no subset at all. Least CPU time wins, so the solver is
built around cheap bitmask bounds:

* subsets become Python ints; duplicates, empty sets, and sets that
  another set contains are discarded before anything else;
* a packing bound: greedily collect elements pairwise sharing no
  subset -- each collected element forces a distinct subset in any
  cover, so the count is a lower bound (tried in a few orders);
* a greedy cover, pruned of redundant members and tightened by a
  width-20 beam search, gives the upper bound;
* optimality is proved by asking, for K = lower bound, lower+1, ...,
  whether K subsets can cover, via depth-first search that branches
  on the scarcest uncovered element (static order; re-picking the
  scarcest element at every node timed slower) and prunes with the
  packing bound, a size bound, and a memo of failed uncovered masks.

The grader hands over one input file in MAKEFUN_INPUT_DIR (default
/input); answers go one per line to the matching .out file in
MAKEFUN_OUTPUT_DIR (default /output).
"""

import os


def minimum_cover(universe_size, subset_masks):
    everything = (1 << universe_size) - 1
    reachable = 0
    for mask in subset_masks:
        reachable |= mask
    if reachable != everything:
        return -1

    # Largest first, so the dominance sweep only compares a set
    # against sets at least as big as it.
    candidates = sorted({m for m in subset_masks if m},
                        key=lambda m: -m.bit_count())
    subsets = []
    for mask in candidates:
        dominated = False
        for bigger in subsets:
            if mask | bigger == bigger:
                dominated = True
                break
        if not dominated:
            subsets.append(mask)
    widest = subsets[0].bit_count()

    # by_element[e]: subsets containing e, widest first.
    # together[e]: every element sharing some subset with e.
    by_element = [[] for _ in range(universe_size)]
    for mask in subsets:
        rest = mask
        while rest:
            low = rest & -rest
            by_element[low.bit_length() - 1].append(mask)
            rest ^= low
    together = []
    for e in range(universe_size):
        merged = 0
        for mask in by_element[e]:
            merged |= mask
        together.append(merged)
    scarcest_first = sorted(range(universe_size),
                            key=lambda e: len(by_element[e]))
    element_bit = [1 << e for e in range(universe_size)]

    def packing_count(uncovered):
        # Greedy maximal set of pairwise-incompatible elements.
        taken = 0
        pool = uncovered
        while pool:
            low = pool & -pool
            taken += 1
            pool &= ~together[low.bit_length() - 1]
        return taken

    lower = packing_count(everything)
    alternate_orders = (
        scarcest_first,
        sorted(range(universe_size), key=lambda e: together[e].bit_count()),
        list(range(universe_size - 1, -1, -1)),
    )
    for ordering in alternate_orders:
        pool = everything
        taken = 0
        for e in ordering:
            if pool & element_bit[e]:
                taken += 1
                pool &= ~together[e]
                if not pool:
                    break
        lower = max(lower, taken)
    lower = max(lower, -(-universe_size // widest))

    # Greedy cover: repeatedly take the subset covering the most
    # still-uncovered elements, then drop any member the rest cover.
    uncovered = everything
    picked = []
    while uncovered:
        choice = 0
        choice_gain = -1
        for mask in subsets:
            gain = (mask & uncovered).bit_count()
            if gain > choice_gain:
                choice_gain = gain
                choice = mask
        picked.append(choice)
        uncovered &= ~choice
    idx = 0
    while idx < len(picked):
        others = 0
        for j, mask in enumerate(picked):
            if j != idx:
                others |= mask
        if others == everything:
            picked.pop(idx)
        else:
            idx += 1
    upper = len(picked)
    if lower >= upper:
        return upper

    # Beam search: keep the 20 uncovered masks per depth whose
    # packing bound leaves the most room under the upper bound.
    if upper - lower >= 2:
        frontier = {everything}
        depth = 0
        while depth < upper - 1:
            successors = {}
            for state in frontier:
                for branch_element in scarcest_first:
                    if state & element_bit[branch_element]:
                        break
                for mask in by_element[branch_element]:
                    nxt = state & ~mask
                    if nxt not in successors:
                        successors[nxt] = packing_count(nxt) if nxt else 0
            depth += 1
            if 0 in successors:
                upper = depth
                break
            promising = [(s, v) for s, v in successors.items()
                         if depth + v < upper]
            if not promising:
                break
            promising.sort(key=lambda sv: (sv[1], sv[0].bit_count()))
            frontier = {s for s, _ in promising[:20]}
        if lower >= upper:
            return upper

    branch_sets = [tuple(lst) for lst in by_element]
    order_tuple = tuple(scarcest_first)
    bit_tuple = tuple(element_bit)
    together_tuple = tuple(together)

    for budget in range(lower, upper):
        failed_at = {}

        def can_cover(uncovered, left,
                      branch_sets=branch_sets, order=order_tuple,
                      bits=bit_tuple, together=together_tuple,
                      failed_at=failed_at, widest=widest):
            if not uncovered:
                return True
            if left == 0 or uncovered.bit_count() > left * widest:
                return False
            # Packing bound, with early exit once it exceeds budget.
            taken = 0
            pool = uncovered
            while pool:
                low = pool & -pool
                taken += 1
                if taken > left:
                    return False
                pool &= ~together[low.bit_length() - 1]
            if failed_at.get(uncovered, -1) >= left:
                return False
            for branch_element in order:
                if uncovered & bits[branch_element]:
                    break
            for mask in branch_sets[branch_element]:
                if can_cover(uncovered & ~mask, left - 1):
                    return True
            if failed_at.get(uncovered, -1) < left:
                failed_at[uncovered] = left
            return False

        if can_cover(everything, budget):
            return budget
    return upper


def run():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    filename = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, filename), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    answers = []
    cursor = 1
    for _ in range(numbers[0]):
        universe_size, subset_total = numbers[cursor], numbers[cursor + 1]
        cursor += 2
        masks = []
        for _ in range(subset_total):
            size = numbers[cursor]
            cursor += 1
            mask = 0
            for element in numbers[cursor:cursor + size]:
                mask |= 1 << element
            cursor += size
            masks.append(mask)
        answers.append(str(minimum_cover(universe_size, masks)))
    os.makedirs(output_dir, exist_ok=True)
    output_name = filename.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(output_dir, output_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


run()
