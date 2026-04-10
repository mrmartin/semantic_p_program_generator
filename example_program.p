# Example .p program (syntax matches simple_number_to_string_generator.py output).
# First and last lines are fixed for every generated program.

# v0 receives the input n. This line is fixed.
v0=n

# Assignments: target = expr, where expr is atom or atom(+|-)atom.
# Atoms are variables (v0, v1, ...), the input n, or constants 1..5.
v1=v0-5

# for(loopVar, start, end, exponent)
# - start: integer bound (1..5)
# - end: integer bound (1..10)
# - exponent: loop runs at most len(n)^exponent times (1..3)
# Bodies are indented; loops close with endfor.
for(v2,1,10,2)
  v0=v0+v1+v2
endfor

# The value of v0 is returned (fixed closing line).
return v0
