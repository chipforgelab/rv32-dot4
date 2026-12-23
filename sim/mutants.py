"""变异测试: 故意往 RTL 注入错误, 看随机验证能否抓到。"""
import subprocess as sp,os,re,sys,verilator
V=os.path.dirname(verilator.__file__)+'/bin/verilator'; src=open('rtl/rv32_core.v').read()
M=[("sltu 误用有符号比较","{31'b0, a < y}","{31'b0, $signed(a) < $signed(y)}"),("sra 误为逻辑右移","f7[5] ? $unsigned($signed(a) >>> sh)","f7[5] ? a >> sh"),
("dot4 第 4 路按无符号处理","$signed(a[31:24]) * $signed(b[31:24])","$signed({8'b0,a[31:24]}) * $signed(b[31:24])"),("dot4 累加位宽少 2 位","{{14{s[17]}}, s}","{{16{s[15]}}, s[15:0]}"),
("mulhsu 第二操作数误为有符号","(f3[1]==1'b0) & b[31]","(f3!=3'b011) & b[31]"),("lbu 误做符号扩展","{24{ld[7]  & ~f3[2]}}","{24{ld[7]}}"),
("sh 字节使能错误","4'b0011 << bo","4'b0011"),("jalr 未清零最低位","{jalr_t[31:1],1'b0}","jalr_t"),
("bge 相等时不跳转",": $signed(a) < $signed(b);",": $signed(a) <= $signed(b);"),("x0 可被写入","!rst && wb_rd!=0 &&","!rst &&")]
k=0
for i,(n,a,b) in enumerate(M):
    assert src.count(a)==1,(n,src.count(a)); d=f'build/mut{i}';os.makedirs(d,exist_ok=True);open(d+'/rv32_core.v','w').write(src.replace(a,b))
    r=sp.run([V,'--cc','--exe','--build','-Wno-fatal','-Wno-lint','-CFLAGS','-O1 -std=c++17','--Mdir',d+'/o','-o','tb',d+'/rv32_core.v',os.path.abspath('sim/tb.cpp')],capture_output=True,text=True)
    assert r.returncode==0,r.stderr[-800:]
    o=sp.run([d+'/o/tb','rand','5000','1'],capture_output=True,text=True).stdout; c='FAIL' in o;k+=c
    print('抓到' if c else '漏掉',n,(re.search(r'FAIL.*',o) or [''])[0],flush=True)
print(f'TOTAL {k}/{len(M)}')
