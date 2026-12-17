"""Phase 2 - Syntax analysis: table-driven LL(1) predictive parser.

A predictive parser always expands the left-most non-terminal, so the sequence
of productions it applies *is* a Left-Most Derivation (LMD).  The parser also
builds the parse tree and records a full parsing trace (stack / input / action).
"""
from dataclasses import dataclass, field
from grammar import GRAMMAR, EPS

DISPLAY = {"id": "identifier", "intconst": "integer constant",
           "floatconst": "floating constant", "$": "end of input"}


def disp(sym):
    return DISPLAY.get(sym, f"'{sym}'")


def tokdesc(tok):
    """Human-readable description of the offending token."""
    if tok.term == "$":
        return "end of input"
    if tok.term in ("id", "intconst", "floatconst"):
        return f"{DISPLAY[tok.term]} '{tok.lexeme}'"
    return f"'{tok.lexeme}'"


@dataclass
class PNode:
    symbol: str
    children: list = field(default_factory=list)
    token: object = None


@dataclass
class SyntaxDiag:
    line: int
    col: int
    message: str


@dataclass
class ParseResult:
    ok: bool
    root: PNode
    derivation: list      # [(step, production text, sentential form)]
    trace: list           # [(step, stack, remaining input, action)]
    error: SyntaxDiag = None


def parse(tokens, G=GRAMMAR):
    root = PNode(G.start)
    stack = [PNode("$"), root]            # top of stack = end of list
    pos = 0
    consumed = []
    derivation = [(0, "(start symbol)", f"<{G.start}>")]
    trace = []

    def form():
        rest = [f"<{n.symbol}>" if n.symbol in G.nts else n.symbol
                for n in reversed(stack[1:])]
        return " ".join(consumed + rest)

    def stack_str():
        return " ".join(("<%s>" % n.symbol) if n.symbol in G.nts else n.symbol
                        for n in reversed(stack))

    def rest_input():
        lex = [t.lexeme for t in tokens[pos:pos + 7]]
        s = " ".join(lex)
        return s + (" …" if len(tokens) - pos > 7 else "")

    def fail(msg, tok):
        return ParseResult(False, root, derivation, trace,
                           SyntaxDiag(tok.line, tok.col, msg))

    while True:
        X, tok = stack[-1], tokens[pos]
        a = tok.term
        step = len(trace) + 1
        if X.symbol == "$":
            if a == "$":
                trace.append((step, stack_str(), rest_input(), "ACCEPT"))
                return ParseResult(True, root, derivation, trace)
            return fail(f"unexpected {tokdesc(tok)}; expected end of input", tok)

        if X.symbol in G.nts:
            idx = G.table.get((X.symbol, a))
            if idx is None:
                exp = sorted({b for (A, b) in G.table if A == X.symbol})
                names = ", ".join(disp(e) for e in exp)
                prev = tokens[pos - 1] if pos > 0 else None
                hint = ""
                if prev and ";" in exp and prev.line < tok.line:
                    hint = f"  Hint: a ';' may be missing at the end of line {prev.line}."
                return fail(f"unexpected {tokdesc(tok)} while parsing <{X.symbol}>; "
                            f"expected one of: {names}.{hint}", tok)
            trace.append((step, stack_str(), rest_input(), f"expand {G.prod_str(idx)}"))
            _, rhs = G.prods[idx]
            stack.pop()
            kids = [PNode(s) for s in rhs] or [PNode(EPS)]
            X.children = kids
            for k in reversed(kids):
                if k.symbol != EPS:
                    stack.append(k)
            derivation.append((len(derivation), G.prod_str(idx), form()))
        else:
            if X.symbol == a:
                trace.append((step, stack_str(), rest_input(), f"match '{tok.lexeme}'"))
                X.token = tok
                consumed.append(tok.lexeme)
                stack.pop()
                pos += 1
            else:
                prev = tokens[pos - 1] if pos > 0 else None
                hint = (f" (after '{prev.lexeme}' on line {prev.line})" if prev else "")
                return fail(f"expected {disp(X.symbol)} but found {tokdesc(tok)}{hint}", tok)
