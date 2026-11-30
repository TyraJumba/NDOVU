# NDOVU

**NDOVU** is a Swahili-inspired programming language designed for native Swahili speakers who find English a barrier to learning programming. It celebrates African identity and encourages wider participation in technology.

NDOVU is the language users write programs in. **Python** is used to implement the tools that process and run NDOVU programs (files use the `.kis` extension).

## Language design

| Concept | Word |
|---|---|
| Variable declaration | `WEKA` |
| Output | `ONYESHA` |
| Conditional / alternative | `KAMA` / `LAKINI` |
| Repeat N times | `RUDIA` |
| While | `WAKATI` |
| End a block | `MWISHO` |
| True / False | `KWELI` / `SIKWELI` |
| And / Or / Not | `NA` / `AU` / `SIO` |

Operators: `+ - * / = == != < > <= >=`. Comments start with `#`.
Types: number, string, boolean. Variables are scoped to the block that declares them.

```text
WEKA umri = 20
KAMA umri >= 18
  ONYESHA "Mtu mzima"
LAKINI
  ONYESHA "Mtoto"
MWISHO
```

## How the pipeline works

```text
Source program (.kis)
   -> Lexer: characters -> lexemes -> tokens
   -> Parser: tokens checked against the grammar
   -> AST: program structure
   -> Semantic checks: declarations and types
   -> Interpreter: execution -> output
```

## Getting started

Requires Python 3.10 or newer and no external packages. Run commands from the repository root.

```bash
python src/main.py examples/valid/04_while.kis
python src/main.py examples/valid/02_conditional.kis --tokens --ast
python src/lexer.py examples/valid/demo.kis
python -m unittest discover -s tests -v
```

## Error handling

Each stage reports errors with line and column:
`[Lexical Error]`, `[Syntax Error]`, `[Semantic Error]` and `[Runtime Error]`.

## Repository structure

```text
NDOVU/
├── README.md
├── docs/       grammar.md, token-spec.md, project-checklist.md
├── src/        errors.py, lexer.py, ast_nodes.py, parser.py,
│               semantic.py, interpreter.py, main.py
├── examples/   valid/ and invalid/ sample programs
├── tests/      lexer, parser, execution and example tests
└── report/     PROJECT_REPORT.pdf
```

## Status

Complete: lexer, parser, AST, semantic analyzer, interpreter, and 37 passing tests.

## Contributing

Tyra Jumba 24-3428
Jeremy Jakes 25-1695
Philip Koin 25-1264
Reagan Atera 24-1685
Favor Gloria 23-1471
Maurice muigai 25-1613

## Acknowledgements

(List external code, libraries, tutorials and AI assistance, as required by the course policy.)
