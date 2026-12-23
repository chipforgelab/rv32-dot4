#!/bin/bash
# ECP5-25F, 每个配置跑 5 个布局种子, 取中位数
mkdir -p build/syn
for D in 0 1; do
 yowasp-yosys -q -p "read_verilog rtl/rv32_core.v synth/top.v; chparam -set DOT $D top; synth_ecp5 -abc9 -top top -json build/syn/t$D.json; tee -o build/syn/stat$D.txt stat" > build/syn/y$D.log 2>&1
 yowasp-yosys -q -p "read_verilog rtl/rv32_core.v; chparam -set DOT $D rv32_core; synth_ecp5 -abc9 -top rv32_core; tee -o build/syn/core$D.txt stat" >> build/syn/y$D.log 2>&1
 for s in 1 2 3 4 5; do yowasp-nextpnr-ecp5 --25k --package CABGA381 --speed 6 --json build/syn/t$D.json --seed $s --freq 60 --timing-allow-fail > build/syn/p$D.$s.log 2>&1; echo "DOT=$D seed=$s $(grep 'Max frequency' build/syn/p$D.$s.log | tail -1)"; done
done
