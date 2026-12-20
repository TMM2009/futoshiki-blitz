import os


def solve(n, grid, edges):
    full = (1 << n) - 1
    domains = [full] * (n * n)
    for i, value in enumerate(grid):
        if value:
            domains[i] = 1 << (value - 1)
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]

    def propagate(values):
        while True:
            changed = False
            for unit in units:
                used = 0
                for cell in unit:
                    mask = values[cell]
                    if mask & (mask - 1) == 0:
                        if used & mask:
                            return False
                        used |= mask
                for cell in unit:
                    mask = values[cell]
                    if mask & (mask - 1):
                        reduced = mask & ~used
                        if not reduced:
                            return False
                        if reduced != mask:
                            values[cell] = reduced
                            changed = True
                # A value with one possible cell is forced there.
                for bit in (1 << k for k in range(n)):
                    place = -1
                    for cell in unit:
                        if values[cell] & bit:
                            if place >= 0:
                                place = -2
                                break
                            place = cell
                    if place == -1:
                        return False
                    if place >= 0 and values[place] != bit:
                        values[place] = bit
                        changed = True

                # Small Hall sets remove values that cannot fit elsewhere.
                open_cells = [cell for cell in unit if values[cell] & (values[cell] - 1)]
                for size in (2, 3):
                    if len(open_cells) < size:
                        continue
                    from itertools import combinations
                    for group in combinations(open_cells, size):
                        union = 0
                        for cell in group:
                            union |= values[cell]
                        if union.bit_count() < size:
                            return False
                        if union.bit_count() == size:
                            chosen = set(group)
                            for cell in open_cells:
                                if cell not in chosen:
                                    reduced = values[cell] & ~union
                                    if not reduced:
                                        return False
                                    if reduced != values[cell]:
                                        values[cell] = reduced
                                        changed = True

            for a, b in edges:
                da, db = values[a], values[b]
                max_b = db.bit_length() - 1
                min_a = (da & -da).bit_length() - 1
                reduced_a = da & ((1 << max_b) - 1)
                reduced_b = db & ~((1 << (min_a + 1)) - 1)
                if not reduced_a or not reduced_b:
                    return False
                if reduced_a != da:
                    values[a] = reduced_a
                    changed = True
                if reduced_b != db:
                    values[b] = reduced_b
                    changed = True
            if not changed:
                return True

    def search(values):
        if not propagate(values):
            return None
        best = -1
        width = n + 1
        for i, mask in enumerate(values):
            count = mask.bit_count()
            if 1 < count < width:
                best, width = i, count
                if count == 2:
                    break
        if best < 0:
            return values
        mask = values[best]
        while mask:
            bit = mask & -mask
            mask ^= bit
            child = values.copy()
            child[best] = bit
            result = search(child)
            if result is not None:
                return result
        return None

    result = search(domains)
    return [mask.bit_length() for mask in result] if result else None


def run(data):
    tokens = list(map(int, data.split()))
    if not tokens:
        return ''
    pos = 0
    total = tokens[pos]
    pos += 1
    answers = []
    for _ in range(total):
        n, k = tokens[pos], tokens[pos + 1]
        pos += 2
        grid = tokens[pos:pos + n * n]
        pos += n * n
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = tokens[pos:pos + 4]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        solved = solve(n, grid, edges)
        answers.extend(' '.join(map(str, solved[r * n:(r + 1) * n])) for r in range(n))
    return '\n'.join(answers) + ('\n' if answers else '')


input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
for name in os.listdir(input_dir):
    if name.endswith('.in'):
        with open(os.path.join(input_dir, name), 'rb') as source:
            result = run(source.read())
        with open(os.path.join(output_dir, name[:-3] + '.out'), 'w', encoding='utf-8') as target:
            target.write(result)
