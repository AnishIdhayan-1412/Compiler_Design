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
  ; let x: int
  %x_ptr = alloca i32
  store i32 42, i32* %x_ptr

  ; let pi: float
  %pi_ptr = alloca double
  store double 3.14158999999999988e+00, double* %pi_ptr

  ; let flag: bool
  %flag_ptr = alloca i1
  store i1 1, i1* %flag_ptr

  %t0 = load i32, i32* %x_ptr
  ; print
  %t1 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t1, i32 %t0)

  %t2 = load double, double* %pi_ptr
  ; print
  %t3 = getelementptr [10 x i8], [10 x i8]* @fmt_float, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t3, double %t2)

  %t4 = load i1, i1* %flag_ptr
  ; print
  %t5 = zext i1 %t4 to i32
  %t6 = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t6, i32 %t5)

  ret i32 0
}