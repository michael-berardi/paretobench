# Tilt

Tilt is a small scripting language. `python3 tilt.py FILE` runs a UTF-8 program. Standard library only.

## Values
`nil`, `true`, `false`, integers of any size, strings, lists, functions. Lists are shared by reference.
`nil`, `false`, `0`, `""` and `[]` count as false; everything else counts as true.

## Lexical rules
`#` starts a comment until the end of the line. Statements end with `;`, except blocks, `if`, `while`, `for`, `fn NAME`, `defer` and `try`, which end with their `}`.
Names: a letter or `_`, then letters, digits, `_`. Integers: digits, with optional single `_` between digits.
Reserved: `let fn if else while for in break continue return defer try catch and or not nil true false`.
Strings: `"..."` on one or more lines. Escapes `\n \t \" \\ \{`; any other escape is a syntax error.
`{expr}` inside a string is replaced by the text of its value. The expression may itself contain strings, with braces in them.

## Statements
- `let NAME = expr;` declares in the current block. Declaring a name twice in one block is allowed and makes a new variable:
  functions made before keep the old one. The expression is evaluated before the name exists.
- `NAME = expr;` and `expr[expr] = expr;` assign. Order: the list, the index, then the value.
- `NAME += expr;` (also `-= *= /= %=`) for names only: the same as `NAME = NAME + expr;`.
- `if expr { } else if expr { } else { }`, `while expr { }`.
- `for NAME in expr { }` walks a list or the characters of a string. Each round has a new variable. The list is read live: items
  added during the loop are visited.
- `break;`, `continue;`, `return;`, `return expr;`. `return` outside a function ends the program, with success.
- `fn NAME(params) { }` declares a function, visible in its own body.
- A name is known from its declaration on. A function does not see names that its block declares after it, not even when it is called later.
- `defer { }` runs its block when the function ends (at top level: when the program ends), whether by return or by error.
  The last one registered runs first. The block sees the variables of the place where it was written, at the time it runs.
  `return` inside a defer block ends that block only and changes nothing else. An error in a defer block replaces the error on its
  way, or the return value; the remaining defer blocks still run.
- `try { } catch NAME { }` gives NAME the error text without the `line N: ` in front. Errors made with `fail(v)` have the text of v.
- `{ }` alone is a block. Every block has its own scope. An expression followed by `;` is a statement.

## Expressions, loosest first
1. `a |> f(x)` calls `f(a, x)`; `a |> f` calls `f(a)`. Left to right. The right side is a call or any other expression of level 2. `a` is evaluated first.
2. `or`, 3. `and`: give one of the operands, and evaluate the right one only when needed.
4. `not` 5. `== != < <= > >=`: only one per level, `a < b < c` is a syntax error.
6. `+ -` 7. `* / %` 8. unary `-` 9. call `f(x)`, index `a[i]`, slice `a[i:j]` (both ends optional).
- `fn(params) { }` and `fn(params) => expr` are expressions. The `=>` body is an expression of level 1.
- A parameter may have a default, `fn f(a, b = a + 1)`. Defaults are evaluated at each call, left to right, and see the parameters before them.
  A parameter without a default after one with a default is a syntax error.
- A trailing comma is allowed in lists, calls and parameters.

## Operators
- `+`: two integers, two strings, or two lists (a new list). `*`: two integers, or a string or list times an integer in either order;
  a negative count is the same as 0. `-`: integers.
- `/` rounds towards zero. `%` has the sign of the left operand: `-7 / 2` is `-3` and `-7 % 2` is `-1`.
- `== !=` compare values of any type; different types are never equal (`1 == true` is false). Lists compare item by item, functions by identity.
- `< <= > >=` compare two integers or two strings (by code point).
- Index: a negative index counts from the end. Slices never fail: ends beyond the list are moved to its end; negative ends count from the end. An end that is left out is not the same as `nil`, which is an error (below).
  Strings are indexed by character. Characters of a string cannot be assigned.

## Text of a value
Integers in decimal, `nil`, `true`, `false`, functions `<fn NAME>` (or `<fn>` without a name), strings as they are.
Lists `[1, "a", nil]`: strings inside a list are written with quotes and with `\n \t \" \\ \{` escaped. A list inside itself is `[...]`.

## Built-in functions
`print(...)` texts separated by one space, then a newline. `len(x)` string or list. `str(x)`. `push(list, x)` adds and returns the list.
`pop(list)` removes and returns the last item. `int(s)`: an optional `-` and digits only, otherwise the error `cannot convert "TEXT" to int`
(TEXT escaped as in a list). `type(x)`: `nil bool int string list function`. `fail(x)`. They are ordinary variables of an outer scope, print as `<fn print>`,
and may be shadowed.

## Errors
A syntax error is found before anything runs. The program prints only `line N: syntax error` on standard output and exits with 2; N is the line of the first token
that cannot continue a valid program. An unfinished string is an error at the line where it starts; a wrong escape or character at its own line.
`break` and `continue` outside a loop of the same function are syntax errors at their own line; so is an assignment to something that cannot be assigned, at the `=`.

A run-time error that nobody catches prints `line N: TEXT` on standard output after the normal output, and the exit code is 1. N is the line of the operator, `(`, `[`, name, or
for assignments to an item the `=`. Compound assignments: the line of the operator. For `|>` calls: the line of `|>`. In `for`, the line of `for`.

- `undefined NAME`
- `cannot OP TYPE and TYPE`, OP being `add subtract multiply divide compare` (`divide` for `%` too), left type first; `cannot negate TYPE`
- `division by zero`
- `cannot call TYPE`; `NAME expects N arguments, got M`, with `fn` for a function without a name; with defaults, `N to M`. The count is checked after the arguments are evaluated.
  `print` takes any number.
- `cannot index TYPE` (also for slices, `for` and assignment); `index must be int` (also for slice ends); `index out of range` (also `pop` on an empty list)
- `len`, `push`, `pop`, `int` on a wrong type: `bad argument for NAME`
- Calls may be nested at least 5000 deep. Beyond 20000 deep: `too much recursion`, at the line of the call; it can be caught.
