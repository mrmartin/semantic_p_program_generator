"""
Generate a unique syntactically valid .p program from a non-negative integer seed.

Uses arithmetic-coding-style consumption: at each grammar decision, i -> (i % k, i // k).
When i is 0, choose(0, k) -> (0, 0) (first alternative). Inside a for-loop, the first choice is
always "endfor vs body" so an empty body is uniquely encoded and seeds stay injective.
"""

from __future__ import annotations


def choose(i: int, k: int) -> tuple[int, int]:
    """Pick one of k options (0 .. k-1); return (choice, new_i). Requires k >= 2."""
    if k < 2:
        raise ValueError("choose requires k >= 2")
    return i % k, i // k


def _atom_str(defined_vars: list[str], choice: int) -> str:
    nv = len(defined_vars)
    if choice < nv:
        return defined_vars[choice]
    if choice == nv:
        return "n"
    return str(choice - nv)


def _atom_pool_size(defined_vars: list[str]) -> int:
    return len(defined_vars) + 6  # vars + n + constants 1..5


def program_from_seed(seed: int) -> str:
    """
    Build program:
      program    := "v0=n" NL statement* NL "return v0"
      statement  := assignment | for_loop
      assignment := var "=" expr
      expr       := atom | atom op atom
      atom       := var_ref | "n" | 1..5
      for_loop   := "for(" new_var "," start "," end "," exponent ")" NL body "endfor"
    """
    if seed < 0:
        raise ValueError("seed must be non-negative")

    i = seed
    lines: list[str] = ["v0=n"]
    defined_vars: list[str] = ["v0"]
    next_v = 1
    for_depth = 0
    indent = 0

    def alloc_var() -> str:
        nonlocal next_v
        name = f"v{next_v}"
        next_v += 1
        return name

    def emit(line: str) -> None:
        lines.append("  " * indent + line)

    def emit_assignment() -> None:
        nonlocal i
        nv = len(defined_vars)
        c, i = choose(i, nv + 1)
        if c < nv:
            target = defined_vars[c]
            kind, i = choose(i, 2)
            if kind == 0:
                ac, i = choose(i, _atom_pool_size(defined_vars))
                expr = _atom_str(defined_vars, ac)
            else:
                left, i = choose(i, _atom_pool_size(defined_vars))
                op_bit, i = choose(i, 2)
                right, i = choose(i, _atom_pool_size(defined_vars))
                op = "+" if op_bit == 0 else "-"
                expr = f"{_atom_str(defined_vars, left)}{op}{_atom_str(defined_vars, right)}"
            emit(f"{target}={expr}")
        else:
            # New variable: RHS may only use names already defined before this line.
            target = alloc_var()
            vars_for_expr = defined_vars
            kind, i = choose(i, 2)
            if kind == 0:
                ac, i = choose(i, _atom_pool_size(vars_for_expr))
                expr = _atom_str(vars_for_expr, ac)
            else:
                left, i = choose(i, _atom_pool_size(vars_for_expr))
                op_bit, i = choose(i, 2)
                right, i = choose(i, _atom_pool_size(vars_for_expr))
                op = "+" if op_bit == 0 else "-"
                expr = f"{_atom_str(vars_for_expr, left)}{op}{_atom_str(vars_for_expr, right)}"
            defined_vars.append(target)
            emit(f"{target}={expr}")

    def emit_for_loop() -> None:
        nonlocal i, for_depth, indent
        name = alloc_var()
        defined_vars.append(name)

        sc, i = choose(i, 5)
        start = sc + 1
        ec, i = choose(i, 10)
        end = ec + 1
        xc, i = choose(i, 3)
        exponent = xc + 1

        emit(f"for({name},{start},{end},{exponent})")
        indent += 1
        for_depth += 1

    # Main parse loop: inside a for, first decide endfor vs body (2-way). This makes an
    # empty body uniquely encoded as "endfor" via choose(0,2)->(0,0), avoiding collisions
    # between "i exhausted after for header" and "explicit endfor with leftover seed".
    while True:
        if i == 0 and for_depth == 0:
            break
        if for_depth > 0:
            close, i = choose(i, 2)
            if close == 0:
                indent -= 1
                emit("endfor")
                for_depth -= 1
                continue
            stmt_kind, i = choose(i, 2)
            if stmt_kind == 0:
                emit_assignment()
            else:
                emit_for_loop()
        else:
            if i == 0:
                break
            stmt_kind, i = choose(i, 2)
            if stmt_kind == 0:
                emit_assignment()
            else:
                emit_for_loop()

    lines.append("return v0")
    return "\n".join(lines) + "\n"


def _demo_seeds() -> None:
    samples = list(range(21)) + [42, 100, 999, 8765730879]
    seen: set[str] = set()
    for s in samples:
        p = program_from_seed(s)
        assert p not in seen, f"duplicate program for seed {s}"
        seen.add(p)
        print(f"=== seed={s} ===")
        print(p, end="")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        _demo_seeds()
    else:
        default = 8765701234
        s = int(sys.argv[1]) if len(sys.argv) > 1 else default
        print(program_from_seed(s), end="")
