
import os
import streamlit as st
import display as D

from driver import compile_source
from grammar import GRAMMAR, EPS
from ast_nodes import (
    build_ast, Num, Var, Un, Bin, Cond,
    Decl, Assign, For, Block
)

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Compiler Simulator",
    page_icon="📘",
    layout="wide"
)

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background:#0B1120 !important; color:#F1F5F9 !important; }
section[data-testid="stSidebar"] { background:#111827 !important; border-right:1px solid #334155; }
.block-container { max-width:1450px; padding-top:1.25rem; padding-bottom:2.5rem; }
h1,h2,h3,h4,p,label,[data-testid="stMarkdownContainer"] { color:#E2E8F0; }
h1 { letter-spacing:-.5px; }
[data-testid="stMetric"] { background:#172338; border:1px solid #334155; border-radius:12px; padding:14px 16px; }
[data-testid="stMetricLabel"] { color:#94A3B8 !important; }
[data-testid="stMetricValue"] { color:#F8FAFC !important; }
.stTabs [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid #334155; }
.stTabs [data-baseweb="tab"] { color:#CBD5E1 !important; background:#111827; border-radius:8px 8px 0 0; padding:10px 14px; }
.stTabs [aria-selected="true"] { color:#38BDF8 !important; border-bottom:2px solid #38BDF8 !important; }
.stTextArea textarea,.stTextInput input,[data-baseweb="select"] > div { background:#172338 !important; color:#F1F5F9 !important; border-color:#475569 !important; }
[data-testid="stDataFrame"] { border:1px solid #334155; border-radius:10px; overflow:hidden; }
.stCode,pre { background:#111827 !important; border:1px solid #334155; border-radius:10px; }
.stButton button { border-radius:9px; min-height:44px; font-weight:650; }
.stButton button[kind="primary"] { background:#0EA5A4; border:1px solid #2DD4BF; color:#06201F; }
.stButton button[kind="primary"]:hover { background:#2DD4BF; border-color:#5EEAD4; }
hr { border-color:#334155; }
[data-testid="stAlert"] { border-radius:10px; }
.phase-card {background:linear-gradient(145deg,#172338,#111827);border:1px solid #334155;border-radius:14px;padding:14px 16px;margin:7px 0;}
.phase-kicker {font-size:11px;text-transform:uppercase;letter-spacing:1.1px;color:#94A3B8;font-weight:700;}
.phase-value {font-size:17px;font-weight:750;color:#F8FAFC;margin-top:4px;}
.token-wrap {display:flex;flex-wrap:wrap;gap:9px;margin:12px 0 18px 0;}
.token-chip {border:1px solid #475569;border-radius:10px;padding:9px 12px;background:#172338;min-width:76px;}
.token-chip .lex {font-family:monospace;font-size:16px;font-weight:750;color:#F8FAFC;}
.token-chip .typ {font-size:10px;letter-spacing:.7px;color:#94A3B8;margin-top:4px;}
.token-chip .pos {font-size:10px;color:#64748B;margin-top:2px;}
.scope-card {background:#172338;border:1px solid #334155;border-left:4px solid #2DD4BF;border-radius:12px;padding:12px 14px;margin:9px 0;}
.scope-title {font-weight:750;color:#5EEAD4;font-size:14px;margin-bottom:8px;}
.symbol-pill {display:inline-block;background:#0F172A;border:1px solid #475569;border-radius:8px;padding:6px 9px;margin:3px;font-family:monospace;color:#E2E8F0;font-size:12px;}
.rule-card {background:#172338;border:1px solid #334155;border-radius:12px;padding:12px;margin:6px 0;}
.rule-card b {color:#5EEAD4;}
.code-step {background:#0F172A;border:1px solid #334155;border-radius:10px;padding:10px 12px;margin:5px 0;font-family:monospace;color:#E2E8F0;}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER
# =========================================================

st.title("Compiler Design Simulator")
st.caption("CCS3202 · Systems Programming · Explore each compiler phase step by step.")
st.markdown("<div style='height:4px;width:76px;background:#2DD4BF;border-radius:8px;margin:8px 0 20px 0'></div>", unsafe_allow_html=True)


# =========================================================
# INPUT EXAMPLES
# =========================================================

examples = {
    "Example 1": """int a = 5;
int b = 3;
a = a + b;
""",

    "Example 2": """int i = 0;
for (i = 0; i < 3; i = i + 1) {
    i = i + 1;
}
""",

    "Example 3": """float total = 2.5;
int count = 4;
total = total + count * 2;
"""
}


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("1 · Source input")

    mode = st.radio(
        "Choose input",
        ["Example", "Upload file", "Write code"]
    )

    if mode == "Example":

        ex = st.selectbox(
            "Program",
            list(examples.keys())
        )

        source = examples[ex]

        descriptions = {
            "Example 1": "Declares variables and assigns an expression.",
            "Example 2": "Uses a for loop with initialization, condition and update.",
            "Example 3": "Uses int and float values in an arithmetic expression."
        }

        st.caption(descriptions[ex])

    elif mode == "Upload file":

        up = st.file_uploader(
            "Upload C-subset file",
            type=["c", "txt"]
        )

        source = (
            up.getvalue().decode("utf-8", "replace")
            if up else ""
        )

    else:

        source = st.text_area(
            "Source code",
            examples["Example 1"],
            height=220
        )

    st.divider()
    st.caption("Choose the parsing method inside the Grammar & Parser tab.")

    run = st.button(
        "▶  Compile program",
        type="primary",
        use_container_width=True
    )


# =========================================================
# SESSION STATE
# =========================================================

if run:
    st.session_state["source"] = source
    st.session_state["parser"] = "Both Parsers"

if "source" not in st.session_state:
    st.session_state["source"] = examples["Example 1"]

if "parser" not in st.session_state:
    st.session_state["parser"] = "Both Parsers"

source = st.session_state["source"]
choice = st.session_state["parser"]


# =========================================================
# GRAPHVIZ LABEL HELPER
# =========================================================

def escape_dot_label(label):
    """Escape text safely for a Graphviz quoted label."""
    return (
        str(label)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
    )


# =========================================================
# PARSE TREE
# =========================================================

def tree_dot(root):

    nodes = []
    edges = []

    def walk(node):

        current_id = len(nodes)

        label = node.symbol

        if node.token is not None:
            label += "\n" + node.token.lexeme

        nodes.append((current_id, label))

        for child in node.children:

            child_id = walk(child)

            edges.append((current_id, child_id))

        return current_id

    walk(root)

    output = [
        "digraph ParseTree {",
        "rankdir=TB;",
        'graph [bgcolor="transparent"];',
        'node [shape=box, style="rounded,filled", '
        'fillcolor="#1E293B", color="#38BDF8", '
        'fontcolor="#F1F5F9", fontname="Arial"];',
        'edge [color="#64748B"];'
    ]

    for node_id, label in nodes:

        safe_label = escape_dot_label(label)

        output.append(
            f'n{node_id} [label="{safe_label}"];'
        )

    for parent, child in edges:

        output.append(
            f'n{parent} -> n{child};'
        )

    output.append("}")

    return "\n".join(output)


def parse_tree_node_details(root):
    """Return stable labels and parent/child descriptions for tree inspection."""
    rows = []
    def walk(node, parent=None, path="Root"):
        label = node.symbol + (f" · {node.token.lexeme}" if node.token is not None else "")
        children = [child.symbol + (f" · {child.token.lexeme}" if child.token is not None else "") for child in node.children]
        rows.append((path + " / " + label, label, parent or "—", children or ["Leaf node"]))
        for index, child in enumerate(node.children, 1):
            walk(child, label, f"{path}.{index}")
    walk(root)
    return rows


# =========================================================
# ABSTRACT SYNTAX TREE
# =========================================================

def ast_dot(statements):

    nodes = []
    edges = []

    def add_node(label):

        node_id = len(nodes)

        nodes.append((node_id, label))

        return node_id

    def connect(parent, child):

        edges.append((parent, child))

    def visit(item):

        if isinstance(item, list):

            parent = add_node("Program")

            for statement in item:
                connect(parent, visit(statement))

            return parent

        if isinstance(item, Num):

            return add_node(
                "Number: " + item.tok.lexeme
            )

        if isinstance(item, Var):

            return add_node(
                "Identifier: " + item.tok.lexeme
            )

        if isinstance(item, Un):

            parent = add_node(
                "Unary " + item.op.lexeme
            )

            connect(parent, visit(item.e))

            return parent

        if isinstance(item, Bin):

            parent = add_node(
                "Operator " + item.op.lexeme
            )

            connect(parent, visit(item.l))
            connect(parent, visit(item.r))

            return parent

        if isinstance(item, Cond):

            parent = add_node(
                "Condition " + item.op.lexeme
            )

            connect(parent, visit(item.l))
            connect(parent, visit(item.r))

            return parent

        if isinstance(item, Decl):

            parent = add_node("Declaration list")

            for token, expression in item.items:

                declaration = add_node(
                    "Declaration: "
                    + item.type_tok.lexeme
                    + " "
                    + token.lexeme
                )

                connect(parent, declaration)

                if expression is not None:
                    connect(declaration, visit(expression))

            return parent

        if isinstance(item, Assign):

            parent = add_node(
                "Assignment: " + item.id_tok.lexeme
            )

            connect(parent, visit(item.expr))

            return parent

        if isinstance(item, For):

            parent = add_node("For loop")

            if item.init is not None:
                connect(parent, visit(item.init))

            connect(parent, visit(item.cond))
            connect(parent, visit(item.update))
            connect(parent, visit(item.body))

            return parent

        if isinstance(item, Block):

            parent = add_node("Block")

            for statement in item.stmts:
                connect(parent, visit(statement))

            return parent

        return add_node(str(item))

    visit(statements)

    output = [
        "digraph AST {",
        "rankdir=TB;",
        'graph [bgcolor="transparent"];',
        'node [shape=box, style="rounded,filled", '
        'fillcolor="#1E293B", color="#2DD4BF", '
        'fontcolor="#F1F5F9", fontname="Arial"];',
        'edge [color="#64748B"];'
    ]

    for node_id, label in nodes:

        safe_label = escape_dot_label(label)

        output.append(
            f'n{node_id} [label="{safe_label}"];'
        )

    for parent, child in edges:

        output.append(
            f'n{parent} -> n{child};'
        )

    output.append("}")

    return "\n".join(output)


# =========================================================
# RIGHTMOST DERIVATION FOR LR
# =========================================================

def rightmost_derivation(root):

    # Each item in the sentential form is a parse-tree node.
    current = [root]

    derivation = []

    def display_form(items):

        symbols = []

        for node in items:

            if node.token is not None:
                symbols.append(node.token.lexeme)

            else:
                symbols.append(node.symbol)

        return " ".join(symbols)

    derivation.append(
        ("Start", display_form(current))
    )

    step = 1

    while True:

        # Find the rightmost non-terminal.
        index = None

        for i in range(len(current) - 1, -1, -1):

            node = current[i]

            if node.token is None and node.symbol != EPS:
                index = i
                break

        if index is None:
            break

        node = current[index]

        replacement = [
            child
            for child in node.children
            if child.symbol != EPS
        ]

        rhs = " ".join(
            child.symbol for child in replacement
        ) or EPS

        production = f"{node.symbol} → {rhs}"

        current = (
            current[:index]
            + replacement
            + current[index + 1:]
        )

        derivation.append(
            (
                f"{step}. {production}",
                display_form(current)
            )
        )

        step += 1

    return derivation


# =========================================================
# COMPILATION
# =========================================================

r = compile_source(source, want_tac=True, parser_type="Both")

# Both parser results are available for side-by-side presentation.
# The driver selects a successful parse tree as the shared pipeline input.
pr = r.parse
ll_pr = r.parse_ll
lr_pr = r.parse_lr


# =========================================================
# SOURCE PROGRAM AND PIPELINE STATUS
# =========================================================

st.subheader("Source program")
st.code(source if source.strip() else "// Choose an example, upload a file, or write code.", language="c")

syntax_label = "Not checked" if pr is None else ("Accepted" if pr.ok else "Rejected")
status_label = {
    "ok": "Ready",
    "lexical_error": "Lexical errors",
    "syntax_error": "Syntax errors",
    "semantic_error": "Semantic errors"
}.get(r.status, r.status.replace("_", " ").title())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tokens", max(0, len(r.tokens) - 1))
c2.metric("Parsing methods", "LL + LR")
c3.metric("Syntax", syntax_label)
c4.metric("Pipeline status", status_label)

if r.lex_errors:
    with st.expander(f"Lexical diagnostics · {len(r.lex_errors)} issue(s)", expanded=True):
        for error in r.lex_errors:
            st.error(f"Line {error.line}, column {error.col} · {error.category}: {error.message}")
elif pr is not None and not pr.ok:
    st.error(f"Syntax error · Line {pr.error.line}, column {pr.error.col}: {pr.error.message}")
elif r.status == "semantic_error":
    st.warning("Parsing succeeded, but semantic analysis found errors. See the Semantics tab.")
elif pr is not None and pr.ok:
    st.success("Lexical and syntax analysis completed successfully.")

# =========================================================
# MAIN TABS
# =========================================================

tabs = st.tabs([
    "Tokens",
    "Grammar & Parser",
    "Trees",
    "Semantics",
    "3AC"
])


def html_escape(value):
    return (str(value).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def token_color(token_type):
    return {
        "KEYWORD": "#A78BFA", "IDENTIFIER": "#38BDF8",
        "INT_CONST": "#FBBF24", "FLOAT_CONST": "#FBBF24",
        "ARITH_OP": "#FB7185", "ASSIGN_OP": "#FB7185",
        "REL_OP": "#FB7185", "DELIMITER": "#94A3B8", "EOF": "#64748B"
    }.get(token_type, "#CBD5E1")


# =========================================================
# TAB 1: TOKENS
# =========================================================

with tabs[0]:

    st.subheader("Token stream")
    st.caption("The scanner reads characters and groups them into tokens. Each token below is colored by its category.")
    visible_tokens = [token for token in r.tokens if token.type != "EOF"]
    if visible_tokens:
        chips = []
        for token in visible_tokens:
            color = token_color(token.type)
            chips.append(
                f'<div class="token-chip" style="border-top:3px solid {color}">'
                f'<div class="lex">{html_escape(token.lexeme)}</div>'
                f'<div class="typ">{html_escape(token.type)}</div>'
                f'<div class="pos">Line {token.line} · Col {token.col}</div></div>'
            )
        st.markdown('<div class="token-wrap">' + ''.join(chips) + '</div>', unsafe_allow_html=True)
    else:
        st.info("No tokens were produced yet.")

    st.markdown("**Token category guide**")
    legend_cols = st.columns(4)
    for col, (label, color) in zip(legend_cols, [("Keyword", "#A78BFA"), ("Identifier", "#38BDF8"), ("Constant", "#FBBF24"), ("Operator", "#FB7185")]):
        col.markdown(f'<div class="phase-card"><span style="color:{color};font-weight:800">● {label}</span></div>', unsafe_allow_html=True)

    st.dataframe(
        [
            {
                "Token": token.type,
                "Lexeme": token.lexeme,
                "Line": token.line,
                "Column": token.col
            }
            for token in r.tokens
        ],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Identifier table")
    st.caption("Identifiers detected in the source program.")

    st.dataframe(
        [
            {
                "Identifier": item.name,
                "First line": item.first_line,
                "First column": item.first_col,
                "Occurrences": item.occurrences
            }
            for item in r.idents.values()
        ],
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# TAB 2: GRAMMAR AND PARSER
# =========================================================

with tabs[1]:

    st.subheader("Context-free grammar")

    st.code(
        "\n".join(
            f"{i + 1}. {GRAMMAR.prod_str(i)}"
            for i in range(len(GRAMMAR.prods))
        )
    )

    st.subheader("FIRST and FOLLOW")

    st.dataframe(
        [
            {
                "Non-terminal": symbol,
                "FIRST": ", ".join(
                    sorted(GRAMMAR.first[symbol])
                ),
                "FOLLOW": ", ".join(
                    sorted(GRAMMAR.follow[symbol])
                )
            }
            for symbol in GRAMMAR.nts
        ],
        hide_index=True,
        use_container_width=True
    )

    st.subheader("Choose parsing method")
    parser_view = st.radio(
        "Select the parser to inspect",
        ["LL Parser", "LR Parser"],
        horizontal=True,
        key="grammar_parser_choice",
        label_visibility="collapsed"
    )

    if parser_view == "LL Parser":
        st.markdown("### LL(1) Predictive Parser")
        st.caption("Top-down parsing · Predict / Match · Leftmost Derivation (LMD)")
        terminals = sorted(GRAMMAR.terminals) + ["$"]
        st.markdown("**LL(1) Parsing Table**")
        st.dataframe(
            [
                {
                    "Non-terminal": symbol,
                    **{
                        terminal: (
                            GRAMMAR.table[(symbol, terminal)] + 1
                            if (symbol, terminal) in GRAMMAR.table
                            else ""
                        )
                        for terminal in terminals
                    }
                }
                for symbol in GRAMMAR.nts
            ], hide_index=True, use_container_width=True
        )
        if ll_pr is None:
            st.info("LL parsing was not run.")
        elif ll_pr.ok:
            st.success("LL parser: Input accepted.")
        else:
            st.error(f"LL syntax error · Line {ll_pr.error.line}, column {ll_pr.error.col}: {ll_pr.error.message}")
        if ll_pr is not None and ll_pr.trace:
            st.markdown("**LL parsing trace**")
            st.caption("Predict selects a production; Match consumes a terminal.")
            def ll_action(action):
                if action.startswith("expand "):
                    return "Predict " + action[len("expand "):]
                if action.startswith("match "):
                    return "Match " + action[len("match "):]
                if action == "ACCEPT":
                    return "Accept"
                return action
            # Show the complete trace directly as a wide table; no step slider or preview card.
            st.dataframe(
                [{"Step": i + 1, "Stack": x[1], "Remaining Input": x[2], "Action": ll_action(x[3])}
                 for i, x in enumerate(ll_pr.trace)],
                use_container_width=True,
                hide_index=True,
                height=min(620, max(300, 38 * (len(ll_pr.trace) + 1)))
            )
        if ll_pr is not None and ll_pr.ok and ll_pr.derivation:
            with st.expander("Leftmost Derivation (LMD)"):
                st.code("\n".join(f"{n+1}. {prod}\n   {form}" for n,prod,form in ll_pr.derivation))

    else:
        st.markdown("### LR Shift/Reduce Parser")
        st.caption("Bottom-up parsing · Shift / Reduce · Rightmost Derivation (RMD)")
        st.markdown("**LR parsing method**")
        st.markdown("- **Shift:** Read the next input terminal.\n- **Reduce:** Replace a completed handle with its non-terminal.\n- **Accept:** The input is successfully parsed.")
        if lr_pr is None:
            st.info("LR parsing was not run.")
        elif lr_pr.ok:
            st.success("LR parser: Input accepted.")
        else:
            st.error(f"LR syntax error · Line {lr_pr.error.line}, column {lr_pr.error.col}: {lr_pr.error.message}")
        if lr_pr is not None and lr_pr.trace:
            st.markdown("**LR parsing trace**")
            # Show the complete trace directly as a wide table; no step slider or preview card.
            st.dataframe(
                [{"Step": i + 1, "Stack": x[1], "Remaining Input": x[2], "Action": x[3]}
                 for i, x in enumerate(lr_pr.trace)],
                use_container_width=True,
                hide_index=True,
                height=min(620, max(300, 38 * (len(lr_pr.trace) + 1)))
            )
        if lr_pr is not None and lr_pr.ok:
            with st.expander("Rightmost Derivation (RMD)"):
                derivation = rightmost_derivation(lr_pr.root)
                st.dataframe([{"Step":i,"Production Applied":prod,"Sentential Form":form} for i,(prod,form) in enumerate(derivation)], use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Shared pipeline")
    st.caption("After successful parsing, the selected common parse-tree root is passed to the same AST, Semantic Analysis, 3AC, and Optimisation phases.")
    if ll_pr is not None and lr_pr is not None and ll_pr.ok and lr_pr.ok:
        st.success("Both parsers accepted the source. Their outputs merge into the common compiler pipeline.")
    elif pr is not None and pr.ok:
        st.warning("At least one parser accepted the source. The successful parse tree continues through the shared pipeline.")
    else:
        st.info("The shared pipeline waits for a successful parse.")


# =========================================================
# TAB 3: TREES
# =========================================================

with tabs[2]:

    if pr is not None and pr.ok:
        st.subheader("Parse Trees and Shared Abstract Syntax Tree")
        st.caption("Inspect the parse tree produced by each parsing method. The common pipeline builds one AST from a successful parse tree.")
        parse_tree_tab, ast_tab, compare_tab = st.tabs(["Parse Tree", "Shared AST", "Comparison"])

        def show_parse_tree(tree_root, key_prefix):
            st.graphviz_chart(tree_dot(tree_root), use_container_width=True)
            parse_nodes = parse_tree_node_details(tree_root)
            selected = st.selectbox("Inspect a parse-tree node", [row[0] for row in parse_nodes], key=f"{key_prefix}_node")
            info = next(row for row in parse_nodes if row[0] == selected)
            left, right = st.columns(2)
            left.markdown(f"**Selected node**\n\n`{info[1]}`\n\n**Parent**\n\n`{info[2]}`")
            right.markdown("**Children**\n\n" + "\n".join(f"- `{child}`" for child in info[3]))

        with parse_tree_tab:
            available_tree_methods = []
            if ll_pr is not None and ll_pr.ok:
                available_tree_methods.append("LL Parse Tree")
            if lr_pr is not None and lr_pr.ok:
                available_tree_methods.append("LR Parse Tree")
            if available_tree_methods:
                tree_method = st.radio(
                    "Choose parse tree",
                    available_tree_methods,
                    horizontal=True,
                    key="parse_tree_method"
                )
                if tree_method == "LL Parse Tree":
                    st.markdown("**LL(1) Parse Tree · Output of Predictive Parsing**")
                    show_parse_tree(ll_pr.root, "ll_parse_tree")
                else:
                    st.markdown("**LR Parse Tree · Output of Shift/Reduce Parsing**")
                    show_parse_tree(lr_pr.root, "lr_parse_tree")
            else:
                st.warning("Neither parser produced an accepted parse tree for this input.")

        with ast_tab:
            st.markdown("**Shared Abstract Syntax Tree**")
            st.caption("This is the AST passed to Semantic Analysis and the later common compiler phases.")
            ast = build_ast(pr.root)
            st.graphviz_chart(ast_dot(ast), use_container_width=True)
            ast_nodes = []
            def collect_ast(item, parent="Program", path="Root"):
                if isinstance(item, list):
                    for index, child in enumerate(item, 1):
                        collect_ast(child, parent, f"{path}.{index}")
                elif item is not None:
                    label = type(item).__name__
                    detail = label
                    if isinstance(item, (Num, Var)):
                        detail += f" · {item.tok.lexeme}"
                    elif isinstance(item, (Un, Bin)):
                        detail += f" · {item.op.lexeme}"
                    ast_nodes.append((f"{path} / {detail}", detail, parent))
                    if isinstance(item, Decl):
                        for index, (tok, expr) in enumerate(item.items, 1):
                            ast_nodes.append((f"{path}.declarator{index} / {tok.lexeme}", f"Declarator · {tok.lexeme}", detail))
                            if expr is not None:
                                collect_ast(expr, f"Declarator · {tok.lexeme}", f"{path}.init{index}")
                    elif isinstance(item, Assign):
                        collect_ast(item.expr, detail, path + ".expr")
                    elif isinstance(item, Bin):
                        collect_ast(item.l, detail, path + ".left")
                        collect_ast(item.r, detail, path + ".right")
                    elif isinstance(item, Un):
                        collect_ast(item.e, detail, path + ".operand")
                    elif isinstance(item, Block):
                        collect_ast(item.stmts, detail, path + ".block")
                    elif isinstance(item, For):
                        collect_ast(item.init, detail, path + ".init")
                        collect_ast(item.cond.l, detail, path + ".condition.left")
                        collect_ast(item.cond.r, detail, path + ".condition.right")
                        collect_ast(item.update, detail, path + ".update")
                        collect_ast(item.body, detail, path + ".body")
            collect_ast(ast)
            if ast_nodes:
                selected_ast = st.selectbox("Inspect an AST node", [row[0] for row in ast_nodes], key="shared_ast_node")
                ast_info = next(row for row in ast_nodes if row[0] == selected_ast)
                st.markdown(f"**Selected node:** `{ast_info[1]}`  \n**Parent:** `{ast_info[2]}`")

        with compare_tab:
            left, right = st.columns(2)
            left.markdown('<div class="phase-card"><div class="phase-value">Parse Tree</div><p style="color:#CBD5E1">Follows CFG productions and contains grammar symbols and punctuation terminals.</p></div>', unsafe_allow_html=True)
            right.markdown('<div class="phase-card"><div class="phase-value">AST</div><p style="color:#CBD5E1">A compact representation that keeps meaningful operations and relationships for later phases.</p></div>', unsafe_allow_html=True)
            st.info("Both parsing methods should recognize the same grammar and represent the same program structure. The shared AST is built once after the parser branches merge.")
    else:
        st.info("Trees are displayed after successful parsing. Fix any lexical or syntax errors first.")


# =========================================================
# TAB 4: SEMANTIC ANALYSIS
# =========================================================

with tabs[3]:

    if pr is None or not pr.ok:

        st.info("Semantic analysis runs only after successful syntax analysis.")

    else:

        sem = r.sem

        if sem.diags:

            for diagnostic in sem.diags:

                message = (
                    f"Line {diagnostic.line}, "
                    f"column {diagnostic.col}: "
                    f"{diagnostic.category} — "
                    f"{diagnostic.message}"
                )

                if diagnostic.kind == "error":
                    st.error(message)

                else:
                    st.warning(message)

        else:

            st.success("No semantic errors.")

        st.subheader("Symbol table by scope")
        st.caption("A scope is a region where identifiers are visible. The global scope and nested blocks are shown separately.")
        scope_groups = {}
        for symbol in sem.symbols:
            scope_groups.setdefault((symbol.scope, symbol.level), []).append(symbol)
        if scope_groups:
            for (scope_name, level), symbols_in_scope in scope_groups.items():
                pills = "".join(
                    f'<span class="symbol-pill">{html_escape(sym.type)} <b>{html_escape(sym.name)}</b>'
                    f' · {"initialized" if sym.initialized else "not initialized"}</span>'
                    for sym in symbols_in_scope
                )
                st.markdown(
                    f'<div class="scope-card"><div class="scope-title">{html_escape(scope_name)} · Level {level}</div>{pills}</div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No declared identifiers were found.")

        st.subheader("Detailed symbol table")
        st.dataframe(
            [
                {
                    "Identifier": symbol.name,
                    "Type": symbol.type,
                    "Scope": symbol.scope,
                    "Level": symbol.level,
                    "Declaration line": symbol.line
                }
                for symbol in sem.symbols
            ],
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TAB 5: THREE ADDRESS CODE AND OPTIMIZATION
# =========================================================

with tabs[4]:

    if r.status == "ok":

        st.caption("Intermediate representation before and after optimization.")
        before_count, after_count = len(r.tac), len(r.opt)
        m1, m2, m3 = st.columns(3)
        m1.metric("3AC instructions", before_count)
        m2.metric("Optimized instructions", after_count)
        m3.metric("Instructions removed", max(0, before_count - after_count))
        st.markdown('<div class="phase-card"><div class="phase-kicker">Transformation flow</div><div class="phase-value">AST → Three-Address Code → Intermediate-Code Optimisation</div><div style="color:#94A3B8;margin-top:5px">Each intermediate instruction contains at most one main operation.</div></div>', unsafe_allow_html=True)
        left, right = st.columns(2)

        with left:

            st.markdown("**Three-address code**")

            st.code(
                "\n".join(str(item) for item in r.tac)
            )

        with right:

            st.markdown("**Optimized three-address code**")

            st.code(
                "\n".join(str(item) for item in r.opt)
            )

        st.subheader("Optimization log")
        if r.opt_log:
            for opt_name, before, after in r.opt_log:
                st.markdown(
                    '<div class="rule-card"><b>' + html_escape(opt_name) + '</b>'
                    + '<div class="code-step">Before: ' + html_escape(before)
                    + '</div><div class="code-step">After: ' + html_escape(after)
                    + '</div></div>', unsafe_allow_html=True
                )
        else:
            st.info("No optimization transformations were needed for this program.")

        st.dataframe(
            [
                {
                    "Optimization": name,
                    "Before": before,
                    "After": after
                }
                for name, before, after in r.opt_log
            ],
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("3AC and optimization are available only after lexical, syntax, and semantic analysis succeed.")
        if r.status == "semantic_error":
            st.warning("Resolve the semantic errors first, then compile again.")
