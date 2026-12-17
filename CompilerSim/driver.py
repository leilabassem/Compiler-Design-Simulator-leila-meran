"""Pipeline: source -> scanner -> parser -> semantic analyzer -> (3AC -> optimiser)."""
from dataclasses import dataclass
from lexer import scan
from ll1_parser import parse as parse_ll
from lr_parser import LRParser
from ast_nodes import build_ast
from semantic import analyze
from tac import generate_tac, run_tac
from optimizer import optimize


@dataclass
class Result:
    source: str
    tokens: list = None
    lex_errors: list = None
    idents: dict = None
    parse: object = None
    parse_ll: object = None
    parse_lr: object = None
    ast: list = None
    sem: object = None
    tac: list = None
    types: dict = None
    temps: set = None
    opt: list = None
    opt_log: list = None
    run_before: object = None
    run_after: object = None
    status: str = "ok"       # ok | lexical_error | syntax_error | semantic_error


def _vars_only(res, temps):
    if isinstance(res, dict):
        return {k: v for k, v in res.items() if k not in temps}
    return res


def compile_source(src, want_tac=True, parser_type="LL Parser"):
    r = Result(src)
    r.tokens, r.lex_errors, r.idents = scan(src)
    if r.lex_errors:
        r.status = "lexical_error"
        return r
    # Both parsing methods are displayed together. Their successful
    # parse-tree roots merge into one shared downstream compiler pipeline.
    if parser_type in ("Both", "Both Parsers"):
        r.parse_ll = parse_ll(r.tokens)
        r.parse_lr = LRParser().parse(r.tokens)
        # Use a successful root for the common AST/semantic/IR phases.
        r.parse = r.parse_ll if r.parse_ll.ok else r.parse_lr
        if not r.parse.ok:
            r.status = "syntax_error"
            return r
    elif parser_type in ("LR Parser", "LR"):
        r.parse_lr = LRParser().parse(r.tokens)
        r.parse = r.parse_lr
    else:
        r.parse_ll = parse_ll(r.tokens)
        r.parse = r.parse_ll
    if not r.parse.ok:
        r.status = "syntax_error"
        return r
    r.ast = build_ast(r.parse.root)
    r.sem = analyze(r.ast)
    if any(d.kind == "error" for d in r.sem.diags):
        r.status = "semantic_error"
        return r
    if want_tac:
        r.tac, r.types, r.temps = generate_tac(r.ast, r.sem.symbols)
        r.opt, r.opt_log = optimize(r.tac, r.types, r.temps)
        r.run_before = _vars_only(run_tac(r.tac, r.types), r.temps)
        r.run_after = _vars_only(run_tac(r.opt, r.types), r.temps)
    return r
