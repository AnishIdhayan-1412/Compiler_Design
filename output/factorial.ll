; ==============================================================
; MathLang Compiler v1.0 — Generated LLVM IR
; Source → Lexer → Parser → SemanticAnalyzer → LLVM IR
; ==============================================================

target triple = "x86_64-pc-linux-gnu"

; Format strings
@fmt_int   = private unnamed_addr constant [4 x i8] c"%d\0A\00", align 1
@fmt_float = private unnamed_addr constant [10 x i8] c"%.6lf\0A\00", align 1
@fmt_bool  = private unnamed_addr constant [4 x i8] c"%d\0A\00", align 1

; External C library functions
declare i32 @printf(i8* nocapture readonly, ...)

define i32 @main() {
entry:
  ; let n: int
  %n_ptr = alloca i32
  store i32 10, i32* %n_ptr

  ; let result: int
  %result_ptr = alloca i32
  store i32 1, i32* %result_ptr

  ; let i: int
  %i_ptr = alloca i32
  store i32 1, i32* %i_ptr

  ; while loop
  br label %while_cond_0
while_cond_0:
  %t0 = load i32, i32* %i_ptr
  %t1 = load i32, i32* %n_ptr
  %t2 = icmp sle i32 %t0, %t1
  br i1 %t2, label %while_body_1, label %while_end_2
while_body_1:
  %t3 = load i32, i32* %result_ptr
  %t4 = load i32, i32* %i_ptr
  %t5 = mul i32 %t3, %t4
  ; result = ...
  store i32 %t5, i32* %result_ptr

  %t6 = load i32, i32* %i_ptr
  %t7 = add i32 %t6, 1
  ; i = ...
  store i32 %t7, i32* %i_ptr

  br label %while_cond_0
while_end_2:

  %t8 = load i32, i32* %result_ptr
  ; print
  %t9 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t9, i32 %t8)

  %t10 = load i32, i32* %result_ptr
  %t11 = icmp eq i32 %t10, 3628800
  ; if statement
  br i1 %t11, label %then_3, label %else_4
then_3:
  ; print
  %t12 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t12, i32 1)

  br label %if_end_5
else_4:
  ; print
  %t13 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t13, i32 0)

  br label %if_end_5
if_end_5:

  ret i32 0
}