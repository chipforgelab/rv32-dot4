// 单周期 RV32I + Zmmul 处理器核，可选自定义指令 dot4
//   dot4 rd, rs1, rs2 : rd = sum_{i=0..3} int8(rs1[i]) * int8(rs2[i])
//   编码: R-type, opcode=0001011 (custom-0), funct3=000, funct7=0000000
// 原型限制: 无 CSR/中断/特权级, 不支持非对齐访问, ECALL/EBREAK 作为停机信号
module rv32_core #(parameter DOT = 1) (
  input             clk, rst,
  output     [31:0] imem_addr,
  input      [31:0] imem_rdata,
  output     [31:0] dmem_addr,
  output     [31:0] dmem_wdata,
  output     [3:0]  dmem_wstrb,
  input      [31:0] dmem_rdata,
  output            halt, illegal,
  // 提交端口, 供验证环境逐条比对
  output            wb_en,
  output     [4:0]  wb_rd,
  output     [31:0] wb_data
);
  reg  [31:0] pc;
  reg  [31:0] rf [0:31];
  wire [31:0] ir = imem_rdata;
  assign imem_addr = pc;

  // ---------- 译码 ----------
  wire [6:0] op = ir[6:0];
  wire [2:0] f3 = ir[14:12];
  wire [6:0] f7 = ir[31:25];
  wire is_lui = op==7'h37, is_auipc = op==7'h17, is_jal = op==7'h6f;
  wire is_jalr   = op==7'h67 && f3==0;
  wire is_branch = op==7'h63 && f3[2:1]!=2'b01;
  wire is_load   = op==7'h03 && (f3[1:0]!=2'b11) && f3!=3'b110;
  wire is_store  = op==7'h23 && f3<3;
  wire is_imm    = op==7'h13 && (f3==3'b001 ? f7==0 : f3==3'b101 ? (f7==0||f7==7'h20) : 1'b1);
  wire is_reg    = op==7'h33 && (f7==0 || (f7==7'h20 && (f3==0||f3==3'b101)));
  wire is_mul    = op==7'h33 && f7==7'h01 && !f3[2];
  wire is_dot    = (DOT!=0) && op==7'h0b && f3==0 && f7==0;
  wire is_fence  = op==7'h0f;
  wire is_sys    = ir==32'h00000073 || ir==32'h00100073;
  assign halt    = is_sys;
  assign illegal = !(is_lui|is_auipc|is_jal|is_jalr|is_branch|is_load|is_store|
                     is_imm|is_reg|is_mul|is_dot|is_fence|is_sys);

  wire [31:0] imm_i = {{20{ir[31]}}, ir[31:20]};
  wire [31:0] imm_s = {{20{ir[31]}}, ir[31:25], ir[11:7]};
  wire [31:0] imm_b = {{20{ir[31]}}, ir[7], ir[30:25], ir[11:8], 1'b0};
  wire [31:0] imm_j = {{12{ir[31]}}, ir[19:12], ir[20], ir[30:21], 1'b0};
  wire [31:0] imm_u = {ir[31:12], 12'b0};

  // ---------- 寄存器读 ----------
  wire [31:0] a = ir[19:15]==0 ? 32'b0 : rf[ir[19:15]];
  wire [31:0] b = ir[24:20]==0 ? 32'b0 : rf[ir[24:20]];

  // ---------- ALU ----------
  wire [31:0] y   = is_imm ? imm_i : b;
  wire [4:0]  sh  = y[4:0];
  wire        sub = is_reg && f7[5];
  reg  [31:0] alu;
  always @* case (f3)
    3'b000: alu = sub ? a - y : a + y;
    3'b001: alu = a << sh;
    3'b010: alu = {31'b0, $signed(a) < $signed(y)};
    3'b011: alu = {31'b0, a < y};
    3'b100: alu = a ^ y;
    3'b101: alu = f7[5] ? $unsigned($signed(a) >>> sh) : a >> sh;
    3'b110: alu = a | y;
    default: alu = a & y;
  endcase

  // ---------- 32 位乘法 ----------
  wire signed [32:0] ma = {(f3!=3'b011) & a[31], a};      // mulhu: 无符号
  wire signed [32:0] mb = {(f3[1]==1'b0) & b[31], b};     // mulhsu/mulhu: b 无符号
  wire signed [65:0] mp = ma * mb;
  wire [31:0] mul = f3==0 ? mp[31:0] : mp[63:32];

  // ---------- dot4: 4 路 int8 乘加 ----------
  wire [31:0] dot;
  generate if (DOT) begin : g_dot
    wire signed [15:0] p0 = $signed(a[7:0])   * $signed(b[7:0]);
    wire signed [15:0] p1 = $signed(a[15:8])  * $signed(b[15:8]);
    wire signed [15:0] p2 = $signed(a[23:16]) * $signed(b[23:16]);
    wire signed [15:0] p3 = $signed(a[31:24]) * $signed(b[31:24]);
    wire signed [17:0] s  = p0 + p1 + p2 + p3;
    assign dot = {{14{s[17]}}, s};
  end else begin : g_nodot
    assign dot = 32'b0;
  end endgenerate

  // ---------- 分支 ----------
  wire lt = f3[1] ? a < b : $signed(a) < $signed(b);
  wire take = is_branch && ((f3[2] ? lt : a==b) ^ f3[0]);

  // ---------- 访存 ----------
  assign dmem_addr  = a + (is_store ? imm_s : imm_i);
  wire [1:0] bo = dmem_addr[1:0];
  assign dmem_wdata = f3[1:0]==0 ? {4{b[7:0]}} : f3[1:0]==1 ? {2{b[15:0]}} : b;
  assign dmem_wstrb = !is_store || rst ? 4'b0 :
                      f3[1:0]==0 ? 4'b0001 << bo : f3[1:0]==1 ? 4'b0011 << bo : 4'b1111;
  wire [31:0] ld = dmem_rdata >> {bo, 3'b0};
  wire [31:0] load = f3[1:0]==0 ? {{24{ld[7]  & ~f3[2]}}, ld[7:0]} :
                     f3[1:0]==1 ? {{16{ld[15] & ~f3[2]}}, ld[15:0]} : ld;

  // ---------- 写回与 PC ----------
  wire [31:0] pc4 = pc + 4;
  assign wb_rd   = ir[11:7];
  assign wb_en   = !rst && wb_rd!=0 && (is_lui|is_auipc|is_jal|is_jalr|is_load|is_imm|is_reg|is_mul|is_dot);
  assign wb_data = is_lui ? imm_u : is_auipc ? pc + imm_u : (is_jal|is_jalr) ? pc4 :
                   is_load ? load : is_mul ? mul : is_dot ? dot : alu;
  wire [31:0] jalr_t = a + imm_i;
  always @(posedge clk) begin
    if (rst) pc <= 0;
    else if (!halt && !illegal)
      pc <= is_jal ? pc + imm_j : is_jalr ? {jalr_t[31:1],1'b0} : take ? pc + imm_b : pc4;
    if (wb_en) rf[wb_rd] <= wb_data;
  end
endmodule
