"""Smoke tests for the lecture-style bottom-up Shift/Reduce trace."""
from pathlib import Path
from lexer import scan
from lr_parser import LRParser

valid = sorted(Path("tests").glob("valid_*.c"))
invalid = sorted(Path("tests").glob("syntax_*.c"))
passed = 0
for path in valid:
    tokens, errors, _ = scan(path.read_text(encoding="utf-8"))
    result = LRParser().parse(tokens)
    assert not errors and result.ok, path.name
    assert result.trace[-1][3] == "Accept", path.name
    assert any(row[3].startswith("Shift ") for row in result.trace), path.name
    assert any(row[3].startswith("Reduce ") for row in result.trace), path.name
    passed += 1
for path in invalid:
    tokens, errors, _ = scan(path.read_text(encoding="utf-8"))
    result = LRParser().parse(tokens)
    assert not errors and not result.ok, path.name
    assert result.trace[-1][3] == "Error", path.name
    passed += 1
print(f"{passed}/{len(valid) + len(invalid)} LR-view tests passed")
