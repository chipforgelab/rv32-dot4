VBIN := $(shell python3 -c "import verilator,os;print(os.path.dirname(verilator.__file__))")
V ?= $(shell which verilator || ls $(VBIN)/bin/verilator)
CC := clang --target=riscv32-unknown-elf -march=rv32i_zmmul -mabi=ilp32 -O3 -ffreestanding -nostdlib -fno-builtin -fuse-ld=lld
VF := --cc --exe --build -Wall -Wno-fatal -Wno-WIDTHEXPAND -Wno-UNUSEDSIGNAL -Wno-DECLFILENAME -CFLAGS "-O2 -std=c++17"
all: fw sim
sim: build/dot/tb build/base/tb
build/dot/tb: rtl/rv32_core.v sim/tb.cpp sim/iss.h
	mkdir -p build/dot
	$(V) $(VF) -GDOT=1 --Mdir build/dot -o tb rtl/rv32_core.v sim/tb.cpp
build/base/tb: rtl/rv32_core.v sim/tb.cpp sim/iss.h
	mkdir -p build/base
	$(V) $(VF) -GDOT=0 -CFLAGS -DHASDOT=0 --Mdir build/base -o tb rtl/rv32_core.v sim/tb.cpp
fw: fw/base.bin fw/dot.bin
fw/%.elf: fw/start.S fw/nn.c fw/weights.c fw/link.ld
	$(CC) $(if $(filter dot,$*),-DUSE_DOT) -T fw/link.ld -o $@ fw/start.S fw/nn.c fw/weights.c
fw/%.bin: fw/%.elf
	llvm-objcopy -O binary $< $@
bench: all
	python3 scripts/bench.py
rand: sim
	build/dot/tb rand 20000 1
clean:
	rm -rf build fw/*.elf fw/*.bin
.PRECIOUS: fw/%.elf
