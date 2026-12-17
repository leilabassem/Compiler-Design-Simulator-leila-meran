# Compiler Design Project Report

## 1. Project scope
This simulator implements the subset required by the CCS3202 assignment: `int` and `float` declarations, assignments, arithmetic expressions, parentheses, blocks, and the required `for` loop. It is a subset of C, not a full C compiler.

## 2. Lecture basis
- **Lecture 2 – Language Representation:** context-free grammar and production rules.
- **Lecture 3 – Compiler:** compiler phases, scanner, tokens, syntax tree, semantic analysis and intermediate code.
- **Lecture 4/5 – Parsing:** LL top-down predictive parsing and LR bottom-up parsing; LL actions and LR Shift/Reduce/Accept/Error actions.
- **Lecture 6 – Semantic Analysis and Intermediate Code:** two-pass semantic analysis, symbol-table links, type checking, 3AC records and optimization.

## 3. Grammar
The single implemented grammar is defined in `grammar.py`. Both parsers use that grammar.

Start symbol: `Program`

```text
Program    -> StmtList
StmtList   -> Stmt StmtList | ε
Stmt       -> Decl | Assign ; | ForStmt | Block
Block      -> { StmtList }
Decl       -> Type DeclList ;
Type       -> int | float
DeclList   -> Declarator DeclTail
DeclTail   -> , Declarator DeclTail | ε
Declarator -> id DeclInit
DeclInit   -> = Expr | ε
Assign     -> id = Expr
ForStmt    -> for ( ForInit ; Cond ; Assign ) Stmt
ForInit    -> Assign | ε
Cond       -> Expr RelOp Expr
RelOp      -> < | > | <= | >= | == | !=
Expr       -> Term ExprP
ExprP      -> + Term ExprP | - Term ExprP | ε
Term       -> Factor TermP
TermP      -> * Factor TermP | / Factor TermP | % Factor TermP | ε
Factor     -> ( Expr ) | - Factor | id | intconst | floatconst
```

The expression grammar separates `Expr` and `Term` so multiplication/division/modulo bind more tightly than addition/subtraction. Parentheses and unary minus are included.

## 4. Lexical analysis
The scanner produces token type, lexeme, line and column. It distinguishes keywords, identifiers, integer/floating constants, arithmetic operators, assignment and relational operators, delimiters, and EOF. It also records identifiers and reports malformed constants, invalid characters and unterminated comments.

## 5. Syntax analysis

### LL(1)
The LL parser is top-down and predictive. It uses the grammar's FIRST/FOLLOW sets and predictive parsing table. Its trace records stack, remaining input and parser action; production expansion creates the left-most derivation. The interface displays FIRST/FOLLOW, the LL(1) table and derivation.

### LR Parser (Lecture 4/5 bottom-up algorithm)
The LR view presents the bottom-up procedure from Lecture 4/5. The same course grammar is validated first, then the accepted derivation is replayed from left to right: terminals are shifted onto the stack and completed grammar productions are reduced bottom-up. The trace uses the lecture format: **Parsing Stack | Input | Action**, with **Shift**, **Reduce**, **Accept**, and **Error** actions. This is a teaching trace of the Shift/Reduce sequence; it does not construct LR item sets or an ACTION/GOTO table, and does not claim to implement an SLR, LALR, or Canonical LR(1) table-driven parser.

Both parsers consume the scanner's token stream. They do not rescan source text.

## 6. Parse tree and syntax tree
The parse tree shows the grammar symbols and matched tokens. The AST is built from the parse tree and shows the language constructs and expression operators. The Streamlit interface draws both as node-and-edge diagrams.

## 7. Semantic analysis
The semantic analyzer follows the two-pass lecture method:
1. Traverse declarations and build the scoped symbol table; detect duplicate declarations in the same scope.
2. Traverse statements and expressions; resolve identifiers, link AST identifier nodes to symbol-table entries, annotate expression types and report undeclared identifiers, incompatible assignments and invalid operand types.

## 8. Optional back-end phases
The assignment marks these as optional bonus phases. When semantic analysis succeeds, the project can generate three-address code and show optimization output. The UI labels these as optional back-end work, separate from the required front end.

## 9. Tests
Run `py run_tests.py`. The included suite has 21 cases: valid programs, lexical errors, syntax errors, semantic errors and optimization examples. The test runner checks expected status and checks that optimization preserves the interpreted result for optimization examples.

## 10. Run instructions
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

The application opens at the local URL printed by Streamlit. The parser selector lets the user run the same source through LL Parser or LR Parser.
