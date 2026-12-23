"""跑 540 张测试图, 汇总周期数与准确率, 写入 results/perf.json。"""
import json,statistics as S,subprocess as sp
t=json.load(open('model/test.json'));r={}
for k in('base','dot'):
    o=sp.run([f'build/{k}/tb','run',f'fw/{k}.bin','model/test_x.bin'],capture_output=True,text=True).stdout
    L=[l.split() for l in o.splitlines()];assert len(L)==540,o[-300:]
    p=[int(a) for a,_ in L];c=[int(b) for _,b in L];assert p==t['py'],'与 Python 参考推理不一致'
    r[k]=dict(images=540,correct=sum(a==b for a,b in zip(p,t['y'])),cycles_mean=round(S.mean(c),1),cycles_min=min(c),cycles_max=max(c))
r['speedup']=round(r['base']['cycles_mean']/r['dot']['cycles_mean'],2)
json.dump(r,open('results/perf.json','w'),indent=1);print(json.dumps(r,indent=1))
