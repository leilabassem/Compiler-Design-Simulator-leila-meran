"""AST classes and the parse-tree -> AST conversion used by later phases."""
from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class Num:
    tok: Any
    ty: str = None
    @property
    def line(self): return self.tok.line
    @property
    def col(self): return self.tok.col

@dataclass
class Var:
    tok: Any
    ty: str = None
    sym: Any = None
    @property
    def line(self): return self.tok.line
    @property
    def col(self): return self.tok.col

@dataclass
class Un:
    op: Any
    e: Any
    ty: str = None
    @property
    def line(self): return self.op.line
    @property
    def col(self): return self.op.col

@dataclass
class Bin:
    op: Any
    l: Any
    r: Any
    ty: str = None
    @property
    def line(self): return self.op.line
    @property
    def col(self): return self.op.col

@dataclass
class Cond:
    l: Any
    op: Any
    r: Any

@dataclass
class Decl:
    type_tok: Any
    items: list            # [(id token, init expr or None, symbol slot)]
    syms: list = field(default_factory=list)

@dataclass
class Assign:
    id_tok: Any
    expr: Any
    sym: Any = None

@dataclass
class For:
    init: Optional[Assign]
    cond: Cond
    update: Assign
    body: Any
    tok: Any = None

@dataclass
class Block:
    stmts: List[Any]
    tok: Any = None


# ---------------------------------------------------------------- builders
def build_ast(root):
    return _stmt_list(root.children[0])

def _stmt_list(n):
    out = []
    while n.children[0].symbol != "ε":
        out.append(_stmt(n.children[0]))
        n = n.children[1]
    return out

def _stmt(n):
    c = n.children[0]
    return {"Decl": _decl, "Assign": _assign, "ForStmt": _for, "Block": _block}[c.symbol](c)

def _block(n):
    return Block(_stmt_list(n.children[1]), n.children[0].token)

def _decl(n):
    type_tok = n.children[0].children[0].token
    items = []
    def declarator(d):
        init = d.children[1]
        e = _expr(init.children[1]) if init.children[0].symbol == "=" else None
        items.append((d.children[0].token, e))
    dl = n.children[1]
    declarator(dl.children[0])
    tail = dl.children[1]
    while tail.children[0].symbol != "ε":
        declarator(tail.children[1])
        tail = tail.children[2]
    return Decl(type_tok, items)

def _assign(n):
    return Assign(n.children[0].token, _expr(n.children[2]))

def _for(n):
    c = n.children
    init = _assign(c[2].children[0]) if c[2].children[0].symbol == "Assign" else None
    cn = c[4]
    cond = Cond(_expr(cn.children[0]), cn.children[1].children[0].token, _expr(cn.children[2]))
    return For(init, cond, _assign(c[6]), _stmt(c[8]), c[0].token)

def _expr(n):
    left = _term(n.children[0])
    p = n.children[1]
    while p.children[0].symbol != "ε":
        left = Bin(p.children[0].token, left, _term(p.children[1]))
        p = p.children[2]
    return left

def _term(n):
    left = _factor(n.children[0])
    p = n.children[1]
    while p.children[0].symbol != "ε":
        left = Bin(p.children[0].token, left, _factor(p.children[1]))
        p = p.children[2]
    return left

def _factor(n):
    c = n.children
    s = c[0].symbol
    if s == "(":
        return _expr(c[1])
    if s == "-":
        return Un(c[0].token, _factor(c[1]))
    if s == "id":
        return Var(c[0].token)
    return Num(c[0].token)
