#!/bin/bash
# 用法: sim/riscv_tests.sh <riscv-tests 目录>
T=$1/isa; mkdir -p build/rt; ok=0; bad=0
echo 'SECTIONS { . = 0; .text : { *(.text.init) *(.text .text.*) } .data ALIGN(4096) : { *(.data .data.*) } }' > build/rt/l.ld
L=$(ls $T/rv32ui/*.S | grep -v ma_data; ls $T/rv32um/mul*.S)
for f in $L; do n=$(basename $f .S); d=$(basename $(dirname $f))
 clang --target=riscv32-unknown-elf -march=rv32i_zmmul_zifencei -mabi=ilp32 -nostdlib -fuse-ld=lld -Isim/riscv-tests-env -I$T/macros/scalar -T build/rt/l.ld -o build/rt/$n.elf $f || { echo "BUILD $d/$n"; bad=$((bad+1)); continue; }
 llvm-objcopy -O binary build/rt/$n.elf build/rt/$n.bin
 r=$(build/dot/tb run build/rt/$n.bin); if [[ $r == "0 "* ]]; then ok=$((ok+1)); echo "PASS $d/$n"; else bad=$((bad+1)); echo "FAIL $d/$n: $r"; fi
done; echo "TOTAL pass=$ok fail=$bad"
