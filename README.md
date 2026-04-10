# Semantic P Program Generator

Maps every non-negative integer to a unique, syntactically valid `.p` program
whose computational complexity is polynomial in its input length `len(n)`.

## Example

Seed `8765701234` produces:

```
v0=n
v1=n
for(v2,5,8,3)
  for(v3,2,9,2)
    v2=v1+v1
  endfor
endfor
return v0
```

## How it works

The generator treats the seed as a pool of bits and consumes it at every
grammar decision point using a `choose(i, k)` function that returns
`(i % k, i // k)` -- one choice among `k` alternatives plus the remaining
seed.  This is the same principle as arithmetic coding: a single integer
encodes an entire sequence of mixed-radix choices.

When the seed reaches 0, `choose(0, k)` always selects alternative 0 (the
simplest option), which terminates the program gracefully.

### Grammar

```
program    := "v0=n" statement* "return v0"
statement  := assignment | for_loop
assignment := var "=" expr
expr       := atom | atom op atom
atom       := var_ref | n | 1 | 2 | 3 | 4 | 5
op         := "+" | "-"
for_loop   := "for(" new_var "," start "," end "," exponent ")" body "endfor"
start      := 1..5
end        := 1..10
exponent   := 1 | 2 | 3
```

### Decision points (seed consumed at each)

**Top-level loop** -- choose between emitting an assignment or a for-loop
(2-way).

**Inside a for-loop** -- first choose endfor vs. continue body (2-way), then
if continuing, choose assignment vs. nested for (2-way).  This encoding makes
empty loop bodies unambiguous and keeps the mapping injective.

**Assignment** -- consume seed for:
1. Target variable: pick an existing variable or create a new one.
2. Expression shape: single atom (0) or binary `atom op atom` (1).
3. Each atom: index into the pool of defined variables + `n` + constants 1..5.
4. Operator (if binary): `+` or `-`.

New variables are only added to scope *after* the RHS is built, so a variable
is never referenced before it has a value.

**For-loop header** -- consume seed for:
1. A fresh loop variable `vK` (auto-incremented).
2. Start bound (1..5), end bound (1..10), polynomial exponent (1..3).

The exponent caps the loop at `len(n)^exponent` iterations, and nesting depth
is finite per seed, so total work is always `O(len(n)^K)` for some fixed `K`.

### Properties

- **Seed 0** produces the minimal program `v0=n` / `return v0`.
- **Injective**: different seeds produce different programs (verified
  empirically for seeds 0..49999; follows from the mixed-radix decomposition
  being unique and the grammar being unambiguous).
- **Polynomial complexity**: every generated program runs in time polynomial
  in `len(n)`, bounded by the product of for-loop exponents.
- **Variables defined before use**: the atom pool only contains variables that
  have already been assigned or are loop variables of an enclosing for.

## Usage

```bash
# Print the program for a specific seed
python3 simple_number_to_string_generator.py 8765701234

# Print programs for seeds 0..20 plus a few large ones
python3 simple_number_to_string_generator.py --demo
```

Or import it:

```python
from simple_number_to_string_generator import program_from_seed

print(program_from_seed(42))
```
