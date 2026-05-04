"""
ast_nodes.py - Abstract Syntax Tree Node Definitions for MathLang
MathLang Compiler - Compiler Design Project
"""

from dataclasses import dataclass, field
from typing import List, Optional, Union


# ─── Type Constants ───────────────────────────────────────────────────────────
INT   = 'int'
FLOAT = 'float'
BOOL  = 'bool'
VOID  = 'void'


# ─── Base Node ────────────────────────────────────────────────────────────────
@dataclass
class Node:
    """Base class for all AST nodes."""
    pass


# ─── Expression Nodes ─────────────────────────────────────────────────────────
@dataclass
class IntLiteral(Node):
    """Integer literal: 42, -7, 0"""
    value: int

@dataclass
class FloatLiteral(Node):
    """Floating-point literal: 3.14, 2.0"""
    value: float

@dataclass
class BoolLiteral(Node):
    """Boolean literal: true / false"""
    value: bool

@dataclass
class Identifier(Node):
    """Variable reference: x, result, counter"""
    name: str
    inferred_type: Optional[str] = None   # filled in by semantic pass

@dataclass
class BinaryOp(Node):
    """Binary operation: left op right
    Arithmetic: +  -  *  /  %
    Comparison: <  >  <=  >=  ==  !=
    Logical:    and  or
    """
    op: str
    left: Node
    right: Node
    inferred_type: Optional[str] = None

@dataclass
class UnaryOp(Node):
    """Unary operation: -expr  or  not expr"""
    op: str
    operand: Node
    inferred_type: Optional[str] = None


# ─── Statement Nodes ──────────────────────────────────────────────────────────
@dataclass
class VarDecl(Node):
    """Variable declaration: let x: int = 10;"""
    name: str
    var_type: str
    value: Node

@dataclass
class Assignment(Node):
    """Variable assignment: x = x + 1;"""
    name: str
    value: Node

@dataclass
class IfStmt(Node):
    """If-else statement:
    if condition { ... } else { ... }
    """
    condition: Node
    then_body: List[Node]
    else_body: Optional[List[Node]] = None

@dataclass
class WhileStmt(Node):
    """While loop: while condition { ... }"""
    condition: Node
    body: List[Node]

@dataclass
class PrintStmt(Node):
    """Print statement: print(expr);"""
    value: Node

@dataclass
class Program(Node):
    """Root node - entire program"""
    statements: List[Node] = field(default_factory=list)
