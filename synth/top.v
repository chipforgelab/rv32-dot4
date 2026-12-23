// 综合评估外壳: 核的全部 IO 经寄存器, 再用移位链引出, 使时序只反映核内部的寄存器到寄存器路径
module top #(parameter DOT=1)(input clk,rst,si,output so);
  reg [63:0] in; reg r; wire [31:0] ia,da,dw,wd; wire [3:0] ws; wire h,il,we; wire [4:0] wr;
  always @(posedge clk) begin in<={in[62:0],si}; r<=rst; end
  rv32_core #(.DOT(DOT)) u(.clk(clk),.rst(r),.imem_addr(ia),.imem_rdata(in[31:0]),.dmem_addr(da),.dmem_wdata(dw),.dmem_wstrb(ws),.dmem_rdata(in[63:32]),.halt(h),.illegal(il),.wb_en(we),.wb_rd(wr),.wb_data(wd));
  reg [139:0] cap,sh; reg [7:0] n;
  always @(posedge clk) begin cap<={ia,da,dw,ws,h,il,we,wr,wd[30:0]}; n<=n+1; sh<= n==0?cap:{1'b0,sh[139:1]}; end
  assign so=sh[0]^wd_r; reg wd_r; always @(posedge clk) wd_r<=wd[31];
endmodule
