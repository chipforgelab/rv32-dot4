.section .init
.globl _start
_start: li sp,0xf000
        call main
        ecall
