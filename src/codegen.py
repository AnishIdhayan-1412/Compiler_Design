"""
codegen.py - LLVM IR Code Generator for MathLang
Phases 4–6 of the MathLang Compiler Pipeline
  Phase 4: Intermediate Code Generation  (Three-Address Code → LLVM IR)
  Phase 5: Code Optimization             (Constant folding, dead-code via LLVM passes)
  Phase 6: Code Generation               (Final LLVM IR → native via llc + clang)

Approach: alloca/load/store (memory model)
  Uses memory-based approach (no SSA phi nodes).
  Equivalent to clang -O0 output. Variables live in stack slots (alloca).
  This avoids phi-node complexity while producing valid LLVM IR.

Target: LLVM IR (text format, .ll file)
  Feed to: `llc output.ll -o output.s` then `clang output.s -o program`
  Or paste directly into: https://godbolt.org  (LLVM IR mode)
"""

from ast_nodes import *
from typing import List


class CodeGenError(Exception):
    pass


class LLVMCodeGen:
    """
    Walks the AST and emits LLVM IR text line by line.
    Uses a simple counter for unique temporaries and labels.
    """

    def __init__(self):
        self.lines: List[str]  = []
        self.tmp_cnt  = 0    # for %t0, %t1, ...
        self.lbl_cnt  = 0    # for unique label suffixes
        # symbol_table: name → llvm_ptr_name (alloca result)
        self.sym: dict = {}

    # ── Utility ───────────────────────────────────────────────────────────────
    def new_tmp(self) -> str:
        name = f"%t{self.tmp_cnt}"
        self.tmp_cnt += 1
        return name

    def new_label(self, prefix: str) -> str:
        lbl = f"{prefix}_{self.lbl_cnt}"
        self.lbl_cnt += 1
        return lbl

    def emit(self, line: str = ''):
        self.lines.append(line)

    def llvm_type(self, t: str) -> str:
        return {'int': 'i32', 'float': 'double', 'bool': 'i1'}[t]

    def ptr_type(self, t: str) -> str:
        return self.llvm_type(t) + '*'

    # ── Main Entry ────────────────────────────────────────────────────────────
    def generate(self, program: Program) -> str:
        # Module header
        self.emit('; ==============================================================')
        self.emit('; MathLang Compiler v1.0 — Generated LLVM IR')
        self.emit('; Source → Lexer → Parser → SemanticAnalyzer → LLVM IR')
        self.emit('; ==============================================================')
        self.emit()
        self.emit('target triple = "x86_64-pc-linux-gnu"')
        self.emit()

        # Format strings for printf
        self.emit('; Format strings')
        self.emit('@fmt_int   = private unnamed_addr constant [4 x i8] c"%d\\0A\\00", align 1')
        self.emit('@fmt_float = private unnamed_addr constant [10 x i8] c"%.6lf\\0A\\00", align 1')
        self.emit('@fmt_bool  = private unnamed_addr constant [4 x i8] c"%d\\0A\\00", align 1')
        self.emit()

        # External printf declaration
        self.emit('; External C library functions')
        self.emit('declare i32 @printf(i8* nocapture readonly, ...)')
        self.emit()

        # Main function
        self.emit('define i32 @main() {')
        self.emit('entry:')

        for stmt in program.statements:
            self.gen_stmt(stmt)

        self.emit('  ret i32 0')
        self.emit('}')

        return '\n'.join(self.lines)

    # ── Statements ────────────────────────────────────────────────────────────
    def gen_stmt(self, node: Node):
        if isinstance(node, VarDecl):
            self.gen_var_decl(node)
        elif isinstance(node, Assignment):
            self.gen_assignment(node)
        elif isinstance(node, IfStmt):
            self.gen_if(node)
        elif isinstance(node, WhileStmt):
            self.gen_while(node)
        elif isinstance(node, PrintStmt):
            self.gen_print(node)

    def gen_var_decl(self, node: VarDecl):
        ll_type = self.llvm_type(node.var_type)
        ptr = f"%{node.name}_ptr"
        self.sym[node.name] = (ptr, node.var_type)
        self.emit(f'  ; let {node.name}: {node.var_type}')
        self.emit(f'  {ptr} = alloca {ll_type}')

        val, val_type = self.gen_expr(node.value)

        # Implicit int→float promotion
        if node.var_type == FLOAT and val_type == INT:
            promoted = self.new_tmp()
            self.emit(f'  {promoted} = sitofp i32 {val} to double')
            val = promoted

        self.emit(f'  store {ll_type} {val}, {ll_type}* {ptr}')
        self.emit()

    def gen_assignment(self, node: Assignment):
        ptr, var_type = self.sym[node.name]
        ll_type = self.llvm_type(var_type)
        val, val_type = self.gen_expr(node.value)

        if var_type == FLOAT and val_type == INT:
            promoted = self.new_tmp()
            self.emit(f'  {promoted} = sitofp i32 {val} to double')
            val = promoted

        self.emit(f'  ; {node.name} = ...')
        self.emit(f'  store {ll_type} {val}, {ll_type}* {ptr}')
        self.emit()

    def gen_if(self, node: IfStmt):
        then_lbl = self.new_label('then')
        else_lbl = self.new_label('else')
        end_lbl  = self.new_label('if_end')

        cond_val, _ = self.gen_expr(node.condition)
        self.emit(f'  ; if statement')

        if node.else_body:
            self.emit(f'  br i1 {cond_val}, label %{then_lbl}, label %{else_lbl}')
        else:
            self.emit(f'  br i1 {cond_val}, label %{then_lbl}, label %{end_lbl}')

        # Then block
        self.emit(f'{then_lbl}:')
        for stmt in node.then_body:
            self.gen_stmt(stmt)
        self.emit(f'  br label %{end_lbl}')

        # Else block
        if node.else_body:
            self.emit(f'{else_lbl}:')
            for stmt in node.else_body:
                self.gen_stmt(stmt)
            self.emit(f'  br label %{end_lbl}')

        self.emit(f'{end_lbl}:')
        self.emit()

    def gen_while(self, node: WhileStmt):
        cond_lbl = self.new_label('while_cond')
        body_lbl = self.new_label('while_body')
        end_lbl  = self.new_label('while_end')

        self.emit(f'  ; while loop')
        self.emit(f'  br label %{cond_lbl}')

        # Condition block
        self.emit(f'{cond_lbl}:')
        cond_val, _ = self.gen_expr(node.condition)
        self.emit(f'  br i1 {cond_val}, label %{body_lbl}, label %{end_lbl}')

        # Body block
        self.emit(f'{body_lbl}:')
        for stmt in node.body:
            self.gen_stmt(stmt)
        self.emit(f'  br label %{cond_lbl}')

        self.emit(f'{end_lbl}:')
        self.emit()

    def gen_print(self, node: PrintStmt):
        val, val_type = self.gen_expr(node.value)
        self.emit(f'  ; print')

        if val_type == INT:
            fmt_ptr = self.new_tmp()
            self.emit(f'  {fmt_ptr} = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0')
            self.emit(f'  call i32 (i8*, ...) @printf(i8* {fmt_ptr}, i32 {val})')

        elif val_type == FLOAT:
            fmt_ptr = self.new_tmp()
            self.emit(f'  {fmt_ptr} = getelementptr [10 x i8], [10 x i8]* @fmt_float, i32 0, i32 0')
            self.emit(f'  call i32 (i8*, ...) @printf(i8* {fmt_ptr}, double {val})')

        elif val_type == BOOL:
            # Print bool as 0 or 1
            extended = self.new_tmp()
            self.emit(f'  {extended} = zext i1 {val} to i32')
            fmt_ptr = self.new_tmp()
            self.emit(f'  {fmt_ptr} = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0')
            self.emit(f'  call i32 (i8*, ...) @printf(i8* {fmt_ptr}, i32 {extended})')

        self.emit()

    # ── Expressions ───────────────────────────────────────────────────────────
    def gen_expr(self, node: Node):
        """Returns (llvm_value_string, type_string)."""

        if isinstance(node, IntLiteral):
            return str(node.value), INT

        if isinstance(node, FloatLiteral):
            # LLVM requires float literals in hex or decimal with decimal point
            return f"{node.value:.17e}", FLOAT

        if isinstance(node, BoolLiteral):
            return ('1' if node.value else '0'), BOOL

        if isinstance(node, Identifier):
            ptr, var_type = self.sym[node.name]
            ll_type = self.llvm_type(var_type)
            tmp = self.new_tmp()
            self.emit(f'  {tmp} = load {ll_type}, {ll_type}* {ptr}')
            return tmp, var_type

        if isinstance(node, UnaryOp):
            return self.gen_unary(node)

        if isinstance(node, BinaryOp):
            return self.gen_binary(node)

        raise CodeGenError(f"Unknown expression node: {type(node).__name__}")

    def gen_unary(self, node: UnaryOp):
        val, val_type = self.gen_expr(node.operand)
        tmp = self.new_tmp()

        if node.op == '-':
            if val_type == INT:
                self.emit(f'  {tmp} = sub i32 0, {val}')
            else:
                self.emit(f'  {tmp} = fneg double {val}')
            return tmp, val_type

        if node.op == 'not':
            self.emit(f'  {tmp} = xor i1 {val}, 1')
            return tmp, BOOL

    def gen_binary(self, node: BinaryOp):
        lt = node.left.inferred_type
        rt = node.right.inferred_type
        result_type = node.inferred_type

        lval, ltype = self.gen_expr(node.left)
        rval, rtype = self.gen_expr(node.right)

        # Promote int operands to float if result is float
        if result_type == FLOAT and ltype == INT:
            tmp = self.new_tmp()
            self.emit(f'  {tmp} = sitofp i32 {lval} to double')
            lval = tmp; ltype = FLOAT

        if result_type == FLOAT and rtype == INT:
            tmp = self.new_tmp()
            self.emit(f'  {tmp} = sitofp i32 {rval} to double')
            rval = tmp; rtype = FLOAT

        # Also promote for comparison between int and float
        if node.op in ('==','!=','<','>','<=','>='):
            if ltype == INT and rtype == FLOAT:
                tmp = self.new_tmp()
                self.emit(f'  {tmp} = sitofp i32 {lval} to double')
                lval = tmp; ltype = FLOAT
            if ltype == FLOAT and rtype == INT:
                tmp = self.new_tmp()
                self.emit(f'  {tmp} = sitofp i32 {rval} to double')
                rval = tmp; rtype = FLOAT

        tmp = self.new_tmp()
        op = node.op

        if ltype == INT:
            arith_map = {'+':'add',   '-':'sub',  '*':'mul', '/':'sdiv', '%':'srem'}
            cmp_map   = {'==':'eq',   '!=':'ne',  '<':'slt', '>':'sgt',
                         '<=':'sle',  '>=':'sge'}
            if op in arith_map:
                self.emit(f'  {tmp} = {arith_map[op]} i32 {lval}, {rval}')
                return tmp, INT
            if op in cmp_map:
                self.emit(f'  {tmp} = icmp {cmp_map[op]} i32 {lval}, {rval}')
                return tmp, BOOL

        if ltype == FLOAT:
            arith_map = {'+':'fadd', '-':'fsub', '*':'fmul', '/':'fdiv'}
            cmp_map   = {'==':'oeq', '!=':'one', '<':'olt', '>':'ogt',
                         '<=':'ole', '>=':'oge'}
            if op in arith_map:
                self.emit(f'  {tmp} = {arith_map[op]} double {lval}, {rval}')
                return tmp, FLOAT
            if op in cmp_map:
                self.emit(f'  {tmp} = fcmp {cmp_map[op]} double {lval}, {rval}')
                return tmp, BOOL

        if ltype == BOOL:
            if op == 'and':
                self.emit(f'  {tmp} = and i1 {lval}, {rval}')
                return tmp, BOOL
            if op == 'or':
                self.emit(f'  {tmp} = or i1 {lval}, {rval}')
                return tmp, BOOL
            if op in ('==', '!='):
                pred = 'eq' if op == '==' else 'ne'
                self.emit(f'  {tmp} = icmp {pred} i1 {lval}, {rval}')
                return tmp, BOOL

        raise CodeGenError(f"Cannot generate code for op '{op}' with type '{ltype}'")
