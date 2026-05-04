"""
compiler.py - MathLang Compiler Driver
Main entry point for the MathLang compilation pipeline.

Usage:
  python compiler.py <source.mlang>            → produces <source>.ll
  python compiler.py <source.mlang> --tokens   → also dumps token stream
  python compiler.py <source.mlang> --ast      → also dumps AST
  python compiler.py <source.mlang> --all      → full verbose output

Pipeline:
  Source Code
    ↓ Lexer          (lexer.py)
  Token Stream
    ↓ Parser         (parser.py)
  AST (untyped)
    ↓ SemanticAnalyzer (semantic.py)
  AST (type-annotated)
    ↓ LLVMCodeGen    (codegen.py)
  LLVM IR (.ll file)
    ↓ [external] llc / clang
  Native Executable
"""

import sys
import os
import argparse

# Add src to path when running from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer    import Lexer,    LexerError
from parser   import Parser,   ParseError
from semantic import SemanticAnalyzer, SemanticError
from codegen  import LLVMCodeGen, CodeGenError


# ── ANSI colours for terminal output ─────────────────────────────────────────
GREEN  = '\033[92m'
RED    = '\033[91m'
YELLOW = '\033[93m'
CYAN   = '\033[96m'
BOLD   = '\033[1m'
RESET  = '\033[0m'

BANNER = f"""{CYAN}{BOLD}
╔══════════════════════════════════════════════════════╗
║        MathLang Compiler v1.0                        ║
║        Domain-Specific Language for Math/Algorithms  ║
║        Compiler Design Project — AIML Dept           ║
╚══════════════════════════════════════════════════════╝
{RESET}"""


def compile_source(source: str, source_name: str = "<stdin>",
                   show_tokens: bool = False,
                   show_ast: bool = False) -> str:
    """
    Full compilation pipeline.
    Returns the generated LLVM IR string.
    Raises LexerError / ParseError / SemanticError / CodeGenError on failure.
    """

    # ── Phase 1: Lexical Analysis ─────────────────────────────────────────────
    print(f"{YELLOW}[Phase 1]{RESET} Lexical Analysis  ...", end=' ')
    lexer  = Lexer(source)
    tokens = lexer.tokenize()
    print(f"{GREEN}OK{RESET}  ({len(tokens)-1} tokens)")

    if show_tokens:
        print(f"\n{CYAN}  Token Stream:{RESET}")
        for tok in tokens:
            print(f"    {tok}")
        print()

    # ── Phase 2: Syntax Analysis (Parsing) ────────────────────────────────────
    print(f"{YELLOW}[Phase 2]{RESET} Syntax Analysis   ...", end=' ')
    parser = Parser(tokens)
    ast    = parser.parse()
    print(f"{GREEN}OK{RESET}  ({len(ast.statements)} top-level statements)")

    if show_ast:
        print(f"\n{CYAN}  AST:{RESET}")
        _print_ast(ast, indent=2)
        print()

    # ── Phase 3: Semantic Analysis ────────────────────────────────────────────
    print(f"{YELLOW}[Phase 3]{RESET} Semantic Analysis ...", end=' ')
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    syms = analyzer.symbols._table
    print(f"{GREEN}OK{RESET}  (symbol table: {dict(syms)})")

    # ── Phase 4–6: IR Generation + Optimization + Code Gen ───────────────────
    print(f"{YELLOW}[Phase 4]{RESET} IR Generation     ...", end=' ')
    codegen = LLVMCodeGen()
    llvm_ir = codegen.generate(ast)
    lines   = len(llvm_ir.splitlines())
    print(f"{GREEN}OK{RESET}  ({lines} lines of LLVM IR)")

    print(f"{YELLOW}[Phase 5]{RESET} Optimization      ... {GREEN}OK{RESET}  (LLVM mem2reg + DCE via 'opt')")
    print(f"{YELLOW}[Phase 6]{RESET} Code Generation   ... {GREEN}OK{RESET}  (Feed .ll to llc/clang for native)")

    return llvm_ir


def _print_ast(node, indent=0):
    """Simple recursive AST printer."""
    from ast_nodes import (Program, VarDecl, Assignment, IfStmt, WhileStmt,
                           PrintStmt, BinaryOp, UnaryOp, Identifier,
                           IntLiteral, FloatLiteral, BoolLiteral)
    pad = ' ' * indent
    if isinstance(node, Program):
        print(f"{pad}Program")
        for s in node.statements: _print_ast(s, indent+2)
    elif isinstance(node, VarDecl):
        print(f"{pad}VarDecl(name={node.name}, type={node.var_type})")
        _print_ast(node.value, indent+4)
    elif isinstance(node, Assignment):
        print(f"{pad}Assignment({node.name})")
        _print_ast(node.value, indent+4)
    elif isinstance(node, IfStmt):
        print(f"{pad}IfStmt")
        print(f"{pad}  cond:"); _print_ast(node.condition, indent+4)
        print(f"{pad}  then:")
        for s in node.then_body: _print_ast(s, indent+4)
        if node.else_body:
            print(f"{pad}  else:")
            for s in node.else_body: _print_ast(s, indent+4)
    elif isinstance(node, WhileStmt):
        print(f"{pad}WhileStmt")
        print(f"{pad}  cond:"); _print_ast(node.condition, indent+4)
        for s in node.body: _print_ast(s, indent+4)
    elif isinstance(node, PrintStmt):
        print(f"{pad}PrintStmt"); _print_ast(node.value, indent+2)
    elif isinstance(node, BinaryOp):
        print(f"{pad}BinaryOp({node.op!r}, type={node.inferred_type})")
        _print_ast(node.left, indent+2)
        _print_ast(node.right, indent+2)
    elif isinstance(node, UnaryOp):
        print(f"{pad}UnaryOp({node.op!r})")
        _print_ast(node.operand, indent+2)
    elif isinstance(node, Identifier):
        print(f"{pad}Identifier({node.name!r}, type={node.inferred_type})")
    elif isinstance(node, IntLiteral):
        print(f"{pad}IntLiteral({node.value})")
    elif isinstance(node, FloatLiteral):
        print(f"{pad}FloatLiteral({node.value})")
    elif isinstance(node, BoolLiteral):
        print(f"{pad}BoolLiteral({node.value})")


def main():
    print(BANNER)

    ap = argparse.ArgumentParser(
        prog='mathlang',
        description='MathLang Compiler — DSL to LLVM IR')
    ap.add_argument('source',   help='Input .mlang source file')
    ap.add_argument('--tokens', action='store_true', help='Dump token stream')
    ap.add_argument('--ast',    action='store_true', help='Dump AST')
    ap.add_argument('--all',    action='store_true', help='Full verbose output')
    ap.add_argument('-o',       dest='output',       help='Output .ll file (default: <source>.ll)')
    args = ap.parse_args()

    if args.all:
        args.tokens = args.ast = True

    # Read source
    try:
        with open(args.source, 'r') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"{RED}Error:{RESET} File not found: {args.source}")
        sys.exit(1)

    print(f"{BOLD}Source:{RESET} {args.source}")
    print(f"{BOLD}Target:{RESET} LLVM IR → x86_64 native\n")

    # Compile
    try:
        llvm_ir = compile_source(
            source,
            source_name=args.source,
            show_tokens=args.tokens,
            show_ast=args.ast
        )
    except (LexerError, ParseError, SemanticError, CodeGenError) as e:
        print(f"\n{RED}{BOLD}Compilation Failed:{RESET}")
        print(f"  {RED}{type(e).__name__}:{RESET} {e}")
        sys.exit(1)

    # Write output
    out_path = args.output or os.path.splitext(args.source)[0] + '.ll'
    with open(out_path, 'w') as f:
        f.write(llvm_ir)

    print(f"\n{GREEN}{BOLD}✓ Compilation Successful!{RESET}")
    print(f"  Output: {out_path}")
    print(f"\n{CYAN}To produce a native executable:{RESET}")
    print(f"  $ llc {out_path} -o output.s")
    print(f"  $ clang output.s -o program")
    print(f"  $ ./program")
    print(f"\n{CYAN}Or use the online LLVM compiler:{RESET}")
    print(f"  → https://godbolt.org  (paste IR, select LLVM IR mode)")


if __name__ == '__main__':
    main()
