"""Calibrate the NORTH glass stair corner from the three Xuezi shots.

The sight lines inherit the estimated road width and pedestrian eye reference
from junction_audit.py. They set the wing's shape relative to the plaza, not an
absolute site coordinate. The doorway stays on Dorm 9's measured model normal.
"""
from sitecams import *
# x of the rear, outside and inside jamb at a common height.
# y is the plinth and four courses. None indicates leaf cover.
OBS=[
    ([1564,1624,1693],[552,None,None,204,99]),
    ([1609,None,1751],[553,None,None,None,None]),
    ([1639,1714,1783],[552,404,273,153,38])]
# (x,z) of the southwest corner, plan depth and span, five vertical marks.
# The corresponding geometry uses this rounded row.
PICK=np.array([-292.01,-397.61,5.10,2.60,17.73,22.918,27.462,31.553,35.56])
def corners(q):
    x,z,d,w=q[:4]
    return np.array([[x,z-d],[x,z],[x+w,z]])
def cameras():
    out=[]
    for row in json.loads((DOC/'yuanyao.json').read_text()):
        x,z,a,b,y,f=row['view']
        out.append((x,y+1.68,z,a,b,540/(1918*tan(radians(f/2))),.0))
    return out
def errors(q):
    l=[]
    for camera,(edges,bands) in zip(cameras(),OBS):
        horizontal=project(camera,1918,1080,[(x,23,z) for x,z in corners(q)])[:,0]
        marks=project(camera,1918,1080,[(q[0],h,q[1]) for h in q[4:]])[:,1]
        for expected,measured in [(edges,horizontal),(bands,marks)]:
            l.extend([measured[j]-v for j,v in enumerate(expected) if v is not None])
    return np.asarray(l)
def report():
    q=least_squares(errors,PICK,loss='soft_l1',f_scale=3.).x
    err=errors(PICK)
    if '--save'in sys.argv:
        out=dict(controls=OBS,basis='1918x1080, source 358853967 255.533 / 258 / 259.533; inferred from road-based projections',
                fitted=q.round(4).tolist(),used=PICK.tolist(),signed_px=err.round(3).tolist())
        (DOC/'canteen-fit.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    print('Corner in road model:',q.round(3).tolist())
    print(len(err),'component residuals (pixels); median/max abs',np.percentile(abs(err),[50,100]).round(3).tolist())
    assert max(abs(err))<6.1
if __name__=='__main__':report()

