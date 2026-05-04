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
  store i32 100, i32* %a_ptr

  ; let b: int
  %b_ptr = alloca i32
  store i32 37, i32* %b_ptr

  ; let x: float
  %x_ptr = alloca double
  store double 2.71828000000000003e+00, double* %x_ptr

  ; let flag: bool
  %flag_ptr = alloca i1
  store i1 0, i1* %flag_ptr

  ; let sum: int
  %sum_ptr = alloca i32
  %t0 = load i32, i32* %a_ptr
  %t1 = load i32, i32* %b_ptr
  %t2 = add i32 %t0, %t1
  store i32 %t2, i32* %sum_ptr

  ; let diff: int
  %diff_ptr = alloca i32
  %t3 = load i32, i32* %a_ptr
  %t4 = load i32, i32* %b_ptr
  %t5 = sub i32 %t3, %t4
  store i32 %t5, i32* %diff_ptr

  ; let prod: int
  %prod_ptr = alloca i32
  %t6 = load i32, i32* %a_ptr
  %t7 = load i32, i32* %b_ptr
  %t8 = mul i32 %t6, %t7
  store i32 %t8, i32* %prod_ptr

  ; let quot: int
  %quot_ptr = alloca i32
  %t9 = load i32, i32* %a_ptr
  %t10 = load i32, i32* %b_ptr
  %t11 = sdiv i32 %t9, %t10
  store i32 %t11, i32* %quot_ptr

  ; let rem: int
  %rem_ptr = alloca i32
  %t12 = load i32, i32* %a_ptr
  %t13 = load i32, i32* %b_ptr
  %t14 = srem i32 %t12, %t13
  store i32 %t14, i32* %rem_ptr

  %t15 = load i32, i32* %sum_ptr
  ; print
  %t16 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t16, i32 %t15)

  %t17 = load i32, i32* %diff_ptr
  ; print
  %t18 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t18, i32 %t17)

  %t19 = load i32, i32* %prod_ptr
  ; print
  %t20 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t20, i32 %t19)

  %t21 = load i32, i32* %quot_ptr
  ; print
  %t22 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t22, i32 %t21)

  %t23 = load i32, i32* %rem_ptr
  ; print
  %t24 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t24, i32 %t23)

  ; let area: float
  %area_ptr = alloca double
  %t25 = fmul double 3.14158999999999988e+00, 5.00000000000000000e+00
  %t26 = fmul double %t25, 5.00000000000000000e+00
  store double %t26, double* %area_ptr

  %t27 = load double, double* %area_ptr
  ; print
  %t28 = getelementptr [10 x i8], [10 x i8]* @fmt_float, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t28, double %t27)

  ; let is_big: bool
  %is_big_ptr = alloca i1
  %t29 = load i32, i32* %sum_ptr
  %t30 = icmp sgt i32 %t29, 100
  store i1 %t30, i1* %is_big_ptr

  ; let is_zero: bool
  %is_zero_ptr = alloca i1
  %t31 = load i32, i32* %rem_ptr
  %t32 = icmp eq i32 %t31, 0
  store i1 %t32, i1* %is_zero_ptr

  %t33 = load i1, i1* %is_big_ptr
  ; print
  %t34 = zext i1 %t33 to i32
  %t35 = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t35, i32 %t34)

  %t36 = load i1, i1* %is_zero_ptr
  ; print
  %t37 = zext i1 %t36 to i32
  %t38 = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t38, i32 %t37)

  %t39 = load i32, i32* %a_ptr
  %t40 = load i32, i32* %b_ptr
  %t41 = icmp sgt i32 %t39, %t40
  ; if statement
  br i1 %t41, label %then_0, label %else_1
then_0:
  %t42 = load i32, i32* %a_ptr
  ; print
  %t43 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t43, i32 %t42)

  br label %if_end_2
else_1:
  %t44 = load i32, i32* %b_ptr
  ; print
  %t45 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t45, i32 %t44)

  br label %if_end_2
if_end_2:

  %t46 = load i1, i1* %is_big_ptr
  ; if statement
  br i1 %t46, label %then_3, label %else_4
then_3:
  %t47 = load i32, i32* %rem_ptr
  %t48 = icmp sgt i32 %t47, 10
  ; if statement
  br i1 %t48, label %then_6, label %else_7
then_6:
  %t49 = load i32, i32* %rem_ptr
  ; print
  %t50 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t50, i32 %t49)

  br label %if_end_8
else_7:
  ; print
  %t51 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t51, i32 0)

  br label %if_end_8
if_end_8:

  br label %if_end_5
else_4:
  ; print
  %t52 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t52, i32 999)

  br label %if_end_5
if_end_5:

  ; let i: int
  %i_ptr = alloca i32
  store i32 1, i32* %i_ptr

  ; while loop
  br label %while_cond_9
while_cond_9:
  %t53 = load i32, i32* %i_ptr
  %t54 = icmp sle i32 %t53, 5
  br i1 %t54, label %while_body_10, label %while_end_11
while_body_10:
  ; let sq: int
  %sq_ptr = alloca i32
  %t55 = load i32, i32* %i_ptr
  %t56 = load i32, i32* %i_ptr
  %t57 = mul i32 %t55, %t56
  store i32 %t57, i32* %sq_ptr

  %t58 = load i32, i32* %sq_ptr
  ; print
  %t59 = getelementptr [4 x i8], [4 x i8]* @fmt_int, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t59, i32 %t58)

  %t60 = load i32, i32* %i_ptr
  %t61 = add i32 %t60, 1
  ; i = ...
  store i32 %t61, i32* %i_ptr

  br label %while_cond_9
while_end_11:

  ; let p: int
  %p_ptr = alloca i32
  store i32 7, i32* %p_ptr

  ; let q: int
  %q_ptr = alloca i32
  store i32 3, i32* %q_ptr

  ; let ok: bool
  %ok_ptr = alloca i1
  %t62 = load i32, i32* %p_ptr
  %t63 = icmp sgt i32 %t62, 5
  %t64 = load i32, i32* %q_ptr
  %t65 = icmp slt i32 %t64, 10
  %t66 = and i1 %t63, %t65
  store i1 %t66, i1* %ok_ptr

  %t67 = load i1, i1* %ok_ptr
  ; print
  %t68 = zext i1 %t67 to i32
  %t69 = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t69, i32 %t68)

  ; let either: bool
  %either_ptr = alloca i1
  %t70 = load i32, i32* %p_ptr
  %t71 = icmp slt i32 %t70, 0
  %t72 = load i32, i32* %q_ptr
  %t73 = icmp sgt i32 %t72, 0
  %t74 = or i1 %t71, %t73
  store i1 %t74, i1* %either_ptr

  %t75 = load i1, i1* %either_ptr
  ; print
  %t76 = zext i1 %t75 to i32
  %t77 = getelementptr [4 x i8], [4 x i8]* @fmt_bool, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %t77, i32 %t76)

  ret i32 0
}