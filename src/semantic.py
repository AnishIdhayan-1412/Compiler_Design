"""
semantic.py - Semantic Analyzer for MathLang
Phase 3 of the MathLang Compiler Pipeline

Responsibilities:
  1. Symbol Table Construction  — track declared variables and their types
  2. Type Checking              — ensure operations use compatible types
  3. Type Inference/Annotation  — annotate AST nodes with resolved types
  4. Undefined Variable Check   — catch use-before-declare errors
  5. Re-declaration Check       — prevent duplicate variable names

The analyzer does a single-pass tree walk, building a flat symbol table
(no scoping needed for this DSL version).
"""

from ast_nodes import *
from typing import Dict


class SemanticError(Exception):
    pass


class SymbolTable:
    """Maps variable names to their declared types."""

    def __init__(self):
        self._table: Dict[str, str] = {}

    def declare(self, name: str, var_type: str):
        if name in self._table:
            raise SemanticError(f"Variable '{name}' is already declared.")
        self._table[name] = var_type

    def lookup(self, name: str) -> str:
        if name not in self._table:
            raise SemanticError(f"Undefined variable '{name}'.")
        return self._table[name]

    def update(self, name: str, new_type: str):
        """For assignment type-checking (used after lookup)."""
        # We don't allow re-typing; assignment must match declared type.
        pass

    def __repr__(self):
        return f"SymbolTable({self._table})"


class SemanticAnalyzer:
    """
    AST walker that performs semantic analysis.
    Annotates every expression node with `inferred_type`.
    """

    def __init__(self):
        self.symbols = SymbolTable()

    # ── Entry Point ───────────────────────────────────────────────────────────
    def analyze(self, program: Program):
        for stmt in program.statements:
            self.check_stmt(stmt)

    # ── Statements ────────────────────────────────────────────────────────────
    def check_stmt(self, node: Node):
        if isinstance(node, VarDecl):
            self.check_var_decl(node)
        elif isinstance(node, Assignment):
            self.check_assignment(node)
        elif isinstance(node, IfStmt):
            self.check_if(node)
        elif isinstance(node, WhileStmt):
            self.check_while(node)
        elif isinstance(node, PrintStmt):
            self.check_expr(node.value)   # any type is printable
        else:
            raise SemanticError(f"Unknown statement node: {type(node).__name__}")

    def check_var_decl(self, node: VarDecl):
        expr_type = self.check_expr(node.value)
        # Allow int→float implicit promotion
        if node.var_type == FLOAT and expr_type == INT:
            expr_type = FLOAT
        if expr_type != node.var_type:
            raise SemanticError(
                f"Type mismatch in declaration of '{node.name}': "
                f"declared '{node.var_type}', got '{expr_type}'."
            )
        self.symbols.declare(node.name, node.var_type)

    def check_assignment(self, node: Assignment):
        declared_type = self.symbols.lookup(node.name)
        expr_type = self.check_expr(node.value)
        if declared_type == FLOAT and expr_type == INT:
            expr_type = FLOAT
        if expr_type != declared_type:
            raise SemanticError(
                f"Type mismatch in assignment to '{node.name}': "
                f"declared '{declared_type}', got '{expr_type}'."
            )

    def check_if(self, node: IfStmt):
        cond_type = self.check_expr(node.condition)
        if cond_type != BOOL:
            raise SemanticError(
                f"If condition must be bool, got '{cond_type}'."
            )
        for stmt in node.then_body:
            self.check_stmt(stmt)
        if node.else_body:
            for stmt in node.else_body:
                self.check_stmt(stmt)

    def check_while(self, node: WhileStmt):
        cond_type = self.check_expr(node.condition)
        if cond_type != BOOL:
            raise SemanticError(
                f"While condition must be bool, got '{cond_type}'."
            )
        for stmt in node.body:
            self.check_stmt(stmt)

    # ── Expressions ───────────────────────────────────────────────────────────
    def check_expr(self, node: Node) -> str:
        """Returns the resolved type of the expression."""
        if isinstance(node, IntLiteral):
            node.inferred_type = INT
            return INT

        if isinstance(node, FloatLiteral):
            node.inferred_type = FLOAT
            return FLOAT

        if isinstance(node, BoolLiteral):
            node.inferred_type = BOOL
            return BOOL

        if isinstance(node, Identifier):
            t = self.symbols.lookup(node.name)
            node.inferred_type = t
            return t

        if isinstance(node, UnaryOp):
            return self.check_unary(node)

        if isinstance(node, BinaryOp):
            return self.check_binary(node)

        raise SemanticError(f"Unknown expression node: {type(node).__name__}")

    def check_unary(self, node: UnaryOp) -> str:
        t = self.check_expr(node.operand)
        if node.op == '-':
            if t not in (INT, FLOAT):
                raise SemanticError(f"Unary '-' requires int/float, got '{t}'.")
            node.inferred_type = t
            return t
        if node.op == 'not':
            if t != BOOL:
                raise SemanticError(f"'not' requires bool operand, got '{t}'.")
            node.inferred_type = BOOL
            return BOOL
        raise SemanticError(f"Unknown unary op '{node.op}'.")

    def check_binary(self, node: BinaryOp) -> str:
        lt = self.check_expr(node.left)
        rt = self.check_expr(node.right)

        # Logical ops
        if node.op in ('and', 'or'):
            if lt != BOOL or rt != BOOL:
                raise SemanticError(
                    f"'{node.op}' requires bool operands, got '{lt}' and '{rt}'."
                )
            node.inferred_type = BOOL
            return BOOL

        # Arithmetic ops
        if node.op in ('+', '-', '*', '/', '%'):
            if lt not in (INT, FLOAT) or rt not in (INT, FLOAT):
                raise SemanticError(
                    f"Arithmetic op '{node.op}' requires numeric operands, "
                    f"got '{lt}' and '{rt}'."
                )
            # Int + float → float (promotion)
            result_type = FLOAT if FLOAT in (lt, rt) else INT
            node.inferred_type = result_type
            return result_type

        # Comparison ops
        if node.op in ('==', '!=', '<', '>', '<=', '>='):
            if lt not in (INT, FLOAT, BOOL) or rt not in (INT, FLOAT, BOOL):
                raise SemanticError(
                    f"Comparison op '{node.op}' got incompatible types "
                    f"'{lt}' and '{rt}'."
                )
            if lt != rt:
                # Allow int vs float comparison
                if set((lt, rt)) != {INT, FLOAT}:
                    raise SemanticError(
                        f"Cannot compare '{lt}' and '{rt}'."
                    )
            node.inferred_type = BOOL
            return BOOL

        raise SemanticError(f"Unknown binary op '{node.op}'.")
