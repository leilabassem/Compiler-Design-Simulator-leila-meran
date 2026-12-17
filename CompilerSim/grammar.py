"""The CFG used by the parser, and the LL(1) machinery derived from it.

GRAMMAR_TEXT is the single source of truth: the report, the FIRST/FOLLOW sets,
the parsing table and the parser all come from this one string.
"""
EPS = "ε"

GRAMMAR_TEXT = """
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
"""


class Grammar:
    def __init__(self, text):
        self.prods = []          # list of (lhs, [rhs symbols]); [] means epsilon
        self.nts = []            # non-terminals in order of appearance
        for raw in text.strip().splitlines():
            lhs, rhs = raw.split("->")
            lhs = lhs.strip()
            if lhs not in self.nts:
                self.nts.append(lhs)
            for alt in rhs.split(" | "):
                syms = alt.split()
                self.prods.append((lhs, [] if syms == [EPS] else syms))
        self.start = self.nts[0]
        self.terminals = []
        for _, rhs in self.prods:
            for s in rhs:
                if s not in self.nts and s not in self.terminals:
                    self.terminals.append(s)
        self.first = self._first_sets()
        self.follow = self._follow_sets()
        self.table, self.conflicts = self._build_table()

    def first_of_seq(self, seq, first=None):
        first = first or self.first
        res = set()
        for s in seq:
            if s in self.nts:
                res |= first[s] - {EPS}
                if EPS not in first[s]:
                    return res
            else:
                res.add(s)
                return res
        res.add(EPS)
        return res

    def _first_sets(self):
        first = {A: set() for A in self.nts}
        changed = True
        while changed:
            changed = False
            for A, rhs in self.prods:
                f = self.first_of_seq(rhs, first)
                if not f <= first[A]:
                    first[A] |= f
                    changed = True
        return first

    def _follow_sets(self):
        follow = {A: set() for A in self.nts}
        follow[self.start].add("$")
        changed = True
        while changed:
            changed = False
            for A, rhs in self.prods:
                for k, B in enumerate(rhs):
                    if B not in self.nts:
                        continue
                    f = self.first_of_seq(rhs[k + 1:])
                    add = (f - {EPS}) | (follow[A] if EPS in f else set())
                    if not add <= follow[B]:
                        follow[B] |= add
                        changed = True
        return follow

    def _build_table(self):
        table, conflicts = {}, []
        for idx, (A, rhs) in enumerate(self.prods):
            f = self.first_of_seq(rhs)
            lookahead = (f - {EPS}) | (self.follow[A] if EPS in f else set())
            for a in lookahead:
                if (A, a) in table:
                    conflicts.append((A, a, table[(A, a)], idx))
                table[(A, a)] = idx
        return table, conflicts

    def prod_str(self, idx):
        A, rhs = self.prods[idx]
        return f"{A} → {' '.join(rhs) if rhs else EPS}"


GRAMMAR = Grammar(GRAMMAR_TEXT)
assert not GRAMMAR.conflicts, f"Grammar is not LL(1): {GRAMMAR.conflicts}"
