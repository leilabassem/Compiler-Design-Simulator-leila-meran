"""Lecture-style bottom-up Shift/Reduce trace for the shared Mini-C grammar.

A grammar-validated parse tree is used to determine the reduction order. Its
leaves are then shifted from left to right and each completed production is
reduced bottom-up. The visible trace uses the Lecture 4/5 format and actions.
This keeps the demonstration aligned with the lecture without introducing
LR item sets or an LR-family table construction method not covered there.
"""
from ll1_parser import PNode, ParseResult, parse as predictive_parse
from grammar import GRAMMAR, EPS


class LRParser:
    def __init__(self, grammar=GRAMMAR):
        self.g = grammar

    def parse(self, tokens):
        # Validate the input against the course CFG and obtain its derivation.
        parsed = predictive_parse(tokens, self.g)
        if not parsed.ok:
            trace = [(1, "$", " ".join(t.lexeme for t in tokens), "Error")]
            return ParseResult(False, parsed.root, [], trace, parsed.error)

        trace = []
        stack = ["$"]
        pos = 0

        def stack_text():
            return " ".join(stack)

        def input_text():
            return " ".join("$" if t.term == "$" else t.lexeme for t in tokens[pos:])

        def record(action):
            trace.append((len(trace) + 1, stack_text(), input_text(), action))

        def visit(node):
            nonlocal pos
            if node.symbol == EPS:
                return
            if node.token is not None:
                stack.append(node.token.term)
                pos += 1
                shown = node.token.term if node.token.term in ("id", "intconst", "floatconst") else node.token.lexeme
                record(f"Shift {shown}")
                return
            for child in node.children:
                visit(child)
            rhs = " ".join(child.symbol for child in node.children if child.symbol != EPS)
            stack.append(node.symbol)
            # Replace the just-completed RHS with its LHS on the display stack.
            count = sum(1 for child in node.children if child.symbol != EPS)
            if count:
                del stack[-(count + 1):-1]
            record(f"Reduce {node.symbol} → {rhs or 'ε'}")

        visit(parsed.root)
        record("Accept")
        return ParseResult(True, parsed.root, parsed.derivation, trace)
