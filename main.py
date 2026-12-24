"""Exact minimum set cover, least CPU.

Subsets are <=40-bit integer masks. Duplicates and dominated subsets
(a subset of another subset) are dropped, then elements are renumbered
by ascending degree so the lowest set bit of the uncovered mask is a
minimum-degree branch element and a greedy packing bound is a short
lowest-bit loop. The upper bound is one greedy cover; the lower bound
is the larger of the largest-subsets size bound and a packing bound
(elements pairwise sharing no subset each need their own subset).
Between the bounds, iterative-deepening DFS proves each smaller cover
size impossible or finds it, pruning at every node with the packing
bound, a gain filter (a branch subset must cover enough new elements
that the remaining subsets could still finish), and a memo of failed
uncovered masks. A two-subset remainder is settled directly by
intersecting the subset-index bitmasks of its elements.
Standard library only, no network, deterministic.
"""
import os
import sys

sys.setrecursionlimit(10000)


def solve(u, masks_in):
    full = (1 << u) - 1
    union = 0
    for m in masks_in:
        union |= m
    if union != full:
        return -1
    masks = list({m for m in masks_in if m})
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = kept
    deg = [0] * u
    for m in masks:
        x = m
        while x:
            b = x & -x
            deg[b.bit_length() - 1] += 1
            x ^= b
    order = sorted(range(u), key=deg.__getitem__)
    pos = [0] * u
    for i, e in enumerate(order):
        pos[e] = i
    renumbered = []
    for m in masks:
        x = m
        y = 0
        while x:
            b = x & -x
            y |= 1 << pos[b.bit_length() - 1]
            x ^= b
        renumbered.append(y)
    masks = renumbered
    by = [[] for _ in range(u)]
    conflict = [0] * u
    containing = [0] * u
    for i, m in enumerate(masks):
        x = m
        while x:
            b = x & -x
            e = b.bit_length() - 1
            by[e].append(m)
            conflict[e] |= m
            containing[e] |= 1 << i
            x ^= b
    pref = [0]
    for s in sorted((m.bit_count() for m in masks), reverse=True):
        pref.append(pref[-1] + s)

    def packing(unc):
        c = 0
        while unc:
            b = unc & -unc
            c += 1
            unc &= ~conflict[b.bit_length() - 1]
        return c

    unc = full
    ub = 0
    while unc:
        best = 0
        bg = -1
        for m in masks:
            g = (m & unc).bit_count()
            if g > bg:
                bg = g
                best = m
        unc &= ~best
        ub += 1
    lb = 0
    while pref[lb] < u:
        lb += 1
    p = packing(full)
    if p > lb:
        lb = p
    if lb >= ub:
        return ub
    failed = {}
    fget = failed.get

    def dfs(unc, k, uc):
        if unc == 0:
            return True
        if k == 0 or pref[k] < uc:
            return False
        p = 0
        x = unc
        while x:
            b = x & -x
            p += 1
            if p > k:
                break
            x &= ~conflict[b.bit_length() - 1]
        if p > k:
            return False
        if fget(unc, -1) >= k:
            return False
        need = uc - pref[k - 1]
        e = (unc & -unc).bit_length() - 1
        scored = [(-g, m) for m in by[e] if (g := (m & unc).bit_count()) >= need]
        if not scored:
            failed[unc] = k
            return False
        scored.sort()
        if k == 2:
            for ng, m in scored:
                rem = unc & ~m
                if rem == 0:
                    return True
                inter = -1
                x = rem
                while x:
                    b = x & -x
                    inter &= containing[b.bit_length() - 1]
                    x ^= b
                    if not inter:
                        break
                if inter:
                    return True
            failed[unc] = k
            return False
        if k == 1:
            for ng, m in scored:
                if unc & ~m == 0:
                    return True
            failed[unc] = k
            return False
        for ng, m in scored:
            if dfs(unc & ~m, k - 1, uc + ng):
                return True
        if fget(unc, -1) < k:
            failed[unc] = k
        return False

    for k in range(lb, ub):
        if dfs(full, k, u):
            return k
    return ub


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        u = nums[i]
        mcount = nums[i + 1]
        i += 2
        masks = []
        for _ in range(mcount):
            k = nums[i]
            i += 1
            m = 0
            for _ in range(k):
                m |= 1 << nums[i]
                i += 1
            masks.append(m)
        out.append(str(solve(u, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    # Graders mount one /input/<id>.in and read /output/<id>.out;
    # fall back to stdin/stdout when no input file is mounted.
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
