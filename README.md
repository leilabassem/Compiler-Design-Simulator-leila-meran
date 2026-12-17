# Compiler Design Simulator

A Python-based Compiler Design Simulator developed for CCS3202 – Systems Programming.

## Features
- Lexical Analysis
- LL(1) Predictive Parsing
- LR Shift/Reduce Parsing
- Parse Tree and Abstract Syntax Tree (AST)
- Semantic Analysis
- Three-Address Code Generation
- Code Optimization

## Installation

```bash
py -m pip install -r CompilerSim/requirements.txt
```

## Run the Project

```bash
cd CompilerSim
py -m streamlit run app.py
```

## Testing

```bash
cd CompilerSim
py run_tests.py
py test_lr_parser.py
```

## Project Structure

The `CompilerSim` folder contains the source code, parser implementations, semantic analyzer, tests, and documentation.

## Course

CCS3202 – Systems Programming
