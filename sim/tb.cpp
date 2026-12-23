// tb run  <bin> [input.bin per-case=64B]  : 跑程序, 输出每次的 a0 和周期数
// tb rand <程序数> <seed>                  : 随机指令差分验证
#include "Vrv32_core.h"
#include "verilated.h"
#include "iss.h"
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <random>
#ifndef HASDOT
#define HASDOT 1
#endif
static const size_t MEM=65536;
struct Rtl{Vrv32_core t;std::vector<uint8_t>m=std::vector<uint8_t>(MEM);
  uint32_t w(uint32_t a){a&=(MEM-1)&~3u;uint32_t v;memcpy(&v,&m[a],4);return v;}
  void settle(){t.eval();t.imem_rdata=w(t.imem_addr);t.eval();t.dmem_rdata=w(t.dmem_addr);t.eval();}
  void edge(){uint32_t a=t.dmem_addr&(MEM-1)&~3u;for(int k=0;k<4;k++)if(t.dmem_wstrb>>k&1)m[a+k]=t.dmem_wdata>>8*k;t.clk=1;t.eval();t.clk=0;t.eval();}
  void reset(){t.rst=1;t.clk=0;settle();edge();t.rst=0;}
};
// 逐条比对一个程序. 返回 -1 出错, 否则为指令数(=周期数)
long lock(Rtl&r,Iss&s,long max,long*cov,bool quiet){
  r.reset();s.pc=0;
  for(long n=0;n<max;n++){r.settle();uint32_t pc=s.pc;Commit c=s.step();
    bool bad=r.t.imem_addr!=pc||r.t.halt!=c.halt||r.t.illegal!=c.ill||(!c.ill&&!c.halt&&(r.t.wb_en!=c.we||(c.we&&(r.t.wb_rd!=c.rd||r.t.wb_data!=c.val))||r.t.dmem_wstrb!=c.wmask));
    if(c.wmask)for(int k=0;k<4;k++)if(c.wmask>>k&1&&(uint8_t)(r.t.dmem_wdata>>8*k)!=(uint8_t)(c.wdata>>8*k))bad=1;
    if(c.wmask&&(r.t.dmem_addr>>2)!=(c.waddr>>2))bad=1;
    if(bad){if(!quiet)printf("MISMATCH pc=%08x ins=%08x rtl:%d x%d=%08x iss:%d x%d=%08x\n",pc,r.t.imem_rdata,r.t.wb_en,r.t.wb_rd,r.t.wb_data,c.we,c.rd,c.val);return -1;}
    if(c.halt)return n+1;
    if(c.ill){if(!quiet)printf("ILLEGAL pc=%08x\n",pc);return -2;}
    if(cov&&c.id>=0)cov[c.id]++;
    r.edge();}
  return -3;}
std::mt19937 g;uint32_t R(uint32_t n){return g()%n;}
uint32_t val(){static const uint32_t e[]={0,1,0xffffffff,0x80000000,0x7fffffff,0x80808080,0x7f7f7f7f,0xff,0x8000};return R(3)?g():e[R(9)];}
void gen(std::vector<uint8_t>&m){ // 代码在 0..0x3fff, 数据在 0x8000..; x31=数据基址
  uint32_t pc=0;auto put=[&](uint32_t i){memcpy(&m[pc],&i,4);pc+=4;};
  for(size_t i=0x8000;i<0x9000;i+=4){uint32_t v=val();memcpy(&m[i],&v,4);}
  put(0x00008fb7); // lui x31,8
  put(1000u<<20|30<<7|0x13); // x30=1000, jalr 基址
  for(int r=1;r<30;r++){put(R(1024)*4<<20|31<<15|2<<12|r<<7|3);} // lw
  const int N=400;uint32_t end=pc+4*N;
  while(pc<end){uint32_t d=R(30),a=R(32),b=R(32),f=R(8),k=R(100);
    if(k<25){uint32_t h=(f==0||f==5)&&R(2)?32:0;put(h<<25|b<<20|a<<15|f<<12|d<<7|0x33);}
    else if(k<37)put(1u<<25|b<<20|a<<15|(f&3)<<12|d<<7|0x33);
    else if(k<45&&HASDOT)put(b<<20|a<<15|d<<7|0x0b);
    else if(k<62){uint32_t im=R(4096);if(f==1)im&=31;if(f==5)im=(im&31)|(R(2)?1024:0);put(im<<20|a<<15|f<<12|d<<7|0x13);}
    else if(k<70){static const int L[]={0,1,2,4,5};f=L[R(5)];uint32_t o=R(2048)&~((1u<<(f&3))-1);put(o<<20|31<<15|f<<12|d<<7|3);}
    else if(k<78){f=R(3);uint32_t o=R(2048)&~((1u<<f)-1);put((o>>5)<<25|b<<20|31<<15|f<<12|(o&31)<<7|0x23);}
    else if(k<81)put((g()&~4095u)|d<<7|0x37);
    else if(k<84)put((g()&~4095u)|d<<7|0x17);
    else if(k<95){static const int L[]={0,1,4,5,6,7};f=L[R(6)];uint32_t o=4*(1+R(4));if(R(4)==0)b=a;put((o>>5&63)<<25|b<<20|a<<15|f<<12|(o&30)<<7|0x63);}
    else if(k<98){uint32_t o=4*(1+R(4));put(o<<20|d<<7|0x6f);}
    else{uint32_t t=pc+4*(2+R(4));put((t+R(2)-1000)<<20|30<<15|d<<7|0x67); /* 一半目标为奇地址, 检查最低位清零 */}
  }
  for(int i=0;i<8;i++)put(0x73);}
int main(int c,char**v){
  if(c>3&&!strcmp(v[1],"rand")){long P=atol(v[2]),tot=0,cov[N_INS]={};g.seed(atoi(v[3]));
    for(long p=0;p<P;p++){Rtl r;Iss s(MEM,HASDOT);std::vector<uint8_t>m(MEM);gen(m);r.m=s.m=m;long n=lock(r,s,5000,cov,false);
      if(n<0||r.m!=s.m){printf("FAIL program=%ld executed_before=%ld\n",p,tot);return 1;}tot+=n;}
    printf("PASS programs=%ld instructions=%ld\n",P,tot);for(int i=0;i<N_INS;i++)printf("%s=%ld ",NAMES[i],cov[i]);puts("");return 0;}
  std::ifstream f(v[2],std::ios::binary);std::vector<uint8_t>b((std::istreambuf_iterator<char>(f)),{});
  std::vector<uint8_t>in(64);if(c>3){std::ifstream q(v[3],std::ios::binary);in.assign((std::istreambuf_iterator<char>(q)),{});}
  for(size_t i=0;i+64<=in.size();i+=64){Rtl r;std::copy(b.begin(),b.end(),r.m.begin());if(c>3)std::copy(&in[i],&in[i]+64,&r.m[0x8000]);Iss s(MEM,HASDOT);s.m=r.m;
    long n=lock(r,s,2000000,0,false);if(n<0){printf("FAIL %ld\n",n);return 1;}printf("%d %ld\n",(int)s.x[10],n);}
  return 0;}
