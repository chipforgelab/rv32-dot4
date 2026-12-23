"""生成 docs/index.html (英文) 与 docs/zh.html (中文)。"""
def fig(l):
    o=[];T=lambda x,y,s,a='middle',z=15:o.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}">{s}</text>')
    L=lambda d,e='':o.append(f'<path d="{d}" class="l"{e}/>');B=lambda x,y,w,h:o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="b"/>')
    M=' marker-end="url(#a)"'
    for y,n in((16,'rs1'),(76,'rs2')):T(44,y+22,n,'end')
    for i,r in enumerate(('31:24','23:16','15:8','7:0')):
        x=60+i*140;c=x+56
        for y in(16,76):B(x,y,112,34);T(c,y+22,r)
        L(f'M{x+112} 33H{x+126}V162H{c+21}',M);L(f'M{c} 110V141',M)
        o.append(f'<circle cx="{c}" cy="162" r="19" class="b"/>');T(c,168,'×','middle',19);L(f'M{c} 181V221',M);T(c+8,206,'16','start',13)
    B(60,223,532,36);T(326,246,l[0]);L('M326 259V297',M);T(334,283,'18','start',13)
    B(60,299,532,36);T(326,322,l[1]);T(44,322,'rd','end')
    return f'<svg viewBox="0 0 612 346" role="img" aria-label="{l[2]}"><defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z"/></marker></defs>{"".join(o)}</svg>'
CSS='''
:root{color-scheme:light dark;--bg:light-dark(#fff,#16181b);--ink:light-dark(#1c1c1c,#e6e6e4);--soft:light-dark(#595959,#a9adb2);--rule:light-dark(#c4c4c4,#44484e);--link:light-dark(#00427a,#8dbdea);--code:light-dark(#f5f5f5,#202327)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Arial,Helvetica,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
.w{max-width:1040px;margin:auto;padding-inline:20px}a{color:var(--link)}p{margin:0 0 14px;max-width:44em}
header{border-bottom:1px solid var(--rule)}header .w{display:flex;flex-wrap:wrap;gap:4px 24px;align-items:center;padding-block:14px}
header strong{font-size:18px;margin-right:auto}header a{padding-block:8px;text-decoration:none}header a:hover{text-decoration:underline}
h1{font-size:clamp(26px,3.6vw,32px);line-height:1.25;margin:40px 0 6px;font-weight:700}.sub{max-width:none;color:var(--soft);margin-bottom:32px}
section{display:grid;grid-template-columns:200px minmax(0,1fr);gap:8px 32px;padding-block:28px;border-top:1px solid var(--rule)}
h2{font-size:18px;line-height:1.4;margin:0}
table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{padding:7px 10px 7px 0;text-align:left;border-bottom:1px solid var(--rule);vertical-align:top}thead th{border-bottom:1px solid var(--ink)}table{border-top:1px solid var(--ink)}
.n th+th,.n td{text-align:right}.n th:last-child,.n td:last-child{padding-right:0}.n tbody th,.v tbody th{font-weight:400}
.enc td,.enc th{text-align:center;border:1px solid var(--rule);padding:7px 6px}.enc th{font-weight:400;color:var(--soft);font-size:13px}
.cap{font-size:14px;color:var(--soft);margin:20px 0 8px}.after{margin:10px 0 0;font-size:14px;color:var(--soft)}
.scroll,pre{overflow-x:auto}pre{margin:0 0 14px;padding:12px 14px;background:var(--code);border:1px solid var(--rule);font:14px/1.55 Consolas,Menlo,monospace}
.scroll svg{display:block;width:100%;min-width:450px;max-width:640px;fill:var(--ink);font-family:inherit}.l{fill:none;stroke:var(--ink)}.b{fill:var(--bg);stroke:var(--ink)}
ul{margin:0;padding-left:1.2em;max-width:44em}li{margin-bottom:6px}
footer{border-top:1px solid var(--rule);margin-top:12px;color:var(--soft);font-size:14px}footer .w{padding-block:20px 36px}
@media(max-width:720px){section{grid-template-columns:minmax(0,1fr)}}@media(max-width:480px){.n table{font-size:13px}}
'''
def rows(r):return ''.join('<tr><th scope="row">'+a[0]+'</th>'+''.join(f'<td>{x}</td>' for x in a[1:])+'</tr>' for a in r)
def page(t):
    enc='<div class="scroll"><table class="enc"><tr>'+''.join(f'<th>{x}</th>' for x in('31–25','24–20','19–15','14–12','11–7','6–0'))+'</tr><tr>'+''.join(f'<td>{x}</td>' for x in('0000000','rs2','rs1','000','rd','0001011'))+'</tr></table></div>'
    sec=lambda i,h,b:f'<section id="{i}"><h2>{h}</h2><div>{b}</div></section>\n'
    P=lambda *a:''.join(f'<p>{x}</p>' for x in a);U=lambda a:'<ul>'+''.join(f'<li>{x}</li>' for x in a)+'</ul>'
    perf=f'<div class="n"><table><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in t['ph'])+f'</tr></thead><tbody>{rows(t["pr"])}</tbody></table></div>'
    code='<pre>'+t['c1']+'\nlb   t0, 0(a0)\nlb   t1, 0(a1)\nmul  t0, t0, t1\nadd  s0, s0, t0\n\n'+t['c2']+'\nlw   t0, 0(a0)\nlw   t1, 0(a1)\ndot4 t0, t0, t1\nadd  s0, s0, t0</pre>'
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<link rel="canonical" href="https://chipforgelab.dev/{t['path']}">
<link rel="alternate" hreflang="en" href="https://chipforgelab.dev/"><link rel="alternate" hreflang="zh-CN" href="https://chipforgelab.dev/zh.html">
<meta property="og:type" content="website"><meta property="og:site_name" content="ChipForge Lab"><meta property="og:title" content="{t['h1']}"><meta property="og:description" content="{t['desc']}"><meta property="og:url" content="https://chipforgelab.dev/{t['path']}">
<style>{CSS}</style></head><body>
<header><div class="w"><strong>ChipForge Lab</strong><a href="#performance">{t['s'][2]}</a><a href="#verification">{t['s'][3]}</a><a href="#status">{t['s'][4]}</a><a href="{t['other'][0]}" lang="{t['other'][2]}">{t['other'][1]}</a></div></header>
<main class="w"><h1>{t['h1']}</h1><p class="sub">{t['sub']}</p>
'''+sec('overview',t['s'][0],P(*t['ov']))+sec('instruction',t['s'][1],P(*t['ins'])+f'<p class="cap">{t["cap"][0]}</p>'+enc+f'<p class="cap">{t["cap"][1]}</p><div class="scroll">'+fig(t['fig'])+f'</div><p class="cap">{t["cap"][2]}</p>'+code)+sec('performance',t['s'][2],P(t['pi'])+f'<p class="cap">{t["cap"][3]}</p>'+perf+''.join(f'<p class="after">{x}</p>' for x in t['pn']))+sec('verification',t['s'][3],f'<p class="cap" style="margin-top:0">{t["cap"][4]}</p><table class="v"><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in t['vh'])+f'</tr></thead><tbody>{rows(t["vr"])}</tbody></table>')+sec('status',t['s'][4],P(t['st'])+U(t['li']))+f'''</main>
<footer><div class="w"><p>{t['src']}<a href="https://github.com/chipforgelab/rv32-dot4">github.com/chipforgelab/rv32-dot4</a><br>{t['contact']}<a href="mailto:terry.wei@chipforgelab.dev">terry.wei@chipforgelab.dev</a></p>{t['foot']}</div></footer>
</body></html>
'''
EN=dict(lang='en',path='',title='RV32-dot4 processor core',other=('zh.html','中文','zh-CN'),
search='Technical page for a prototype RV32 processor core with a custom int8 dot-product instruction, dot4. Gives the instruction encoding, datapath figure, cycle, area and timing tables, verification results and limitations. Plain datasheet style, black on white.',
desc='A prototype RV32I processor core with a custom int8 dot-product instruction: definition, measured results, verification and limitations.',
h1='RV32-dot4: a RISC-V core with an int8 dot-product instruction',sub='Technical summary, December 2026. Prototype, evaluated in simulation and FPGA place-and-route.',
s=['Overview','Instruction','Performance','Verification','Status and limitations'],
ov=['RV32-dot4 is a single-cycle RV32I processor core with hardware multiplication and one custom instruction, <code>dot4</code>, which computes the dot product of two vectors of four signed 8-bit integers.',
'Running a quantized handwritten-digit classifier, the core needs 2,817 cycles per image with <code>dot4</code> and 9,458 without it, a reduction by a factor of 3.36. Both versions give the same answer on every test image.'],
contact='Contact: ',src='Source code and test records: ',
ins=['<code>dot4 rd, rs1, rs2</code> multiplies the four byte pairs held in <code>rs1</code> and <code>rs2</code> and writes the sign-extended sum to <code>rd</code>. It uses the standard R-type format in the custom-0 opcode space, which RISC-V sets aside for vendor extensions, and needs no additional register file ports.'],
cap=['Table 1. Instruction encoding','Figure 1. dot4 datapath, with signal widths in bits','Listing 1. Inner loop before and after (schematic)','Table 2. Results with and without dot4','Table 3. Verification summary'],
fig=('Adder','Sum, sign-extended to 32 bits','dot4 datapath: four signed byte multipliers feeding an adder whose result is written to rd'),
c1='# RV32I + Zmmul: 16 instructions per four products (sequence repeated 4 times)',c2='# With dot4: 4 instructions per four products',
pi='The workload is a 64-32-10 fully connected network with int8 weights, run on 540 test images that were not used in training. Cycle counts cover the complete inference.',
ph=['Metric','RV32I + Zmmul','With dot4','Change'],
pr=[('Cycles per image (mean)','9,458','2,817','3.36× speedup'),('Classification accuracy','96.1%','96.1%','None'),('LUT4 cells, core only','1,883','2,395','+27%'),('18×18 multipliers','4','8','+4'),('Maximum frequency','45.8 MHz','45.8 MHz','None')],
pn=['Both builds use the same C source, compiler (Clang, -O3) and loop unrolling. The baseline includes a hardware multiplier. The compiler loads the input vector once and keeps part of it in registers, so the measured baseline is slightly below the four instructions per product shown in Listing 1.','Area and frequency are for a Lattice ECP5-25F, speed grade 6, using Yosys and nextpnr. Frequency is the median of five placement seeds.'],
vh=['Method','Scope','Result'],
vr=[('Random instruction testing','7.4 million instructions compared one by one with a separately written reference model','No mismatches'),('RISC-V official tests','rv32ui, and the multiply tests of rv32um. The misaligned-access test was not run.','46 of 46 passed'),('Fault injection','Deliberate errors introduced into the RTL to check the random tests','10 of 10 detected')],
st='The core has been simulated at register-transfer level and placed and routed for FPGA. It has not been run on hardware or fabricated. The following should be considered when interpreting the results:',
li=['Cycle counts assume ideal single-cycle memory. Cache and bus latency in a complete system will change the speedup.','Results apply to one small network and should not be extrapolated to larger models.','Power has not been measured.','Interrupts, privilege modes, division and misaligned memory access are not implemented.'],
foot='© 2026 ChipForge Lab. Digit images: UCI Optical Recognition of Handwritten Digits (E. Alpaydin and C. Kaynak), CC BY 4.0.')
ZH=dict(lang='zh-CN',path='zh.html',title='RV32-dot4 处理器核',other=('index.html','English','en'),
search='RV32 处理器原型及自定义 int8 点积指令 dot4 的中文技术说明页。列出指令编码、数据通路图、周期与面积频率表、验证结果和限制。白底黑字的数据手册风格。',
desc='带自定义 int8 点积指令的 RV32I 处理器原型：指令定义、实测结果、验证情况与限制。',
h1='RV32-dot4：带 int8 点积指令的 RISC-V 处理器核',sub='技术概要，2026 年 12 月。原型阶段，已完成仿真和 FPGA 布局布线评估。',
s=['概述','指令定义','性能','验证','现状与限制'],
ov=['RV32-dot4 是一个单周期 RV32I 处理器核，带硬件乘法和一条自定义指令 <code>dot4</code>，用于计算两组 4 个有符号 8 位整数的点积。','运行量化后的手写数字分类网络时，使用 <code>dot4</code> 每张图需要 2,817 个周期，不使用时为 9,458 个，相差 3.36 倍。两个版本对每张测试图的识别结果都相同。'],
ins=['<code>dot4 rd, rs1, rs2</code> 将 <code>rs1</code> 与 <code>rs2</code> 中的 4 对字节分别相乘，求和后符号扩展写入 <code>rd</code>。指令采用标准 R 型格式，位于 RISC-V 为厂商扩展预留的 custom-0 编码空间，不需要增加寄存器堆端口。'],
contact='联系方式：',src='源码与测试记录：',
cap=['表 1　指令编码','图 1　dot4 数据通路（数字为信号位宽）','代码 1　内层循环对比（示意）','表 2　有无 dot4 的结果对比','表 3　验证汇总'],
fig=('加法器','求和结果，符号扩展至 32 位','dot4 数据通路：四个有符号字节乘法器接加法器，结果写入 rd'),
c1='# RV32I + Zmmul：每 4 次乘加 16 条指令（以下序列重复 4 次）',c2='# 使用 dot4：每 4 次乘加 4 条指令',
pi='测试程序为 64-32-10 全连接网络，权重为 int8，使用 540 张未参与训练的测试图。周期数包含完整推理过程。',
ph=['指标','RV32I + Zmmul','使用 dot4','变化'],
pr=[('每张图周期数（平均）','9,458','2,817','加速 3.36 倍'),('分类准确率','96.1%','96.1%','无'),('LUT4（仅处理器核）','1,883','2,395','+27%'),('18×18 乘法器','4','8','+4'),('最高频率','45.8 MHz','45.8 MHz','无')],
pn=['两个版本使用相同的 C 源码、编译器（Clang，-O3）和循环展开方式，基线带有硬件乘法器。编译器只加载一次输入向量，并将其中一部分保留在寄存器中，因此基线实测周期略少于代码 1 所示的每次乘加 4 条指令。','面积和频率基于 Lattice ECP5-25F（速度等级 6），工具为 Yosys 和 nextpnr，频率取 5 个布局种子的中位数。'],
vh=['方法','范围','结果'],vr=[('随机指令测试','743 万条指令，与单独编写的参考模型逐条比对','无差异'),('RISC-V 官方测试','rv32ui 全部及 rv32um 乘法部分，未运行非对齐访问测试','46 项全部通过'),('故障注入','在 RTL 中人为引入错误，检验随机测试的有效性','10 个全部检出')],
st='该处理器核已完成 RTL 仿真和 FPGA 布局布线，尚未在硬件上运行，也未流片。解读上述结果时请注意：',
li=['周期数基于理想的单周期存储器，实际系统的缓存和总线延迟会改变加速比。','结果仅针对一个小型网络，不宜外推到更大的模型。','尚未测量功耗。','未实现中断、特权级、除法和非对齐访问。'],
foot='© 2026 ChipForge Lab。手写数字图像来自 UCI Optical Recognition of Handwritten Digits（E. Alpaydin、C. Kaynak），CC BY 4.0。')
ZH['vr'][1]=('RISC-V 官方测试','rv32ui 及 rv32um 的乘法部分，未运行非对齐访问测试','46 项全部通过')
open('docs/index.html','w').write(page(EN));open('docs/zh.html','w').write(page(ZH))
