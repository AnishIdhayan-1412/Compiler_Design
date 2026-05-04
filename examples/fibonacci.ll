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
  ; let a: int
  %a_ptr = alloca i32
  store i32 0, i32* %a_ptr

  ; let b: int
  %b_ptr = alloca i32
  store i32 1, i32* %b_ptr

  ; let i: int
  %i_ptr = alloca i32
  store i32 0, i32* %i_ptr

  ; let temp: int
  %temp_ptr = alloca i32
  store i32 0, i32* %temp_ptr

  %t0 = load i32, i32* %a_ptr
  ; print
  %t1 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t1, i32 %t0)

  %t2 = load i32, i32* %b_ptr
  ; print
  %t3 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t3, i32 %t2)

  ; while loop
  br label %while_cond_0
while_cond_0:
  %t4 = load i32, i32* %i_ptr
  %t5 = icmp slt i32 %t4, 8
  br i1 %t5, label %while_body_1, label %while_end_2
while_body_1:
  %t6 = load i32, i32* %a_ptr
  %t7 = load i32, i32* %b_ptr
  %t8 = add i32 %t6, %t7
  ; temp = ...
  store i32 %t8, i32* %temp_ptr

  %t9 = load i32, i32* %b_ptr
  ; a = ...
  store i32 %t9, i32* %a_ptr

  %t10 = load i32, i32* %temp_ptr
  ; b = ...
  store i32 %t10, i32* %b_ptr

  %t11 = load i32, i32* %b_ptr
  ; print
  %t12 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t12, i32 %t11)

  %t13 = load i32, i32* %i_ptr
  %t14 = add i32 %t13, 1
  ; i = ...
  store i32 %t14, i32* %i_ptr

  br label %while_cond_0
while_end_2:

  ret i32 0
}