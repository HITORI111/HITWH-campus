"""Reduce whole frame intervals. Use total frames/time rather than averaging
a collection of FPS values. GPU/CPU figures are viewport profiler timings,
not process RSS or wall clocks. Run on a folder produced by --bench.
"""
from pathlib import Path
from collections import defaultdict
from math import ceil
import argparse,json
NAMES={'avenue':'学子路跟随','hill':'十四公寓上坡','crowded_market':'市集摊位','stage':'歌会夜景',
       'track':'运动会看台','wading':'日湖涉水游泳','swans':'天鹅湖反射','aerial':'高空俯视','snow_night':'雪夜路口',
       'all':'全程','legacy':'学子路固定四段'}
def reduce_intervals(group):
    us=sorted(int(t) for rec in group for t in rec['us'])
    times=lambda frac:round(us[ceil(frac*len(us))-1]/1e3,3)
    result=dict(n=len(us),fps=round(1e6*len(us)/sum(us),2),median=times(.5),p95=times(.95),p99=times(.99),
        peak=times(1.),over25=sum(t>25000 for t in us),over33=sum(t>100000/3 for t in us),
        memory=round(max(r['memory'] for r in group)/1048576,2))
    if 'gpu'in group[0]:
        for k in ['cpu','gpu']:
            v=[max(0,x) for r in group for x in r[k]]
            result[k]=round(sum(v)/len(v),3)
        result['focused']=sum(r['foreground']for r in group)
        result['draws']=round(sum(r['draws']for r in group)/len(group))
        result['triangles']=round(sum(r['triangles']for r in group)/len(group))
        result['video']=round(max(r['video']for r in group)/1048576,2)
    return result
def aggregate(s,strict=False):
    frame_file=s if s.is_file() else s/'circuit.json' if (s/'circuit.json').exists() else s/'timing.json'
    records=json.loads(frame_file.read_text())
    modern='scene' in records[0]
    count=216 if modern else 720
    if strict:
        assert len(records)==(36 if modern else 4)
        assert len({tuple(r['res'])for r in records})==1
        for j,row in enumerate(records):
            assert int(row['high'])==[0,1,1,0][j//(9 if modern else 1)]
            assert len(row['us'])==count and all(0<t<10000000 for t in row['us'])
            assert abs(row['fps']-1.e6*count/sum(row['us']))<.02
            if modern:
                assert row['cap']==60 and row['settle']>=30 and row['frames']==count
                assert len(row['gpu'])==len(row['cpu'])==count
                assert row['people']>=0 and row['pass']==j//9+1
    collected=defaultdict(list)
    for item in records:
        high='full' if item['high'] else 'light'
        collected[high,item.get('scene','legacy')].append(item)
        if modern:collected[high,'all'].append(item)
    groups=[]
    for (high,key),values in collected.items():
        if strict and key!='all':assert len(values)==2
        groups.append(dict(name=NAMES[key],mode=high,scene=key,**reduce_intervals(values)))
    return dict(views=groups,res=records[0]['res'],passes=len(records)//(9 if modern else 1))
def table(report):
    for v in report['views']:
        print('%-20s %-6s %5d frames %6.2f fps  P95 %5.2f P99 %5.2f >33 %4d  cpu/gpu %.1f %.1f  %.2f M  %4d draws'%(v['scene'],v['mode'],v['n'],v['fps'],v['p95'],v['p99'],v['over33'],v.get('cpu',0),v.get('gpu',0),v.get('triangles',0)/1e6,v.get('draws',0)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('--strict',action='store_true')
    p.add_argument('--out',type=Path)
    opt=p.parse_args()
    data=aggregate(opt.source,opt.strict)
    table(data)
    if opt.out:opt.out.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
