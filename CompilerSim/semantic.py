"""Phase 3 - Semantic analysis.

Rules implemented (documented in the report):
  R1  every identifier must be declared before use (block-structured scopes)
  R2  an identifier may be declared only once per scope
  R3  types: int < float.  int -> float assignment is allowed (widening);
      float -> int assignment/initialisation is an error (narrowing)
  R4  + - * / : int op int = int ; if either operand is float the result is float
  R5  %  requires two int operands; result int
  R6  division / modulus by a literal zero is an error
  R7  loop condition is Cond := Expr RelOp Expr over numeric operands (always Boolean);
      comparing floats with == or != is only a warning
  R8  (warning) reading a variable that has not been initialised/assigned yet
"""
from dataclasses import dataclass
from ast_nodes import *


@dataclass
class Symbol:
    name: str
    type: str
    scope: str
    level: int
    line: int
    col: int
    initialized: bool
    ir_name: str = ""
    warned: bool = False


@dataclass
class SemDiag:
    kind: str        # "error" | "warning"
    category: str
    message: str
    line: int
    col: int


class SemanticAnalyzer:
    def __init__(self):
        self.diags = []
        self.symbols = []
        self.scopes = [("global", {})]
        self._block_count = 0
        self._ir_names = {}

    # -- helpers -----------------------------------------------------------
    def err(self, cat, msg, node_or_tok):
        self.diags.append(SemDiag("error", cat, msg, node_or_tok.line, node_or_tok.col))

    def warn(self, cat, msg, node_or_tok):
        self.diags.append(SemDiag("warning", cat, msg, node_or_tok.line, node_or_tok.col))

    def lookup(self, name):
        for _, tbl in reversed(self.scopes):
            if name in tbl:
                return tbl[name]
        return None

    def push(self, label=None):
        self._block_count += 1
        self.scopes.append((label or f"block{self._block_count}", {}))

    def pop(self):
        self.scopes.pop()

    def declare(self, tok, ty, initialized):
        name = tok.lexeme
        scope_name, tbl = self.scopes[-1]
        if name in tbl:
            prev = tbl[name]
            self.err("Duplicate declaration",
                     f"'{name}' is already declared in scope '{scope_name}' "
                     f"(first declared at line {prev.line}, col {prev.col})", tok)
            return None
        n = self._ir_names.get(name, 0)
        self._ir_names[name] = n + 1
        sym = Symbol(name, ty, scope_name, len(self.scopes) - 1, tok.line, tok.col,
                     initialized, name if n == 0 else f"{name}_{n}")
        tbl[name] = sym
        self.symbols.append(sym)
        return sym

    # -- driver ------------------------------------------------------------
    def analyze(self, stmts):
        self.stmt_list(stmts)
        return self

    def stmt_list(self, stmts):
        for s in stmts:
            self.stmt(s)

    def stmt(self, s):
        if isinstance(s, Decl):
            ty = s.type_tok.lexeme
            for tok, init in s.items:
                if init is not None:
                    ity = self.expr(init)
                    if ty == "int" and ity == "float":
                        self.err("Type mismatch",
                                 f"cannot initialise int variable '{tok.lexeme}' with a float expression "
                                 f"(narrowing conversion)", tok)
                s.syms.append(self.declare(tok, ty, init is not None))
        elif isinstance(s, Assign):
            self.assign(s)
        elif isinstance(s, Block):
            self.push()
            self.stmt_list(s.stmts)
            self.pop()
        elif isinstance(s, For):
            self.push(f"for{self._block_count + 1}")
            if s.init:
                self.assign(s.init)
            self.cond(s.cond)
            self.stmt(s.body)
            self.assign(s.update)
            self.pop()

    def assign(self, a):
        sym = self.lookup(a.id_tok.lexeme)
        rty = self.expr(a.expr)
        if sym is None:
            self.err("Undeclared variable",
                     f"'{a.id_tok.lexeme}' is assigned before being declared", a.id_tok)
            return
        a.sym = sym
        if sym.type == "int" and rty == "float":
            self.err("Type mismatch",
                     f"cannot assign a float expression to int variable '{sym.name}' "
                     f"(narrowing conversion)", a.id_tok)
        sym.initialized = True

    def cond(self, c):
        lt, rt = self.expr(c.l), self.expr(c.r)
        if "float" in (lt, rt) and c.op.lexeme in ("==", "!="):
            self.warn("Float comparison",
                      f"comparing floating-point values with '{c.op.lexeme}' may be unreliable", c.op)

    # -- expressions -> type -------------------------------------------------
    def expr(self, e):
        if isinstance(e, Num):
            e.ty = "int" if e.tok.type == "INT_CONST" else "float"
        elif isinstance(e, Var):
            sym = self.lookup(e.tok.lexeme)
            if sym is None:
                self.err("Undeclared variable", f"'{e.tok.lexeme}' is used but never declared", e.tok)
                e.ty = "error"
            else:
                e.sym, e.ty = sym, sym.type
                if not sym.initialized and not sym.warned:
                    sym.warned = True
                    self.warn("Uninitialized variable",
                              f"'{sym.name}' is read before it is given a value", e.tok)
        elif isinstance(e, Un):
            e.ty = self.expr(e.e)
        elif isinstance(e, Bin):
            lt, rt = self.expr(e.l), self.expr(e.r)
            op = e.op.lexeme
            if "error" in (lt, rt):
                e.ty = "error"
            elif op == "%":
                if lt != "int" or rt != "int":
                    self.err("Invalid operand type",
                             f"operator '%' requires int operands but got {lt} and {rt}", e.op)
                e.ty = "int"
            else:
                e.ty = "float" if "float" in (lt, rt) else "int"
            if op in ("/", "%") and isinstance(e.r, Num) and float(e.r.tok.lexeme) == 0:
                self.err("Division by zero",
                         f"right operand of '{op}' is the literal constant {e.r.tok.lexeme}", e.op)
        return e.ty


def analyze(stmts):
    a = SemanticAnalyzer().analyze(stmts)
    return a
