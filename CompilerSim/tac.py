"""Bonus Phase 4 - Three-Address Code (3AC) generation + a small 3AC interpreter.

The interpreter exists only to *verify* that optimisation preserves meaning:
the program is run before and after optimisation and the final values of all
source variables are compared.
"""
import re
from dataclasses import dataclass
from ast_nodes import *

CONST_RE = re.compile(r"^-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")
INT_RE = re.compile(r"^-?\d+$")


def is_const(x):
    return x is not None and CONST_RE.match(x) is not None


def const_type(x):
    return "int" if INT_RE.match(x) else "float"


@dataclass
class Instr:
    kind: str                # copy | bin | neg | label | goto | iffalse
    dst: str = None
    a: str = None
    op: str = None
    b: str = None
    ty: str = None           # operation type for bin/neg: int | float
    target: str = None

    def __str__(self):
        k = self.kind
        if k == "copy":    return f"{self.dst} = {self.a}"
        if k == "bin":     return f"{self.dst} = {self.a} {self.op} {self.b}"
        if k == "neg":     return f"{self.dst} = -{self.a}"
        if k == "label":   return f"{self.target}:"
        if k == "goto":    return f"goto {self.target}"
        if k == "iffalse": return f"ifFalse {self.a} {self.op} {self.b} goto {self.target}"

    def uses(self):
        if self.kind in ("copy", "neg"):
            return [self.a]
        if self.kind in ("bin", "iffalse"):
            return [self.a, self.b]
        return []

    def clone(self):
        return Instr(self.kind, self.dst, self.a, self.op, self.b, self.ty, self.target)


class TACGenerator:
    def __init__(self, symbols):
        self.code = []
        self.types = {s.ir_name: s.type for s in symbols}   # name -> int|float
        self.user_names = set(self.types)
        self.temps = set()
        self._t = 0
        self._l = 0

    def new_temp(self, ty):
        while True:
            self._t += 1
            name = f"t{self._t}"
            if name not in self.user_names:
                break
        self.temps.add(name)
        self.types[name] = ty
        return name

    def new_label(self):
        self._l += 1
        return f"L{self._l}"

    def emit(self, *a, **k):
        self.code.append(Instr(*a, **k))

    def generate(self, stmts):
        for s in stmts:
            self.stmt(s)
        return self.code

    def stmt(self, s):
        if isinstance(s, Decl):
            for (tok, init), sym in zip(s.items, s.syms):
                if init is not None and sym is not None:
                    self.emit("copy", dst=sym.ir_name, a=self.expr(init))
        elif isinstance(s, Assign):
            self.emit("copy", dst=s.sym.ir_name, a=self.expr(s.expr))
        elif isinstance(s, Block):
            for x in s.stmts:
                self.stmt(x)
        elif isinstance(s, For):
            if s.init:
                self.stmt(s.init)
            start, end = self.new_label(), self.new_label()
            self.emit("label", target=start)
            a, b = self.expr(s.cond.l), self.expr(s.cond.r)
            self.emit("iffalse", a=a, op=s.cond.op.lexeme, b=b, target=end)
            self.stmt(s.body)
            self.stmt(s.update)
            self.emit("goto", target=start)
            self.emit("label", target=end)

    def expr(self, e):
        if isinstance(e, Num):
            return e.tok.lexeme
        if isinstance(e, Var):
            return e.sym.ir_name
        if isinstance(e, Un):
            a = self.expr(e.e)
            t = self.new_temp(e.ty)
            self.emit("neg", dst=t, a=a, ty=e.ty)
            return t
        a, b = self.expr(e.l), self.expr(e.r)
        t = self.new_temp(e.ty)
        self.emit("bin", dst=t, a=a, op=e.op.lexeme, b=b, ty=e.ty)
        return t


def generate_tac(stmts, symbols):
    g = TACGenerator(symbols)
    code = g.generate(stmts)
    return code, g.types, g.temps


# ------------------------------------------------------------------ interpreter
def c_div(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def c_mod(a, b):
    return a - b * c_div(a, b)


def evaluate(op, a, b, ty):
    if op == "+": return a + b
    if op == "-": return a - b
    if op == "*": return a * b
    if op == "/": return c_div(a, b) if ty == "int" else a / b
    if op == "%": return c_mod(a, b)
    return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b,
            "==": a == b, "!=": a != b}[op]


def run_tac(code, types, max_steps=200000):
    """Execute 3AC; returns {variable: value} for all non-temporary names,
    or the string 'ERROR: ...' on runtime failure."""
    env = {n: (0.0 if t == "float" else 0) for n, t in types.items()}
    labels = {i.target: k for k, i in enumerate(code) if i.kind == "label"}

    def val(x):
        if is_const(x):
            return float(x) if const_type(x) == "float" else int(x)
        return env[x]

    def store(dst, v):
        env[dst] = float(v) if types[dst] == "float" else int(v)

    pc, steps = 0, 0
    try:
        while pc < len(code):
            steps += 1
            if steps > max_steps:
                return "ERROR: step limit exceeded"
            i = code[pc]
            pc += 1
            if i.kind == "copy":
                store(i.dst, val(i.a))
            elif i.kind == "neg":
                store(i.dst, -val(i.a))
            elif i.kind == "bin":
                a, b = val(i.a), val(i.b)
                if i.ty == "float":
                    a, b = float(a), float(b)
                store(i.dst, evaluate(i.op, a, b, i.ty))
            elif i.kind == "goto":
                pc = labels[i.target]
            elif i.kind == "iffalse":
                if not evaluate(i.op, val(i.a), val(i.b), None):
                    pc = labels[i.target]
    except ZeroDivisionError:
        return "ERROR: division by zero"
    return env
