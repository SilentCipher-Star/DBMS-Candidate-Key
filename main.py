# Assignment: Candidate Key Finder
# Method: Method 3 (Discard Step + Replacement via alpha = DA ∩ PA)
# Input: Reads from input.txt
# Output: Writes to output.txt


# Student ID: 230041160
# Task: Candidate Key Finder using Method 3
# This script reads Relation/FDs from input.txt and outputs CKs to output.txt


"""
Candidate Key Finder - Method 3 (per lecture slides)
=====================================================
Step 1 (Discard Step):
  - Start with a set of attributes
  - For each FD X->Y: if Y in set AND X in set AND Y not in X -> remove Y
  - Repeat until no changes -> Reduced Set (RS)
  - Check all proper subsets (PSS) of RS:
      If any PSS is a superkey -> that PSS becomes the new RS (recurse)
      If no PSS is a superkey -> RS is a Candidate Key

Step 2 (More CKs via Replacement):
  - DA = attributes on RHS of all FDs (fixed)
  - PA = all attributes across all CKs found (dynamic)
  - alpha = DA ∩ PA
  - If alpha = empty -> done
  - Else for each x in (RS ∩ alpha): replace x with LHS of its FD -> new set -> Step 1

Input:  input.txt
Output: output.txt
"""

from itertools import combinations
from collections import deque


def parse_input(filename):
    with open(filename, 'r') as f:
        lines = [l.strip() for l in f if l.strip()]
    rel = lines[0]
    attrs_str = rel[rel.index('(') + 1: rel.index(')')]
    attributes = [a.strip() for a in attrs_str.split(',')]
    fds = []
    if len(lines) > 1:
        for fd_str in lines[1].split(','):
            fd_str = fd_str.strip()
            lhs_raw, rhs_raw = fd_str.split('->')
            lhs = frozenset(a.strip() for a in lhs_raw.strip().split())
            rhs = frozenset(a.strip() for a in rhs_raw.strip().split())
            fds.append((lhs, rhs))
    return attributes, fds


def closure(attr_set, fds):
    cl = set(attr_set)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs <= cl and not rhs <= cl:
                cl |= rhs
                changed = True
    return frozenset(cl)


def is_superkey(attr_set, all_attrs, fds):
    return closure(attr_set, fds) == frozenset(all_attrs)


def discard_and_minimize(start_set, all_attrs, fds):
    """
    Step 1 fully: apply discard rules, then check proper subsets.
    Returns the minimal superkey (CK) reachable from start_set,
    or None if start_set is not a superkey at all.
    """
    # First verify start_set is a superkey (its closure covers all attrs)
    if not is_superkey(start_set, all_attrs, fds):
        return None

    # Apply discard: remove attrs whose LHS is still present
    cs = set(start_set)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            for attr in sorted(rhs):   # sorted for determinism
                if attr in cs and lhs <= cs and attr not in lhs:
                    cs.remove(attr)
                    changed = True
                    break
            if changed:
                break

    rs = frozenset(cs)

    # Now check all proper subsets of RS (smallest first)
    # If any PSS is a superkey, recurse with it (it can be reduced further)
    for size in range(1, len(rs)):
        for sub in combinations(sorted(rs), size):
            sub_set = frozenset(sub)
            if is_superkey(sub_set, all_attrs, fds):
                # A smaller superkey exists -> recurse
                return discard_and_minimize(sub_set, all_attrs, fds)

    # No PSS is a superkey -> RS itself is a CK
    return rs


def find_candidate_keys(all_attrs, fds):
    all_set = frozenset(all_attrs)
    candidate_keys = []
    tested = set()

    # DA: right-hand side attributes of all FDs (static)
    da = frozenset(a for _, rhs in fds for a in rhs)

    queue = deque([all_set])

    while queue:
        current = queue.popleft()

        if current in tested:
            continue
        tested.add(current)

        # Step 1: Discard + minimality check
        ck = discard_and_minimize(set(current), all_attrs, fds)

        if ck is None:
            continue

        # Record if genuinely new
        if not any(existing <= ck for existing in candidate_keys):
            candidate_keys = [c for c in candidate_keys if not ck < c]
            candidate_keys.append(ck)

        # Step 2: PA and alpha
        pa = frozenset(a for c in candidate_keys for a in c)
        alpha = da & pa

        if not alpha:
            continue  # No more CKs possible

        # Replacement Process
        for x in (ck & alpha):
            for lhs, rhs in fds:
                if x in rhs:
                    new_set = (ck - {x}) | lhs
                    if frozenset(new_set) not in tested:
                        queue.append(frozenset(new_set))

    return candidate_keys


def write_output(filename, candidate_keys):
    with open(filename, 'w') as f:
        f.write(f"There are a total of {len(candidate_keys)} possible CKs. They are given below:\n\n")
        for i, ck in enumerate(candidate_keys, 1):
            f.write(f"CK{i}:  {''.join(sorted(ck))}\n")


def main():
    all_attrs, fds = parse_input('input.txt')
    cks = find_candidate_keys(all_attrs, fds)
    cks_sorted = sorted(cks, key=lambda k: ''.join(sorted(k)))
    write_output('output.txt', cks_sorted)

    print(f"Relation : {all_attrs}")
    print("FDs:")
    for lhs, rhs in fds:
        print(f"  {''.join(sorted(lhs))} -> {''.join(sorted(rhs))}")
    print()
    with open('output.txt') as f:
        print(f.read())


if __name__ == '__main__':
    main()