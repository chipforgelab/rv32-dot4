"""训练 64-32-10 手写数字网络(UCI digits 8x8), 量化为 int8, 导出 C 权重和测试集。"""
import numpy as np, json
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
X,y=load_digits(return_X_y=True)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.3,random_state=0,stratify=y)
aug,lab=[Xtr],[ytr]                       # 仅对训练集做 ±1 像素平移
for ax,s in((2,1),(2,-1),(1,1),(1,-1)):
    aug.append(np.roll(Xtr.reshape(-1,8,8),s,ax).reshape(-1,64));lab.append(ytr)
m=MLPClassifier((32,),alpha=1e-2,max_iter=400,random_state=0).fit(np.vstack(aug)/16,np.hstack(lab))
W1,W2=[w.T for w in m.coefs_];b1,b2=m.intercepts_
s1=127/abs(W1).max();s2=127/abs(W2).max()
Q1=np.round(W1*s1).astype(int);Q2=np.round(W2*s2).astype(int)
# 输入整数 x=0..16 (真值*16); acc1 真值 = acc1/(16*s1)
hmax=np.percentile(np.maximum(Xtr/16@W1.T+b1,0),99.9)
sh=127/hmax; M=int(round(sh/(16*s1)*2**32))
B1=np.round(b1*16*s1).astype(int);B2=np.round(b2*sh*s2).astype(int)
assert M<2**31
def infer(X):
    a=X.astype(np.int64)@Q1.T+B1; h=np.clip((a*M)>>32,0,127); return h@Q2.T+B2
f=lambda a:','.join(map(str,np.ravel(a)))
open('fw/weights.c','w').write(f"""// 由 model/train.py 生成
#include <stdint.h>
const int8_t W1[32][64] __attribute__((aligned(4)))={{{f(Q1)}}};
const int8_t W2[10][32] __attribute__((aligned(4)))={{{f(Q2)}}};
const int32_t B1[32]={{{f(B1)}}}, B2[10]={{{f(B2)}}};
const int32_t MULT={M};
""")
Xte.astype(np.int8).tofile('model/test_x.bin')
p=infer(Xte).argmax(1)
json.dump(dict(y=yte.tolist(),py=p.tolist(),float_acc=m.score(Xte/16,yte),int8_acc=float((p==yte).mean()),x=Xte.astype(int).tolist()),open('model/test.json','w'))
print('float',m.score(Xte/16,yte),'int8',(p==yte).mean(),len(yte))
