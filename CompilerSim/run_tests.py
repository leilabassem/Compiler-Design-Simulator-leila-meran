#!/usr/bin/env python3
"""Runs every program in tests/, compares the pipeline outcome with the
'// EXPECT:' header, saves the full simulator output to tests/output/<name>.txt
and writes tests/results.json (used to build the report)."""
import contextlib, glob, io, json, os, re, sys
from types import SimpleNamespace
import main as M
from driver import compile_source

HERE = os.path.dirname(os.path.abspath(__file__))


def run_one(path):
    src = open(path, encoding="utf-8").read()
    expect = re.search(r"//\s*EXPECT:\s*(\w+)", src).group(1)
    purpose = re.search(r"//\s*PURPOSE:\s*(.*)", src).group(1).strip()
    name = os.path.basename(path)
    is_bonus = name.startswith("bonus") or name.startswith("valid")
    r = compile_source(src, want_tac=True)
    args = SimpleNamespace(tree=False, trace=False, grammar=False, tac=is_bonus,
                           no_derivation=False, brief=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report(r, name, args)
    out = buf.getvalue()
    open(os.path.join(HERE, "tests", "output", name.replace(".c", ".txt")), "w", encoding="utf-8").write(out)

    diags = []
    if r.lex_errors:
        diags += [f"[Lexical Error] line {e.line}, col {e.col}: {e.category} - {e.message}" for e in r.lex_errors]
    elif r.status == "syntax_error":
        e = r.parse.error
        diags.append(f"[Syntax Error] line {e.line}, col {e.col}: {e.message}")
    elif r.sem:
        for d in r.sem.diags:
            tag = "Semantic Error" if d.kind == "error" else "Semantic Warning"
            diags.append(f"[{tag}] line {d.line}, col {d.col}: {d.category} - {d.message}")
    equiv = None
    if r.opt is not None:
        equiv = (r.run_before == r.run_after) and isinstance(r.run_after, dict)
    passed = (r.status == expect) and (equiv is not False)
    return dict(name=name, source=src, expect=expect, actual=r.status, purpose=purpose,
                diagnostics=diags, equivalent=equiv, passed=passed,
                tac=[str(i) for i in r.tac] if r.tac else None,
                opt=[str(i) for i in r.opt] if r.opt else None,
                opt_log=r.opt_log if r.opt_log else None,
                symbols=[(s.name, s.type, s.scope, s.line) for s in r.sem.symbols] if r.sem else None,
                run=r.run_after if r.opt else None)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    results = [run_one(p) for p in sorted(glob.glob(os.path.join(HERE, "tests", "*.c")))]
    print(f"{'TEST':<36}{'EXPECTED':<18}{'ACTUAL':<18}{'OPT-EQUIV':<11}RESULT")
    for r in results:
        eq = "-" if r["equivalent"] is None else ("same" if r["equivalent"] else "DIFF")
        print(f"{r['name']:<36}{r['expect']:<18}{r['actual']:<18}{eq:<11}{'PASS' if r['passed'] else 'FAIL'}")
    n = sum(r["passed"] for r in results)
    print(f"\n{n}/{len(results)} tests passed")
    json.dump(results, open(os.path.join(HERE, "tests", "results.json"), "w"), indent=1, default=str)
    sys.exit(0 if n == len(results) else 1)


if __name__ == "__main__":
    main()
