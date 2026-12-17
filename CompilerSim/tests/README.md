# Test programs

The test suite is grouped by filename prefix:
- `valid_`: syntactically and semantically valid programs.
- `lexical_`: scanner errors.
- `syntax_`: parser errors.
- `semantic_`: semantic errors.
- `bonus_`: optional back-end optimization examples.

Run all tests from the project folder:
```powershell
py run_tests.py
```
Each test has a captured output in `output/`, and `results.json` records the expected and actual statuses.

The bottom-up Shift/Reduce view also has a focused smoke test: `py test_lr_parser.py`.
