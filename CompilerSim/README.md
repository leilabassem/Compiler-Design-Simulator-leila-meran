# Compiler Design Simulator (CCS3202)

A small, lecture-oriented compiler simulator for the C subset stated in the assignment.

## Run
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Interface
1. Choose Example 1, Example 2, Example 3, upload a source file, or write code.
2. Select LL Parser or LR Parser.
3. Click Run.
4. Inspect the five organized sections: Tokens, Grammar & parser, Trees, Semantics, and 3AC.

## Parsing methods
- **LL Parser:** top-down predictive parsing. It expands the left-most non-terminal and displays FIRST/FOLLOW, the predictive table, and the stack/input/action trace.
- **LR Parser:** a lecture-style bottom-up Shift/Reduce view. The accepted grammar derivation is replayed left-to-right: terminals are shifted and completed productions are reduced. The trace uses **Parsing Stack | Input | Action**. It is a teaching trace, not a table-driven LR implementation; no LR item sets or ACTION/GOTO table are introduced.

## Scope
The grammar is in `grammar.py` and is the grammar used by both parsers. It covers `int` and `float` declarations, comma-separated declarators, assignments, arithmetic expressions with precedence and parentheses, blocks, and `for` loops. It does not claim to implement full C.

## Semantic analysis
The semantic analyzer follows the lecture's two passes: symbol-table construction/declaration checks, then identifier resolution and type checking with AST symbol links.

## Optional back end
Three-address code and optimization are optional assignment bonus phases. They are shown separately from the required front end.

## Tests
Run:
```powershell
py run_tests.py
py test_lr_parser.py
```
The test inputs and captured outputs are under `tests/`.


### Parser note
The LR option provides a lecture-style bottom-up Shift/Reduce trace for the accepted grammar derivation. It is intended to demonstrate the stack, input, and Shift/Reduce actions from Lecture 4/5; it does not build LR item sets or an LR ACTION/GOTO table.
