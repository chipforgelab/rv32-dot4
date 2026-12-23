// 参考模型: 独立编写的指令级解释器, 与 RTL 逐条比对
#pragma once
#include <cstdint>
#include <vector>
struct Commit{bool we;uint32_t rd,val;uint32_t waddr,wdata,wmask;bool halt,ill;int id;};
static const char*NAMES[]={"lui","auipc","jal","jalr","beq","bne","blt","bge","bltu","bgeu","lb","lh","lw","lbu","lhu","sb","sh","sw","addi","slti","sltiu","xori","ori","andi","slli","srli","srai","add","sub","sll","slt","sltu","xor","srl","sra","or","and","mul","mulh","mulhsu","mulhu","dot4"};
enum{N_INS=42};
struct Iss{
  uint32_t x[32]={},pc=0;std::vector<uint8_t>m;bool dot;
  Iss(size_t n,bool d):m(n),dot(d){}
  uint32_t rd32(uint32_t a){a&=(m.size()-1)&~3u;return m[a]|m[a+1]<<8|m[a+2]<<16|(uint32_t)m[a+3]<<24;}
  Commit step(){
    Commit c={};c.id=-1;uint32_t i=rd32(pc),npc=pc+4;int op=i&127,d=i>>7&31,f=i>>12&7,g=i>>25;
    uint32_t A=x[i>>15&31],B=x[i>>20&31];int32_t sa=A,sb=B,I=(int32_t)i>>20;uint32_t r=0;bool w=true;size_t M=m.size()-1;
    switch(op){
    case 0x37:r=i&~4095u;c.id=0;break;
    case 0x17:r=pc+(i&~4095u);c.id=1;break;
    case 0x6f:{int32_t o=((int32_t)i>>31)*(1<<20)+(i&0xff000)+((i>>20&1)<<11)+((i>>21&1023)<<1);r=npc;npc=pc+o;c.id=2;break;}
    case 0x67:if(f){c.ill=1;return c;}r=npc;npc=(A+I)&~1u;c.id=3;break;
    case 0x63:{w=false;int32_t o=((int32_t)i>>31)*4096+((i>>7&1)<<11)+((i>>25&63)<<5)+((i>>8&15)<<1);bool t;
      switch(f){case 0:t=A==B;c.id=4;break;case 1:t=A!=B;c.id=5;break;case 4:t=sa<sb;c.id=6;break;case 5:t=sa>=sb;c.id=7;break;case 6:t=A<B;c.id=8;break;case 7:t=A>=B;c.id=9;break;default:c.ill=1;return c;}
      if(t)npc=pc+o;break;}
    case 0x03:{uint32_t p=(A+I)&M;switch(f){case 0:r=(int8_t)m[p];c.id=10;break;case 1:r=(int16_t)(m[p]|m[p+1]<<8);c.id=11;break;case 2:r=rd32(p);c.id=12;break;case 4:r=m[p];c.id=13;break;case 5:r=m[p]|m[p+1]<<8;c.id=14;break;default:c.ill=1;return c;}break;}
    case 0x23:{w=false;if(f>2){c.ill=1;return c;}uint32_t ad=A+(((int32_t)i>>25)*32+d);int n=1<<f;c.id=15+f;c.waddr=ad;
      for(int k=0;k<n;k++){m[(ad+k)&M]=B>>8*k;uint32_t l=(ad+k)&3;c.wmask|=1u<<l;c.wdata|=(B>>8*k&255)<<8*l;}break;}
    case 0x13:{int s=I&31;switch(f){case 0:r=A+I;c.id=18;break;case 2:r=sa<I;c.id=19;break;case 3:r=A<(uint32_t)I;c.id=20;break;case 4:r=A^I;c.id=21;break;case 6:r=A|I;c.id=22;break;case 7:r=A&I;c.id=23;break;
      case 1:if(g){c.ill=1;return c;}r=A<<s;c.id=24;break;case 5:if(g==0){r=A>>s;c.id=25;}else if(g==32){r=sa>>s;c.id=26;}else{c.ill=1;return c;}}break;}
    case 0x33:{int s=B&31;
      if(g==0)switch(f){case 0:r=A+B;c.id=27;break;case 1:r=A<<s;c.id=29;break;case 2:r=sa<sb;c.id=30;break;case 3:r=A<B;c.id=31;break;case 4:r=A^B;c.id=32;break;case 5:r=A>>s;c.id=33;break;case 6:r=A|B;c.id=35;break;case 7:r=A&B;c.id=36;}
      else if(g==32&&f==0){r=A-B;c.id=28;}else if(g==32&&f==5){r=sa>>s;c.id=34;}
      else if(g==1&&f<4){c.id=37+f;r=f==0?A*B:f==1?(uint32_t)((int64_t)sa*sb>>32):f==2?(uint32_t)((int64_t)sa*(int64_t)(uint64_t)B>>32):(uint32_t)((uint64_t)A*B>>32);}
      else{c.ill=1;return c;}break;}
    case 0x0b:{if(!dot||f||g){c.ill=1;return c;}int32_t s=0;for(int k=0;k<4;k++)s+=(int)(int8_t)(A>>8*k)*(int)(int8_t)(B>>8*k);r=s;c.id=41;break;}
    case 0x0f:w=false;break;
    case 0x73:if(i==0x73||i==0x100073){c.halt=1;return c;}c.ill=1;return c;
    default:c.ill=1;return c;}
    if(w&&d){x[d]=r;c.we=1;c.rd=d;c.val=r;}pc=npc;return c;}
};
