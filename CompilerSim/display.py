"""Text rendering of every phase's output (command-line UI)."""
from grammar import GRAMMAR, EPS
from ll1_parser import disp

W = 78


def banner(title):
    return "\n" + "=" * W + f"\n {title}\n" + "=" * W


def table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(h), *(len(r[i]) for r in rows)) if rows else len(h)
              for i, h in enumerate(headers)]
    line = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join("{:<%d}" % w for w in widths) + " |"
    out = [line, fmt.format(*headers), line]
    out += [fmt.format(*r) for r in rows]
    out.append(line)
    return "\n".join(out)


def show_source(src, name):
    lines = [banner(f"SOURCE PROGRAM  ({name})")]
    for n, l in enumerate(src.splitlines() or [""], 1):
        lines.append(f"{n:>3} | {l}")
    return "\n".join(lines)


def show_tokens(tokens):
    rows = [(i, t.type, t.lexeme, t.line, t.col) for i, t in enumerate(tokens, 1)]
    return banner("PHASE 1 - LEXICAL ANALYSIS: TOKEN STREAM") + "\n" + \
        table(["#", "Token type", "Lexeme", "Line", "Col"], rows)


def show_lex_errors(errors):
    if not errors:
        return banner("LEXICAL DIAGNOSTICS") + "\nNo lexical errors."
    out = [banner("LEXICAL DIAGNOSTICS")]
    for e in errors:
        out.append(f"[Lexical Error] line {e.line}, col {e.col}: {e.category} - {e.message}")
    out.append(f"{len(errors)} lexical error(s). Parsing is skipped.")
    return "\n".join(out)


def show_idents(idents):
    rows = [(i.name, i.first_line, i.first_col, i.occurrences,
             ",".join(str(x) for x in sorted(set(i.lines)))) for i in idents.values()]
    return banner("PHASE 1 - IDENTIFIER TABLE (built by the scanner)") + "\n" + \
        (table(["Name", "1st line", "1st col", "Uses", "Lines"], rows) if rows else "(no identifiers)")


def show_grammar():
    out = [banner("CONTEXT-FREE GRAMMAR (start symbol: %s)" % GRAMMAR.start)]
    for i, _ in enumerate(GRAMMAR.prods, 1):
        out.append(f"({i:>2}) {GRAMMAR.prod_str(i - 1)}")
    return "\n".join(out)


def show_first_follow():
    rows = [(A, "{ " + ", ".join(sorted(GRAMMAR.first[A])) + " }",
             "{ " + ", ".join(sorted(GRAMMAR.follow[A])) + " }") for A in GRAMMAR.nts]
    return banner("FIRST / FOLLOW SETS") + "\n" + table(["Non-terminal", "FIRST", "FOLLOW"], rows)


def show_ll_table():
    terms = sorted(GRAMMAR.terminals) + ["$"]
    rows = []
    for A in GRAMMAR.nts:
        row = [A] + [str(GRAMMAR.table[(A, t)] + 1) if (A, t) in GRAMMAR.table else "" for t in terms]
        rows.append(row)
    return banner("LL(1) PARSING TABLE (entries = production numbers)") + "\n" + \
        table(["NT"] + terms, rows)


def show_trace(pr):
    return banner("PHASE 2 - LL(1) PARSING TRACE") + "\n" + \
        table(["Step", "Stack (top at left)", "Remaining input", "Action"], pr.trace)


def show_derivation(pr):
    out = [banner("PHASE 2 - LEFT-MOST DERIVATION")]
    for step, prod, form in pr.derivation:
        out.append(f"{step:>3}. {prod:<38}\n       => {form}")
    return "\n".join(out)


def show_tree(root):
    out = [banner("PHASE 2 - PARSE TREE")]

    def walk(n, prefix, last, top):
        label = n.symbol if n.symbol != "$" else "$"
        if n.token is not None:
            label += f"  [{n.token.lexeme}]"
        out.append(label if top else prefix + ("└── " if last else "├── ") + label)
        kp = "" if top else prefix + ("    " if last else "│   ")
        for k, c in enumerate(n.children):
            walk(c, kp, k == len(n.children) - 1, False)
    walk(root, "", True, True)
    return "\n".join(out)


def show_syntax(pr):
    out = [banner("SYNTAX DIAGNOSTICS")]
    if pr.ok:
        out.append("Syntax OK - the token stream is a valid sentence of the grammar.")
    else:
        e = pr.error
        out.append(f"[Syntax Error] line {e.line}, col {e.col}: {e.message}")
        out.append("Parsing stopped at the first syntax error (semantic analysis skipped).")
    return "\n".join(out)


def show_semantic(sem):
    out = [banner("SEMANTIC DIAGNOSTICS")]
    if not sem.diags:
        out.append("No semantic errors or warnings.")
    for d in sem.diags:
        tag = "Semantic Error" if d.kind == "error" else "Semantic Warning"
        out.append(f"[{tag}] line {d.line}, col {d.col}: {d.category} - {d.message}")
    ne = sum(d.kind == "error" for d in sem.diags)
    nw = len(sem.diags) - ne
    out.append(f"{ne} error(s), {nw} warning(s).")
    return "\n".join(out)


def show_symbols(sem):
    rows = [(s.name, s.type, s.scope, s.level, s.line, "yes" if s.initialized else "no")
            for s in sem.symbols]
    return banner("SYMBOL TABLE (after semantic analysis)") + "\n" + \
        (table(["Name", "Type", "Scope", "Level", "Decl line", "Initialised"], rows)
         if rows else "(empty)")


def show_tac(title, code):
    out = [banner(title)]
    for i in code:
        out.append(f"    {i}" if i.kind != "label" else f"  {i}")
    return "\n".join(out)


def show_opt_log(log):
    out = [banner("OPTIMISATIONS APPLIED")]
    if not log:
        out.append("(none)")
    for tech, b, a in log:
        out.append(f"* {tech:<40} {b}   ==>   {a}")
    return "\n".join(out)


def show_equiv(r):
    out = [banner("OPTIMISATION CORRECTNESS CHECK (3AC interpreter)")]
    out.append(f"final values before optimisation: {r.run_before}")
    out.append(f"final values after  optimisation: {r.run_after}")
    out.append("Result: IDENTICAL - optimisation preserved the program's meaning."
               if r.run_before == r.run_after else "Result: MISMATCH!")
    return "\n".join(out)
