// int8 手写数字推理。两版固件仅 dot() 的实现不同, 编译选项和循环展开方式完全一致 (-O3, 内层全展开)
#include <stdint.h>
extern const int8_t W1[32][64], W2[10][32];
extern const int32_t B1[32], B2[10], MULT;
#define INPUT  ((const int8_t*)0x8000)
#define SCORES ((volatile int32_t*)0x8040)
static inline int32_t dot(const int8_t*a,const int8_t*b,int n){
  int32_t s=0;
#ifdef USE_DOT
  const int32_t*x=(const int32_t*)a,*y=(const int32_t*)b;
#pragma clang loop unroll(full)
  for(int i=0;i<n/4;i++){int32_t r;
    __asm__(".insn r 0x0b,0,0,%0,%1,%2":"=r"(r):"r"(x[i]),"r"(y[i]));s+=r;}
#else
#pragma clang loop unroll(full)
  for(int i=0;i<n;i++)s+=a[i]*b[i];
#endif
  return s;
}
int main(void){
  int8_t h[32] __attribute__((aligned(4)));
  for(int i=0;i<32;i++){
    int32_t v=(int32_t)(((int64_t)(dot(W1[i],INPUT,64)+B1[i])*MULT)>>32);
    h[i]=v<0?0:v>127?127:v;
  }
  int best=0;int32_t bv=INT32_MIN;
  for(int i=0;i<10;i++){int32_t v=dot(W2[i],h,32)+B2[i];SCORES[i]=v;if(v>bv){bv=v;best=i;}}
  return best;
}
