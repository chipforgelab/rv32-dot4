# RV32-dot4：带 int8 点积指令的 RISC-V 处理器原型

> **English:** A small RV32I + Zmmul core with one custom instruction, `dot4` (4-way int8 dot product). On an int8 digit-recognition MLP it cuts cycles by **3.36×** over a hardware-multiply baseline, for +27% LUT4 and no measurable Fmax loss on ECP5. RTL simulation and place-and-route only; not yet run on a board or taped out.

项目主页：<https://chipforgelab.dev>

![dot4 结构](docs/dot4.svg)

## 结果

| | RV32I + Zmmul | 加入 dot4 | 变化 |
|---|---:|---:|---:|
| 单张推理周期（540 张平均） | 9,458 | 2,817 | **快 3.36 倍** |
| 准确率 | 96.1% | 96.1% | 逐张一致 |
| LUT4（仅处理器核） | 1,883 | 2,395 | +27% |
| MULT18X18D | 4 | 8 | +4 |
| Fmax（ECP5-25F，速度等级 6，5 个种子中位数） | 45.8 MHz | 45.8 MHz | 基本不变 |

**测量口径**
- 两版固件使用同一份 C 代码、`clang -O3`，内层循环都完全展开，唯一差别是 `dot()` 的实现。
- 周期数包含整个推理过程，不只是点积循环。
- 编译器只加载一次输入向量，并将其中一部分保留在寄存器中，因此基线平均每次乘加略少于 4 条指令（2,368 次乘加，共 9,458 周期）。
- 单周期核配理想存储器，周期数等于指令数。真实系统的加速比会受存储延迟影响。

## 指令定义

`dot4 rd, rs1, rs2`：`rd = Σ int8(rs1[i]) × int8(rs2[i])`，i = 0..3

| funct7 | rs2 | rs1 | funct3 | rd | opcode |
|---|---|---|---|---|---|
| 0000000 | rs2 | rs1 | 000 | rd | 0001011（custom-0） |

C 中无需修改编译器：

```c
asm(".insn r 0x0b,0,0,%0,%1,%2" : "=r"(r) : "r"(a), "r"(b));
```

## 验证

- **随机差分**：20,000 个随机程序，7,436,668 条指令，与独立编写的参考模型（`sim/iss.h`）逐条比对，零差异。不含 dot4 的配置另跑 7,440,613 条。
- **官方测试**：[riscv-tests](https://github.com/riscv-software-src/riscv-tests) 的 rv32ui 和 rv32um 乘法部分 46/46 通过；`ma_data`（非对齐访问）不支持，未运行。使用自带的精简运行环境。
- **故障注入**：10 个人为错误全部被随机差分抓到。

原始记录在 [`results/`](results)。

## 复现

需要 Linux、`clang`、`lld`、`llvm`、`make`、`g++`、Python 3。

```bash
sudo apt install clang lld llvm make g++
pip install -r requirements.txt
make bench                      # 编译并测量推理周期
make rand                       # 随机差分验证
python3 sim/mutants.py          # 故障注入
synth/run.sh                    # 面积和频率，约 6 分钟
git clone https://github.com/riscv-software-src/riscv-tests ../riscv-tests
sim/riscv_tests.sh ../riscv-tests
```

## 目录

| 路径 | 内容 |
|---|---|
| `rtl/rv32_core.v` | 处理器核，参数 `DOT` 控制是否包含 dot4 |
| `sim/` | 测试平台、参考模型、故障注入、官方测试脚本 |
| `fw/` | 推理固件和量化权重 |
| `model/` | 训练与 int8 量化（64-32-10 全连接网络） |
| `synth/` | ECP5 综合与布局布线 |
| `docs/` | 展示网页，可直接用于 GitHub Pages |

## 限制

- 尚未上板或流片，功耗未测量。
- 无 CSR、中断、特权级；不支持除法和非对齐访问；`ecall`/`ebreak` 仅用作停机信号。
- 数据只针对这个小型网络，不能直接外推到更大的模型。
- int8 点积指令在业内已有成熟方案，本项目是一次完整链路的原型验证。

## 数据来源

手写数字来自 UCI *Optical Recognition of Handwritten Digits*（E. Alpaydin, C. Kaynak，CC BY 4.0），经 scikit-learn 提供；`model/test_x.bin` 和 `model/test.json` 为其子集。

## 许可证

代码采用 [Apache-2.0](LICENSE)。手写数字数据仍按 CC BY 4.0 授权。
