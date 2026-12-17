#!/usr/bin/env python3
"""Front-End Compiler Simulator (scanner -> LL(1) parser -> semantic analyzer
-> optional 3AC generation and optimisation) for a subset of C.

Usage:
    python main.py program.c [options]
    python main.py                      (interactive menu)
Run  python main.py -h  for all options.
"""
import argparse, glob, os, sys
import display as D
from driver import compile_source

EXIT = {"ok": 0, "lexical_error": 1, "syntax_error": 2, "semantic_error": 3}


def report(r, name, a):
    P = lambda s: print(s)
    P(D.show_source(r.source, name))
    P(D.show_tokens(r.tokens)) if not a.brief else None
    P(D.show_idents(r.idents)) if not a.brief else None
    P(D.show_lex_errors(r.lex_errors))
    if r.status == "lexical_error":
        return
    if a.grammar:
        P(D.show_grammar()); P(D.show_first_follow()); P(D.show_ll_table())
    if a.trace:
        P(D.show_trace(r.parse))
    if not a.no_derivation and not a.brief:
        P(D.show_derivation(r.parse))
    if a.tree:
        P(D.show_tree(r.parse.root))
    P(D.show_syntax(r.parse))
    if r.status == "syntax_error":
        return
    P(D.show_semantic(r.sem))
    P(D.show_symbols(r.sem))
    if r.status == "semantic_error":
        return
    if a.tac:
        P(D.show_tac("PHASE 4 (BONUS) - THREE-ADDRESS CODE", r.tac))
        P(D.show_tac("PHASE 5 (BONUS) - OPTIMISED THREE-ADDRESS CODE", r.opt))
        P(D.show_opt_log(r.opt_log))
        P(D.show_equiv(r))
    P("\nRESULT: " + {"ok": "program accepted by all phases."}.get(r.status, r.status))


def menu():
    files = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "*.c")))
    print("Front-End Compiler Simulator - choose a test program (or type a path):")
    for i, f in enumerate(files, 1):
        print(f"  {i:>2}. {os.path.basename(f)}")
    c = input("> ").strip()
    return files[int(c) - 1] if c.isdigit() and 0 < int(c) <= len(files) else c


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="source file in the supported C subset")
    ap.add_argument("--tree", action="store_true", help="print the parse tree")
    ap.add_argument("--trace", action="store_true", help="print the LL(1) stack/input/action trace")
    ap.add_argument("--grammar", action="store_true", help="print CFG, FIRST/FOLLOW and the LL(1) table")
    ap.add_argument("--tac", action="store_true", help="bonus: print 3AC and optimised 3AC")
    ap.add_argument("--no-derivation", action="store_true", help="hide the (long) derivation listing")
    ap.add_argument("--brief", action="store_true", help="only diagnostics and symbol table")
    ap.add_argument("--all", action="store_true", help="enable grammar, trace, tree and tac output")
    a = ap.parse_args()
    if a.all:
        a.grammar = a.trace = a.tree = a.tac = True
    path = a.file or menu()
    try:
        src = open(path, encoding="utf-8").read()
    except OSError as e:
        sys.exit(f"cannot open {path}: {e}")
    r = compile_source(src, want_tac=a.tac)
    report(r, os.path.basename(path), a)
    sys.exit(EXIT[r.status])


if __name__ == "__main__":
    main()
