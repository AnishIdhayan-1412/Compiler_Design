"""
parser.py - Recursive Descent Parser for MathLang
Phase 2 of the MathLang Compiler Pipeline

Converts the flat token stream into a hierarchical
Abstract Syntax Tree (AST) using top-down recursive descent.

Grammar (simplified BNF):
  program     → statement* EOF
  statement   → var_decl | assignment | if_stmt | while_stmt | print_stmt
  var_decl    → 'let' IDENT ':' type '=' expr ';'
  assignment  → IDENT '=' expr ';'
  if_stmt     → 'if' expr '{' statement* '}' ('else' '{' statement* '}')?
  while_stmt  → 'while' expr '{' statement* '}'
  print_stmt  → 'print' '(' expr ')' ';'
  expr        → or_expr
  or_expr     → and_expr ('or' and_expr)*
  and_expr    → not_expr ('and' not_expr)*
  not_expr    → 'not' not_expr | comparison
  comparison  → addition (('=='|'!='|'<'|'>'|'<='|'>=') addition)?
  addition    → multiplication (('+' | '-') multiplication)*
  multiplication → unary (('*' | '/' | '%') unary)*
  unary       → '-' unary | primary
  primary     → INT_LIT | FLOAT_LIT | BOOL_LIT | IDENT | '(' expr ')'
  type        → 'int' | 'float' | 'bool'
"""

from typing import List, Optional
from lexer import Lexer, Token, TT
from ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    """
    Recursive descent parser.
    Operator precedence is encoded via the grammar hierarchy.
    """

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos    = 0

    # ── Token Helpers ─────────────────────────────────────────────────────────
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek_type(self) -> TT:
        return self.current().type

    def advance(self) -> Token:
        tok = self.current()
        if tok.type != TT.EOF:
            self.pos += 1
        return tok

    def expect(self, tt: TT) -> Token:
        if self.current().type != tt:
            tok = self.current()
            raise ParseError(
                f"L{tok.line}:C{tok.col} — Expected {tt.name}, "
                f"got {tok.type.name} ({tok.value!r})"
            )
        return self.advance()

    def match(self, *types: TT) -> bool:
        return self.peek_type() in types

    # ── Program ───────────────────────────────────────────────────────────────
    def parse(self) -> Program:
        stmts = []
        while not self.match(TT.EOF):
            stmts.append(self.parse_statement())
        return Program(statements=stmts)

    # ── Statements ────────────────────────────────────────────────────────────
    def parse_statement(self) -> Node:
        tt = self.peek_type()

        if tt == TT.LET:
            return self.parse_var_decl()
        elif tt == TT.IF:
            return self.parse_if()
        elif tt == TT.WHILE:
            return self.parse_while()
        elif tt == TT.PRINT:
            return self.parse_print()
        elif tt == TT.IDENT:
            return self.parse_assignment()
        else:
            tok = self.current()
            raise ParseError(
                f"L{tok.line}:C{tok.col} — Unexpected token {tok.type.name} ({tok.value!r})"
            )

    def parse_var_decl(self) -> VarDecl:
        """let IDENT : type = expr ;"""
        self.expect(TT.LET)
        name_tok = self.expect(TT.IDENT)
        self.expect(TT.COLON)
        var_type = self.parse_type()
        self.expect(TT.ASSIGN)
        value = self.parse_expr()
        self.expect(TT.SEMI)
        return VarDecl(name=name_tok.value, var_type=var_type, value=value)

    def parse_type(self) -> str:
        tok = self.current()
        if self.match(TT.INT):
            self.advance(); return INT
        elif self.match(TT.FLOAT):
            self.advance(); return FLOAT
        elif self.match(TT.BOOL):
            self.advance(); return BOOL
        raise ParseError(f"L{tok.line}:C{tok.col} — Expected type (int/float/bool), got {tok.type.name}")

    def parse_assignment(self) -> Assignment:
        """IDENT = expr ;"""
        name_tok = self.expect(TT.IDENT)
        self.expect(TT.ASSIGN)
        value = self.parse_expr()
        self.expect(TT.SEMI)
        return Assignment(name=name_tok.value, value=value)

    def parse_if(self) -> IfStmt:
        """if expr { stmts } (else { stmts })?"""
        self.expect(TT.IF)
        cond = self.parse_expr()
        self.expect(TT.LBRACE)
        then_body = self.parse_block()
        self.expect(TT.RBRACE)

        else_body = None
        if self.match(TT.ELSE):
            self.advance()
            self.expect(TT.LBRACE)
            else_body = self.parse_block()
            self.expect(TT.RBRACE)

        return IfStmt(condition=cond, then_body=then_body, else_body=else_body)

    def parse_while(self) -> WhileStmt:
        """while expr { stmts }"""
        self.expect(TT.WHILE)
        cond = self.parse_expr()
        self.expect(TT.LBRACE)
        body = self.parse_block()
        self.expect(TT.RBRACE)
        return WhileStmt(condition=cond, body=body)

    def parse_print(self) -> PrintStmt:
        """print( expr ) ;"""
        self.expect(TT.PRINT)
        self.expect(TT.LPAREN)
        value = self.parse_expr()
        self.expect(TT.RPAREN)
        self.expect(TT.SEMI)
        return PrintStmt(value=value)

    def parse_block(self) -> List[Node]:
        stmts = []
        while not self.match(TT.RBRACE, TT.EOF):
            stmts.append(self.parse_statement())
        return stmts

    # ── Expressions (Precedence Climb) ────────────────────────────────────────
    def parse_expr(self) -> Node:
        return self.parse_or()

    def parse_or(self) -> Node:
        left = self.parse_and()
        while self.match(TT.OR):
            self.advance()
            right = self.parse_and()
            left = BinaryOp(op='or', left=left, right=right)
        return left

    def parse_and(self) -> Node:
        left = self.parse_not()
        while self.match(TT.AND):
            self.advance()
            right = self.parse_not()
            left = BinaryOp(op='and', left=left, right=right)
        return left

    def parse_not(self) -> Node:
        if self.match(TT.NOT):
            self.advance()
            operand = self.parse_not()
            return UnaryOp(op='not', operand=operand)
        return self.parse_comparison()

    def parse_comparison(self) -> Node:
        left = self.parse_addition()
        if self.match(TT.EQ, TT.NEQ, TT.LT, TT.GT, TT.LTE, TT.GTE):
            op = self.advance().value
            right = self.parse_addition()
            return BinaryOp(op=op, left=left, right=right)
        return left

    def parse_addition(self) -> Node:
        left = self.parse_multiplication()
        while self.match(TT.PLUS, TT.MINUS):
            op = self.advance().value
            right = self.parse_multiplication()
            left = BinaryOp(op=op, left=left, right=right)
        return left

    def parse_multiplication(self) -> Node:
        left = self.parse_unary()
        while self.match(TT.STAR, TT.SLASH, TT.PERCENT):
            op = self.advance().value
            right = self.parse_unary()
            left = BinaryOp(op=op, left=left, right=right)
        return left

    def parse_unary(self) -> Node:
        if self.match(TT.MINUS):
            op = self.advance().value
            operand = self.parse_unary()
            return UnaryOp(op=op, operand=operand)
        return self.parse_primary()

    def parse_primary(self) -> Node:
        tok = self.current()

        if tok.type == TT.INT_LIT:
            self.advance()
            return IntLiteral(value=tok.value)

        if tok.type == TT.FLOAT_LIT:
            self.advance()
            return FloatLiteral(value=tok.value)

        if tok.type == TT.BOOL_LIT:
            self.advance()
            return BoolLiteral(value=tok.value)

        if tok.type == TT.IDENT:
            self.advance()
            return Identifier(name=tok.value)

        if tok.type == TT.LPAREN:
            self.advance()
            expr = self.parse_expr()
            self.expect(TT.RPAREN)
            return expr

        raise ParseError(
            f"L{tok.line}:C{tok.col} — Unexpected token in expression: "
            f"{tok.type.name} ({tok.value!r})"
        )


# ── Convenience Function ──────────────────────────────────────────────────────
def parse_source(source: str) -> Program:
    tokens = Lexer(source).tokenize()
    return Parser(tokens).parse()
