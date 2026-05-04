"""
lexer.py - Lexical Analyzer (Tokenizer) for MathLang
Phase 1 of the MathLang Compiler Pipeline

Converts raw source text into a stream of tokens using
a hand-written DFA-style scanner.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import List


# ─── Token Types ──────────────────────────────────────────────────────────────
class TT(Enum):
    # Literals
    INT_LIT    = auto()
    FLOAT_LIT  = auto()
    BOOL_LIT   = auto()
    IDENT      = auto()

    # Keywords
    LET    = auto()
    INT    = auto()
    FLOAT  = auto()
    BOOL   = auto()
    IF     = auto()
    ELSE   = auto()
    WHILE  = auto()
    PRINT  = auto()
    TRUE   = auto()
    FALSE  = auto()
    AND    = auto()
    OR     = auto()
    NOT    = auto()

    # Arithmetic Operators
    PLUS   = auto()
    MINUS  = auto()
    STAR   = auto()
    SLASH  = auto()
    PERCENT= auto()

    # Comparison Operators
    EQ     = auto()   # ==
    NEQ    = auto()   # !=
    LT     = auto()   # <
    GT     = auto()   # >
    LTE    = auto()   # <=
    GTE    = auto()   # >=

    # Assignment
    ASSIGN = auto()   # =

    # Delimiters
    LBRACE = auto()   # {
    RBRACE = auto()   # }
    LPAREN = auto()   # (
    RPAREN = auto()   # )
    SEMI   = auto()   # ;
    COLON  = auto()   # :

    # Special
    EOF    = auto()


# ─── Keyword Map ──────────────────────────────────────────────────────────────
KEYWORDS = {
    'let'   : TT.LET,
    'int'   : TT.INT,
    'float' : TT.FLOAT,
    'bool'  : TT.BOOL,
    'if'    : TT.IF,
    'else'  : TT.ELSE,
    'while' : TT.WHILE,
    'print' : TT.PRINT,
    'true'  : TT.TRUE,
    'false' : TT.FALSE,
    'and'   : TT.AND,
    'or'    : TT.OR,
    'not'   : TT.NOT,
}


# ─── Token Dataclass ──────────────────────────────────────────────────────────
@dataclass
class Token:
    type: TT
    value: object   # str, int, float, or None
    line: int
    col: int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.col})"


# ─── Lexer ────────────────────────────────────────────────────────────────────
class LexerError(Exception):
    pass


class Lexer:
    """
    Hand-written tokenizer for MathLang.
    Scans left-to-right, producing one token per call to next_token().
    """

    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.col    = 1

    # ── Helpers ───────────────────────────────────────────────────────────────
    def peek(self, offset=0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else '\0'

    def advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def skip_whitespace_and_comments(self):
        while self.pos < len(self.source):
            ch = self.peek()
            if ch in ' \t\r\n':
                self.advance()
            elif ch == '/' and self.peek(1) == '/':
                # Line comment: skip until newline
                while self.pos < len(self.source) and self.peek() != '\n':
                    self.advance()
            else:
                break

    def make_token(self, tt: TT, value=None, line=None, col=None) -> Token:
        return Token(tt, value, line or self.line, col or self.col)

    # ── Number Scanner ────────────────────────────────────────────────────────
    def scan_number(self) -> Token:
        line, col = self.line, self.col
        num_str = ''
        is_float = False

        while self.peek().isdigit():
            num_str += self.advance()

        if self.peek() == '.' and self.peek(1).isdigit():
            is_float = True
            num_str += self.advance()  # consume '.'
            while self.peek().isdigit():
                num_str += self.advance()

        if is_float:
            return Token(TT.FLOAT_LIT, float(num_str), line, col)
        else:
            return Token(TT.INT_LIT, int(num_str), line, col)

    # ── Identifier / Keyword Scanner ──────────────────────────────────────────
    def scan_ident_or_keyword(self) -> Token:
        line, col = self.line, self.col
        ident = ''
        while self.peek().isalnum() or self.peek() == '_':
            ident += self.advance()

        tt = KEYWORDS.get(ident, TT.IDENT)

        if tt == TT.TRUE:
            return Token(TT.BOOL_LIT, True, line, col)
        if tt == TT.FALSE:
            return Token(TT.BOOL_LIT, False, line, col)

        return Token(tt, ident if tt == TT.IDENT else None, line, col)

    # ── Main Token Method ─────────────────────────────────────────────────────
    def next_token(self) -> Token:
        self.skip_whitespace_and_comments()

        if self.pos >= len(self.source):
            return Token(TT.EOF, None, self.line, self.col)

        line, col = self.line, self.col
        ch = self.peek()

        # Numbers
        if ch.isdigit():
            return self.scan_number()

        # Identifiers / Keywords
        if ch.isalpha() or ch == '_':
            return self.scan_ident_or_keyword()

        # Operators and delimiters
        self.advance()

        if ch == '+': return Token(TT.PLUS,    '+', line, col)
        if ch == '-': return Token(TT.MINUS,   '-', line, col)
        if ch == '*': return Token(TT.STAR,    '*', line, col)
        if ch == '/': return Token(TT.SLASH,   '/', line, col)
        if ch == '%': return Token(TT.PERCENT, '%', line, col)
        if ch == '{': return Token(TT.LBRACE,  '{', line, col)
        if ch == '}': return Token(TT.RBRACE,  '}', line, col)
        if ch == '(': return Token(TT.LPAREN,  '(', line, col)
        if ch == ')': return Token(TT.RPAREN,  ')', line, col)
        if ch == ';': return Token(TT.SEMI,    ';', line, col)
        if ch == ':': return Token(TT.COLON,   ':', line, col)

        if ch == '=':
            if self.peek() == '=':
                self.advance()
                return Token(TT.EQ,  '==', line, col)
            return Token(TT.ASSIGN, '=', line, col)

        if ch == '!':
            if self.peek() == '=':
                self.advance()
                return Token(TT.NEQ, '!=', line, col)
            raise LexerError(f"L{line}:C{col} — Unexpected character '!'")

        if ch == '<':
            if self.peek() == '=':
                self.advance()
                return Token(TT.LTE, '<=', line, col)
            return Token(TT.LT, '<', line, col)

        if ch == '>':
            if self.peek() == '=':
                self.advance()
                return Token(TT.GTE, '>=', line, col)
            return Token(TT.GT, '>', line, col)

        raise LexerError(f"L{line}:C{col} — Unknown character '{ch}'")

    # ── Tokenize Entire Source ────────────────────────────────────────────────
    def tokenize(self) -> List[Token]:
        tokens = []
        while True:
            tok = self.next_token()
            tokens.append(tok)
            if tok.type == TT.EOF:
                break
        return tokens
