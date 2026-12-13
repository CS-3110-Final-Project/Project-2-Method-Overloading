# Method Overloading Syntax Checker — CS 3110 Project 2

## What this project is
A simplified Java-style syntax checker that recognizes method declarations, detects duplicate parameter signatures, and resolves calls by exact int/float parameter types. A validated `access(int)` / `access(float)` call can operate the Project 1 turnstile. It is not a complete Java parser.

## Prerequisites (versions)
Python 3.9 or newer; standard library only.

## Build
No build step.

## Run on one input
Run `python main.py` from the project root, then choose option 2 for the bundled example or option 3 for a text file. `example_program.txt` contains the sample source.

## Reproduce the report's tables
Run `python tests/run.py` to evaluate 32 valid and invalid inputs and generate `results/test_results.csv`. The supported grammar is documented in `model/grammar.bnf` and integration mapping in `model/integration.json`.

The IEEE report is at `docs/report.pdf`; LaTeX source at `docs/report.tex`. The implementation uses a hand-written parser with a semantic signature table; unsupported Java constructs are explicitly limited. AI assistance is disclosed.
