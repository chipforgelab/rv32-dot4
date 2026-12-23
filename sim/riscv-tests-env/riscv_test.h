// 官方 riscv-tests 的最小运行环境: 无 CSR, ecall 停机, a0=0 通过, 否则为失败用例号
#pragma once
#define RVTEST_RV32U
#define RVTEST_RV64U
#define TESTNUM gp
#define RVTEST_CODE_BEGIN .section .text.init; .globl _start; _start: li gp,0;
#define RVTEST_CODE_END ecall;
#define RVTEST_PASS li a0,0; ecall;
#define RVTEST_FAIL mv a0,gp; ecall;
#define RVTEST_DATA_BEGIN .align 4;
#define RVTEST_DATA_END
#define EXTRA_DATA
