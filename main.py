import os
import sys

# Cryptarithm: distinct letters -> distinct digits, leading letters nonzero.
# Column-wise DFS from the units column, propagating carry. First solution
# found is returned (tests are unique-solution).


def _solve_puzzle(add1, add2, result):
    addends = [add1, add2]
    words = addends + [result]
    leading = set()
    for w in words:
        if len(w) > 1:
            leading.add(w[0])
    max_len = max(len(w) for w in words)
    # Per column (0 = units): addend letters and result letter (or None).
    cols = []
    for col in range(max_len + 1):
        add_letters = []
        for w in addends:
            if col < len(w):
                add_letters.append(w[-1 - col])
        res_letter = result[-1 - col] if col < len(result) else None
        cols.append((add_letters, res_letter))
    assign = [-1] * 26  # letter index -> digit
    used = [False] * 10

    def dfs(col, carry):
        if col > max_len:
            return carry == 0
        add_letters, res_letter = cols[col]
        # Unknown addend letters only; the result digit is derived from
        # the column sum once the addends are known.
        add_unknowns = []
        multiplicity = {}
        for ch in add_letters:
            li = ord(ch) - 65
            multiplicity[li] = multiplicity.get(li, 0) + 1
            if assign[li] < 0 and li not in add_unknowns:
                add_unknowns.append(li)
        res_li = ord(res_letter) - 65 if res_letter is not None else -1

        def assign_addends(k, partial):
            if k == len(add_unknowns):
                s = partial + carry
                rd = s % 10
                carry_out = s // 10
                if res_li < 0:
                    return rd == 0 and dfs(col + 1, carry_out)
                if assign[res_li] >= 0:
                    return assign[res_li] == rd and dfs(col + 1, carry_out)
                if used[rd] or (rd == 0 and chr(res_li + 65) in leading):
                    return False
                used[rd] = True
                assign[res_li] = rd
                if dfs(col + 1, carry_out):
                    return True
                assign[res_li] = -1
                used[rd] = False
                return False
            li = add_unknowns[k]
            start = 1 if chr(li + 65) in leading else 0
            for dgt in range(start, 10):
                if not used[dgt]:
                    used[dgt] = True
                    assign[li] = dgt
                    if assign_addends(k + 1, partial + dgt * multiplicity[li]):
                        return True
                    assign[li] = -1
                    used[dgt] = False
            return False

        known_sum = sum(assign[ord(ch) - 65] for ch in add_letters
                        if assign[ord(ch) - 65] >= 0)
        return assign_addends(0, known_sum)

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
