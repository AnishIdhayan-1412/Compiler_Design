# MathLang Compiler v1.0
### End-to-End Compiler for a Custom DSL — Compiler Design Project
**Course:** Compiler Design (21CSS303J) | **Dept:** III AIML

---

## Quick Start

```bash
# Compile a MathLang program to LLVM IR
python compiler.py examples/fibonacci.mlang

# With verbose output (tokens + AST)
python compiler.py examples/fibonacci.mlang --all

# Specify output file
python compiler.py examples/factorial.mlang -o output/factorial.ll
```

## Produce a Native Executable (requires LLVM)

```bash
python compiler.py examples/factorial.mlang -o factorial.ll
llc factorial.ll -o factorial.s
clang factorial.s -o factorial
./factorial         # outputs: 3628800
```

## Online Demo (no install needed)

1. Run: `python compiler.py examples/fibonacci.mlang`
2. Open: https://godbolt.org
3. Select **LLVM IR** as language
4. Paste the contents of `fibonacci.ll`
5. See native x86-64 assembly generated live!

---

## Project Structure

```
mathlang/
├── compiler.py       ← Main entry point (run this)
├── lexer.py          ← Phase 1: Lexical Analysis
├── parser.py         ← Phase 2: Syntax Analysis
├── semantic.py       ← Phase 3: Semantic Analysis
├── codegen.py        ← Phase 4–6: IR + Code Generation
├── ast_nodes.py      ← AST Node definitions
├── examples/
│   ├── hello.mlang       ← Basic variables and print
│   ├── fibonacci.mlang   ← Fibonacci sequence (while loop)
│   ├── factorial.mlang   ← 10! with if-else verification
│   └── demo.mlang        ← Full feature demonstration
└── output/
    ├── hello.ll
    ├── fibonacci.ll
    ├── factorial.ll
    └── demo.ll
```

---

## MathLang Language Syntax

```
// Variable declaration
let x: int = 42;
let pi: float = 3.14159;
let flag: bool = true;

// Assignment
x = x + 1;

// If-else
if x > 10 {
    print(x);
} else {
    print(0);
}

// While loop
while x < 100 {
    x = x * 2;
}

// Print
print(x);

// Supported types: int, float, bool
// Arithmetic: + - * / %
// Comparison: == != < > <= >=
// Logical:    and or not
```

---

## Compilation Pipeline

```
Source Code (.mlang)
      ↓
  [Phase 1] Lexer        → Token Stream
      ↓
  [Phase 2] Parser       → Abstract Syntax Tree (AST)
      ↓
  [Phase 3] Semantic     → Type-Annotated AST + Symbol Table
      ↓
  [Phase 4] IR Generator → LLVM IR (.ll file)
      ↓
  [Phase 5] opt          → Optimized IR (mem2reg, DCE, constprop)
      ↓
  [Phase 6] llc + clang  → Native x86-64 Executable
```
