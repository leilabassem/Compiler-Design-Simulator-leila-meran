"""Phase 1 - Lexical analyzer (scanner).

Produces: token stream (type, lexeme, line, column), an identifier table and a
list of lexical errors.  Scanning continues after an error so that all lexical
errors are reported in one run.
"""
import re
from dataclasses import dataclass, field

KEYWORDS = {"int", "float", "for"}
REL_OPS = {"<", ">", "<=", ">=", "==", "!="}
ARITH_OPS = {"+", "-", "*", "/", "%"}
DELIMITERS = {";", ",", "(", ")", "{", "}"}

TT_KEYWORD, TT_ID = "KEYWORD", "IDENTIFIER"
TT_INT, TT_FLOAT = "INT_CONST", "FLOAT_CONST"
TT_ARITH, TT_ASSIGN, TT_REL = "ARITH_OP", "ASSIGN_OP", "REL_OP"
TT_DELIM, TT_EOF = "DELIMITER", "EOF"


@dataclass
class Token:
    type: str
    lexeme: str
    line: int
    col: int

    @property
    def term(self):
        """Name of the grammar terminal this token represents."""
        if self.type == TT_ID:
            return "id"
        if self.type == TT_INT:
            return "intconst"
        if self.type == TT_FLOAT:
            return "floatconst"
        if self.type == TT_EOF:
            return "$"
        return self.lexeme


@dataclass
class LexError:
    line: int
    col: int
    category: str
    message: str


@dataclass
class IdentInfo:
    name: str
    first_line: int
    first_col: int
    occurrences: int = 1
    lines: list = field(default_factory=list)


_NUM_RUN = re.compile(r"[0-9][A-Za-z0-9_.]*")
_ID_RUN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def scan(src):
    """Return (tokens, lex_errors, ident_table)."""
    tokens, errors, idents = [], [], {}
    i, line, col, n = 0, 1, 1, len(src)

    def advance(k):
        nonlocal i, line, col
        for _ in range(k):
            if src[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    while i < n:
        ch = src[i]
        if ch in " \t\r\n":
            advance(1)
            continue
        # comments -------------------------------------------------------
        if src.startswith("//", i):
            j = src.find("\n", i)
            advance((n if j < 0 else j) - i)
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                errors.append(LexError(line, col, "Unterminated comment",
                                       "comment opened with '/*' is never closed"))
                advance(n - i)
            else:
                advance(j + 2 - i)
            continue
        # identifiers / keywords ----------------------------------------
        if ch.isalpha() or ch == "_":
            m = _ID_RUN.match(src, i)
            lex = m.group()
            if lex in KEYWORDS:
                tokens.append(Token(TT_KEYWORD, lex, line, col))
            else:
                tokens.append(Token(TT_ID, lex, line, col))
                info = idents.get(lex)
                if info is None:
                    idents[lex] = IdentInfo(lex, line, col, 1, [line])
                else:
                    info.occurrences += 1
                    info.lines.append(line)
            advance(len(lex))
            continue
        # numeric constants ---------------------------------------------
        if ch.isdigit():
            lex = _NUM_RUN.match(src, i).group()
            if re.fullmatch(r"[0-9]+", lex):
                tokens.append(Token(TT_INT, lex, line, col))
            elif re.fullmatch(r"[0-9]+\.[0-9]+", lex):
                tokens.append(Token(TT_FLOAT, lex, line, col))
            elif re.search(r"[A-Za-z_]", lex):
                errors.append(LexError(
                    line, col, "Malformed constant",
                    f"'{lex}' is not a valid number (digits followed by letters/underscore)"))
            else:
                errors.append(LexError(
                    line, col, "Malformed constant",
                    f"'{lex}' is not a valid floating-point constant "
                    f"(expected digits '.' digits)"))
            advance(len(lex))
            continue
        # operators / delimiters ----------------------------------------
        two = src[i:i + 2]
        if two in REL_OPS:
            tokens.append(Token(TT_REL, two, line, col))
            advance(2)
            continue
        if ch in REL_OPS:
            tokens.append(Token(TT_REL, ch, line, col))
        elif ch == "=":
            tokens.append(Token(TT_ASSIGN, ch, line, col))
        elif ch in ARITH_OPS:
            tokens.append(Token(TT_ARITH, ch, line, col))
        elif ch in DELIMITERS:
            tokens.append(Token(TT_DELIM, ch, line, col))
        else:
            errors.append(LexError(line, col, "Invalid character",
                                   f"character {ch!r} (U+{ord(ch):04X}) is not part of the language"))
        advance(1)

    tokens.append(Token(TT_EOF, "<EOF>", line, col))
    return tokens, errors, idents
