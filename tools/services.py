"""Customer-confirmed occupants; frontage sequence and fabrication remain estimates."""
from buildkit import *
from shapely.geometry import box as rect
from addresses import STATION, CAINIAO, FRONT, BACK
import buildkit
STEEL='43515d'
TRIM='e2e5de'
WHITE='fff8e7'
BLUE='2366b1'
SHOPS=[('中国邮政','137246'),('京东快递','c93226'),('蜜雪冰城','d82230'),('瑞幸咖啡','1452a1')]

def paving(paint,path):
    paint(rect(-198,-372,-164,-344.7),3)
    path([(-192,-352),(-192,-344)],8,3)
    path([(-182,-353),(-181,-341)],14,3)
    paint(rect(-314,-401,-272,-369.8),3)
    paint(rect(-197,-227,-182,-210),3)
    path([(-314,-382.4),(-282,-382.1)],7,3)

class ShopRow:
    def __init__(self,id,plan):
        x,z,width,depth,self.rot=plan
        self.a,self.b=cos(self.rot),sin(self.rot)
        self.width,self.depth=width,depth
        self.id=id
        name=names[id]
        self.o=node(id,name,x,z)
        self.o.update(levels=1,category="parcel_services",fidelity="functional reconstruction",evidence="OSM vicinity and user account; frontage and roof materials estimated")
        self.z=depth/2
        self.frame()
        self.weather_edge()

    def pt(self,x,y,z):
        return (x*self.a-z*self.b,y,z*self.a+x*self.b)

    def part(self,x,y,z,w,h,d,color,k=0,block=False):
        pt=self.pt(x,y,z)
        box(*pt,w,h,d,color,k,self.rot)
        if block:solid(*pt,w,h,d,self.rot)

    def frame(self):
        w,d=self.width,self.depth
        f=self.part
        # Two folds fall to the long eaves. Shallow ribs run down the slope.
        for side in (-1,1):
            z=side*(d/2+.36)
            eave=3.19; ridge=3.56
            def pt(x,t,dy=0):return self.pt(x,ridge+(eave-ridge)*t+dy,z*t)
            for y,color in [(0.,'8d9ba0'),(-.074,'b3b9b9')]:
                face=[pt(-w/2-.25,0,y),pt(-w/2-.25,1,y),pt(w/2+.25,1,y),pt(w/2+.25,0,y)]
                quad(*(face if (side>0)==(y==0) else face[::-1]),color)
            for j in range(int(w/.255)+1):
                u=-w*.5+j*.255
                quad(pt(u,0),pt(u+.022,0,.044),pt(u+.022,1,.044),pt(u,1),'d6d9d3')
                quad(pt(u+.022,0,.044),pt(u+.046,0),pt(u+.046,1),pt(u+.022,1,.044),'6c7b84')
            for x in (-1,1):
                xx=x*(w*.5+.22)
                tri(pt(xx,0),pt(xx,1),pt(xx,0,-.39),'83949a')
                beam(pt(xx,0),pt(xx,1),.073,STEEL,5)
            f(0,3.15,z,w+.53,.15,.12,STEEL)
        f(0,3.56,0,w+.48,.085,.17,'687980')
        solid(*self.pt(0,3.29,0),w+.33,.28,d+.46,self.rot)
        f(0,1.55,-d*.5,w,3.16,.12,'b2bbbb',block=True)
        for side in [-1,1]:
            f(side*w/2,1.56,0,.1,3.22,d,'b6c0c2',block=True)
            for j in range(round(d/.2)):
                f(side*(w/2+.048),1.52,-d/2+.1+.2*j,.049,3.1,.041,'89989b')
            f(side*(w/2-.066),.3,0,.15,.47,d,STEEL)
        for j in range(round(w/.23)):
            f(-w/2+.13+j*.23,1.57,-d*.5-.07,.042,3.1,.046,'86969c')
        for j in range(5):
            if self.id==CAINIAO and j==2:continue
            u=w*(j/4-.5)
            f(u,1.58,self.z,.132,3.22,.164,STEEL,block=True)
            f(u,3.01,0,.108,.122,d,STEEL)
        for j in range(4):
            f(w*(j-1.5)/4,2.94,.18,2.24,.045,.125,'fff3d2',2)

    def weather_edge(self):
        # A thin continuous awning, drainage channel and diagonal tie rods.
        # No current shop photo: every projection stays local to its host.
        w,z=self.width,self.z
        a=self.part
        self.o['inferred']=['materials','width','angle','awning','fixtures','order']
        self.o['stalls']=[]
        for side in (-1,1):
            u=side*(w*.5-.147)
            a(u,1.517,z+.185,.105,3.087,.115,'93a3a6',12)
            a(u,.188,z+.261,.148,.194,.237,'808e93',12)
            a(u,1.38,-z-.106,.138,2.891,.158,'829096',12)
        slots=16 if self.id==STATION else 12
        extension=1.253 if self.id==STATION else .986
        self.fascia_z=z+.282+extension
        for k in range(slots):
            low=-w*.5+w*k/slots
            high=low+w/slots
            def point(u,v,dy=0.):return self.pt(u,3.257-.156*v+dy,z+.282+v*extension)
            quad(point(low,0),point(low,1),point(high,1),point(high,0),'859698' if k%2 else '91a2a1',12)
            quad(point(low,0,-.037),point(high,0,-.037),point(high,1,-.037),point(low,1,-.037),'a3ada9',12)
            if k%2==0:
                beam(point(low,1,.06),point(low,0,.066),.034,STEEL,5)
            a(low+.5*w/slots,3.029,z+.272+extension,w/slots+.017,.172,.098,STEEL,12)
        for k in range(5):
            u=w*(k/4.-.5)
            a(u,2.967,z+.725,.057,.112,.912,STEEL,12)
            beam(self.pt(u,2.583,z+.282),self.pt(u,3.021,z+extension+.164),.039,STEEL,6)
            if k<4:a(u+.125*w,3.114,z+.569,1.855,.048,.106,'fff2d3',2)
        # Inside the two gable openings and the far end of the shelving run.
        for side in (-1,1):
            for height in (.521,2.12):
                a(side*(w*.5+.051),height,0,.066,.064,self.depth+.131,'9aa4ab',12)
            for h in (0.257,1.363,2.92):
                a(0,h,-z+.109,w-.016,.076,.081,'7e888a',12)
        for j in range(3):
            x=(j-1)*w*.299
            a(x,2.087,-z-.153,1.081,.617,.196,'56636c',12)
            for r in range(6):a(x,1.835+r*.109,-z-.258,1.016,.051,.087,'b8bbb6',12)
        # Small raised feet, short warning lines, no parcel-specific data.
        if self.id==CAINIAO:
            q=[]
            for dx,dz in [(-1.011,-z+.167),(1.011,-z+.167),(1.011,z+.044),(-1.011,z+.044)]:
                xx,_,zz=self.pt(dx,0,dz)
                q.append([xx+self.o['pos'][0],zz+self.o['pos'][2]])
            self.o['thresholds']=[dict(outline=q,ceiling=3.061)]
            for s in (-1,1):
                for j in range(7):
                    a(s*.894,.04,z-.781-j*.848,.067,.036,.61,'dcc781',12)
            for k in [-1,1]:
                a(k*1.21,1.293,z-.102,.286,.413,.197,'444e51',12)
                a(k*1.21,1.318,z+.011,.197,.24,.052,'7caaad',2)
                a(k*1.21,.4,z-.2,.239,.112,.427,STEEL,12)
            self.o['stalls']=[dict(label='菜鸟驿站',local=self.pt(0.,1.25,z-.3),width=2.017)]
    def shelving(self,x,z,n):
        f=self.part
        for j in range(n+1):
            edge=x+j-n/2
            for side in (-1,1):
                f(edge,1,z+side*.352,.057,2.09,.052,STEEL)
            f(edge,2.03,z,.047,.07,.75,STEEL)
        for j in range(5):
            shelf=j*.487+.132
            f(x,shelf,z,n+.05,.051,.78,'d8ded8')
            if j==4:break
            for k in range(n):
                h=.17+.063*((k+j)%4)
                if (k*3+j+int(z))%7==1:continue
                col=['c1996a','dbb380','927e71','d8cfbb'][(j+k*3)%4]
                center=shelf+.0255+h*.5
                f(x+k-n/2+.5,center,z,.735,h,.62,col)
                f(x+k-n/2+.5,center,z,.09,h+.016,.63,'ede0be')
                f(x+k-n/2+.31,center+h*.11,z+.318,.171,h*.48,.01,'eee6d2')
        solid(*self.pt(x,1,z),n,2.08,.82,self.rot)

    def fascia(self,u,label,tone,w):
        # Mount the names on the outer folded edge, clear of the projecting
        # awning and all braces. Align the lower band with the shop transoms.
        z=self.fascia_z
        self.part(u,2.707,z+.072,w,.798,.097,tone,12)
        self.part(u,2.301,z+.062,w,.041,.173,TRIM,12)
        self.part(u,3.121,z+.062,w,.038,.173,TRIM,12)
        sign(label,*self.pt(u,2.703,z+.151),.539,WHITE,self.rot)
        for side in [-1,1]:
            self.part(u+w*.35*side,2.268,z-.034,.48,.029,.068,WHITE,2)
            self.part(u+side*(w*.5-.039),2.699,z-.021,.072,.773,.098,STEEL,12)
        self.part(u,2.96,self.z+.132,w-.025,.397,.104,'88989d',12)

    def front(self):
        f=self.part
        w=self.width/4
        z=self.z
        for k,(label,color) in enumerate(SHOPS):
            u=(k-1.5)*w
            self.fascia(u,label,color,w-.03)
            self.o['stalls'].append(dict(label=label,local=self.pt(u,1.19,z+.273),width=w-.13))
            if k<3:f(u+w/2,1.47,0,.105,3.1,self.depth,TRIM,block=True)
            if k<2:
                self.shelving(u,-1.91,4)
                self.shelving(u,-.56,4)
                f(u-.55,.46,z-.23,3.72,.92,.69,'d5dad9',block=True)
                f(u-.55,.94,z-.23,3.76,.065,.78,STEEL)
                f(u-.55,.75,z+.129,3.7,.156,.023,color)
                f(u+.25,1.13,z-.15,.42,.34,.16,'222e34')
                f(u+.25,1.155,z-.064,.376,.261,.027,'517a84',12)
                f(u+.25,1.004,z-.038,.136,.18,.104,STEEL,12)
                for m in range(4):
                    f(u-1.863+m*.749,.45,z+.13,.694,.531,.021,'bec6c3',12)
                    f(u-1.863+m*.749,.626,z+.156,.22,.037,.038,STEEL,12)
                for m in range(6):
                    f(u,2.11-m*.058,z+.266,w-.404,.032,.114,'83908e',12)
                f(u-.87,1.077,z-.18,.53,.22,.43,'b89168')
            else:
                f(u,1.14,z,w-.10,2.21,.105,'1e3039',block=True)
                for m in range(4):
                    x=u+(m-1.5)*w/4
                    f(x,1.15,z+.077,w*.25-.082,2.06,.071,'30505b',1)
                    f(x,.64,z+.118,w*.25-.09,.062,.026,'ced7d4')
                    if m in [1,2]:
                        f(x+(.5 if m==1 else -.5),1.04,z+.15,.043,.57,.059,'eee8dc')
                        f(x,.82,z+.117,w*.25-.07,.089,.028,color)
                f(u-1.88,.43,z+.35,.93,.86,.54,color,block=True)
                f(u-1.88,.89,z+.35,.97,.08,.56,WHITE)
                for h in (1.299,1.821):
                    f(u+1.854,h,z+.139,.659,.427,.039,'efe9d7',12)
                    f(u+1.854,h,z+.178,.495,.075,.021,color,12)
                for m in [-1,0,1]:
                    cyl(*self.pt(u-1.88+m*.22,1.017,z+.4),.066,.19,WHITE,10,r2=.083)
                    cyl(*self.pt(u-1.88+m*.22,1.118,z+.4),.088,.023,color,10)
        self.o['tenants']=[label for label,_ in SHOPS]

    def back(self):
        self.fascia(0,'菜 鸟 驿 站',BLUE,self.width)
        for k in (-1,1):
            for row in range(3):self.shelving(k*4.89,-3+row*2.3,7)
        for k in [-1,1]:
            self.part(k*1.2,1.11,self.z-.37,.13,2.22,.17,'36577d',block=True)
            self.part(k*1.2,1.2,self.z-.24,.23,.42,.11,'152930')

def station():
    ShopRow(STATION,FRONT).front()
    ShopRow(CAINIAO,BACK).back()

def road_signs():
    import foodfront
    foodfront.signs()
