ENTRY(_start)
SECTIONS
{
  . = 0;
  .text : { *(.init) *(.text .text.*) }
  .rodata ALIGN(4) : { *(.rodata .rodata.* .srodata .srodata.* .data .data.* .sdata .sdata.*) }
  ASSERT(. < 0x8000, "image too large")
  /DISCARD/ : { *(.comment) *(.riscv.attributes) *(.eh_frame) }
}
