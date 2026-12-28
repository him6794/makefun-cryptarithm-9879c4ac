import os
import sys

# Cryptarithm: distinct letters -> distinct digits, leading letters nonzero.
# Column-wise DFS from the units column, propagating carry. First solution
# found is returned (tests are unique-solution).


_DIGITS = {0: tuple(range(9, -1, -1)), 1: tuple(range(9, 0, -1))}
_HALF = tuple((t // 2 + 5, t // 2) if t % 2 == 0 else () for t in range(10))
def _solve_puzzle(add1, add2, result):
    addends = [add1, add2]
    words = addends + [result]
    is_leading = [False] * 26
    for w in words:
        if len(w) > 1:
            is_leading[ord(w[0]) - 65] = True
    max_len = max(len(w) for w in words)
    # Precompute per column (0 = units): distinct addend letters with
    # multiplicities, and the result letter index (-1 if none).
    cols = []
    for col in range(max_len + 1):
        mult = {}
        for w in addends:
            if col < len(w):
                li = ord(w[-1 - col]) - 65
                mult[li] = mult.get(li, 0) + 1
        res_li = ord(result[-1 - col]) - 65 if col < len(result) else -1
        cols.append((tuple(mult.items()), res_li))
    assign = [-1] * 26  # letter index -> digit
    used = [False] * 10

    def dfs(col, carry):
        if col > max_len:
            return carry == 0
        distinct, res_li = cols[col]
        # Unknown addend letters only (in first-seen order); known ones
        # contribute their value to the partial sum directly.
        unknowns = []
        partial = 0
        for li, cnt in distinct:
            if assign[li] >= 0:
                partial += assign[li] * cnt
            else:
                unknowns.append((li, cnt, 1 if is_leading[li] else 0))

        def assign_addends(k, partial, _nk=len(unknowns)):
            if k == _nk:
                s = partial + carry
                rd = s % 10
                carry_out = s // 10
                if res_li < 0:
                    return rd == 0 and dfs(col + 1, carry_out)
                if assign[res_li] >= 0:
                    return assign[res_li] == rd and dfs(col + 1, carry_out)
                if used[rd] or (rd == 0 and is_leading[res_li]):
                    return False
                used[rd] = True
                assign[res_li] = rd
                if dfs(col + 1, carry_out):
                    return True
                assign[res_li] = -1
                used[rd] = False
                return False
            li, cnt, start = unknowns[k]
            if k + 1 == _nk:
                # last unknown: inline the leaf, no extra call. If the
                # result digit is already known (or absent, or is this
                # letter itself with cnt 2), the digit is forced by a
                # mod-10 congruence (cnt is 1 or 2) - try only those.
                _pc = partial + carry
                if res_li < 0 or assign[res_li] >= 0 or (res_li == li and cnt == 2):
                    if res_li == li:
                        tgt = (-_pc) % 10
                        cands = (tgt,) if tgt >= start else ()
                    elif res_li < 0:
                        tgt = (-_pc) % 10
                        cands = (tgt,) if cnt == 1 and tgt >= start else \
                            tuple(d for d in _HALF[tgt]
                                  if d >= start) if cnt == 2 else ()
                    else:
                        tgt = (assign[res_li] - _pc) % 10
                        cands = (tgt,) if cnt == 1 and tgt >= start else \
                            tuple(d for d in _HALF[tgt]
                                  if d >= start) if cnt == 2 else ()
                    for dgt in cands:
                        if used[dgt]:
                            continue
                        used[dgt] = True
                        assign[li] = dgt
                        if dfs(col + 1, (_pc + dgt * cnt) // 10):
                            return True
                        assign[li] = -1
                        used[dgt] = False
                    return False
                for dgt in _DIGITS[start]:
                    if used[dgt]:
                        continue
                    used[dgt] = True
                    assign[li] = dgt
                    s = _pc + dgt * cnt
                    rd = s % 10
                    carry_out = s // 10
                    ok = False
                    if res_li < 0:
                        ok = rd == 0 and dfs(col + 1, carry_out)
                    elif assign[res_li] >= 0:
                        ok = assign[res_li] == rd and dfs(col + 1, carry_out)
                    elif not used[rd] and not (rd == 0 and is_leading[res_li]):
                        used[rd] = True
                        assign[res_li] = rd
                        ok = dfs(col + 1, carry_out)
                        if not ok:
                            assign[res_li] = -1
                            used[rd] = False
                    if ok:
                        return True
                    assign[li] = -1
                    used[dgt] = False
                return False
            for dgt in _DIGITS[start]:
                if not used[dgt]:
                    used[dgt] = True
                    assign[li] = dgt
                    if assign_addends(k + 1, partial + dgt * cnt):
                        return True
                    assign[li] = -1
                    used[dgt] = False
            return False

        if not unknowns:
            s = partial + carry
            rd = s % 10
            carry_out = s // 10
            if res_li < 0:
                return rd == 0 and dfs(col + 1, carry_out)
            if assign[res_li] >= 0:
                return assign[res_li] == rd and dfs(col + 1, carry_out)
            if used[rd] or (rd == 0 and is_leading[res_li]):
                return False
            used[rd] = True
            assign[res_li] = rd
            if dfs(col + 1, carry_out):
                return True
            assign[res_li] = -1
            used[rd] = False
            return False
        return assign_addends(0, partial)

    if not dfs(0, 0):
        return None
    return assign


def _render(word, assign):
    return "".join(str(assign[ord(ch) - 65]) for ch in word)


def _solve_bytes(data):
    lines = data.split(b"\n")
    while lines and lines[-1] == b"":
        lines.pop()
    answers = []
    i = 0
    n_lines = len(lines)
    while i < n_lines:
        try:
            t = int(lines[i])
        except ValueError:
            i += 1
            continue
        i += 1
        for _ in range(t):
            if i >= n_lines:
                break
            eq = lines[i].decode().strip()
            i += 1
            if " + " in eq and " = " in eq:
                lhs, rhs = eq.split(" = ", 1)
                parts = lhs.split(" + ")
                if len(parts) == 2 and len(rhs) >= 1:
                    sol = _solve_puzzle(parts[0], parts[1], rhs)
                    if sol is not None:
                        answers.append(
                            f"{_render(parts[0], sol)} + "
                            f"{_render(parts[1], sol)} = {_render(rhs, sol)}"
                        )
                        continue
            answers.append(eq)
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
        if names:
            for name in names:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    data = fh.read()
                answers = _solve_bytes(data)
                os.makedirs(out_dir, exist_ok=True)
                with open(os.path.join(out_dir, name[:-3] + ".out"),
                          "w", encoding="utf-8") as fh:
                    fh.write("\n".join(answers) + "\n")
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write("\n".join(_solve_bytes(data)) + "\n")


if __name__ == "__main__":
    main()
