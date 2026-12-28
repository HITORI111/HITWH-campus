"""Switchable frontage study around Xuezi Road. Metres, Y up.

Keep the original building shell unchanged. New infill sits in front of its
procedural windows; the reveal depth is positive outward and measured from
the oriented wall. Coordinates for the fitting are in docs/frontage5.md.
"""
from math import pi, sin
import numpy as np
from shapely.geometry.polygon import orient
from buildkit import B, node, quad, triangle, beam, sign
from facades import Wall

SEVEN,EIGHT,NINE,FOOD = 636443696,425467441,425467442,174334433
THREE,FOUR = 174336460,174336461
TEN,ELEVEN,ACTIVITY,GYM=424022301,425467438,657768297,657768296
NORTH=174337608
TARGETS={NORTH,SEVEN,EIGHT,NINE,FOOD,THREE,FOUR,TEN,ELEVEN,ACTIVITY,GYM}
# Control points visually read from the planning photos, not GPS. Subdivide
# equal-sized bays only after fitting the perspective compression on the row.
SEAMS={
    '10S':[102,144,188,234,278,324,373,419,469,517,565,617,668,721,771,822],
    '3S':[141,179,218,254,292,331,370,410,452,492,538,582,628,677,727,780,835,892,958],
    '8S':[113,137,161,191,218,250,282,317,352,388,425,470,512,560,613,666],
    '9S':[26,47,79,108,139,172,206,245,282,324,366,414,462,514,570,623],
    '7SW':[36,61,86,112,140,168,198,231,262,292,323,354,385],
    '7SE':[500,532,572,611,651,693,739,781,824,869]}
def fit(xs):
    # x(t) = a + (b-a)*s*t/(1-t+s*t) for coplanar, equally spaced axes.
    xs=np.asarray(xs)
    t=np.linspace(0,1,len(xs))
    scale=np.arange(.40,1.25,.001)[:,None]
    predicted=xs[0]+(xs[-1]-xs[0])*scale*t/(1-t+scale*t)
    err=np.sqrt(((predicted-xs)**2).mean(axis=1))
    best=int(np.argmin(err))
    return dict(bays=len(xs)-1,scale=round(float(scale[best,0]),3),row_rms_px=round(float(err[best]),2))

IVORY='e7d6b3'
LIME='f5f3e9'
CHALK='d9d5c8'
STONE='c9bda7'
RECESS='857e73'
HEAD='626363'
ALLOY='687174'
EDGE='adb5b4'
VULCAN='303a40'
GASKET='242c32'
GLASS=('243b44','203746','2e464e','314855','213846','243e4c')
PLASTER=17
PANE=16

class Skin(Wall):
    def __init__(self,o,j,corners):
        x,y,z=o['pos']
        super().__init__(corners[j],corners[j+1],x,z)
        self.h=o.get('roofline',o['cap_y'])
        self.levels=o['levels']
        self.pitch=self.h/self.levels
        self.c=self.length/2
        self.j=j

    def panel(self,u,y,w,h,col,q,k=0):
        if w<=.0001 or h<=.0001:return
        self.face(u,y,w,h,col,q,k)

    def recess(self,u,y,w,h,d,q,shade=RECESS):
        """Four returns. Top is darker, bottom receives bounced daylight."""
        a,b=u-w/2,u+w/2
        i,j=y-h/2,y+h/2
        p=self.pt
        quad(p(a,i,q),p(a,j,q),p(a,j,d),p(a,i,d),shade)
        quad(p(b,i,d),p(b,j,d),p(b,j,q),p(b,i,q),shade)
        quad(p(a,j,q),p(b,j,q),p(b,j,d),p(a,j,d),HEAD)
        quad(p(a,i,d),p(b,i,d),p(b,i,q),p(a,i,q),CHALK)

    def pane(self,u,y,w,h,q,col,kind=PANE):
        # UV increases left-to-right as seen from the exterior. One mapping
        # per window group, independent of frame orientation and floor.
        a,b=u+w*.5,u-w*.5
        i,j=y-h*.5,y+h*.5
        p=self.pt
        triangle(p(a,i,q),p(b,i,q),p(b,j,q),col,kind,(0,0),(1,0),(1,1))
        triangle(p(a,i,q),p(b,j,q),p(a,j,q),col,kind,(0,0),(1,1),(0,1))

    def window(self,u,y,w,h,q,row,col,bars=3,kind=PANE,depth=.15,trim=True):
        """Splayed stone return, sill, gasket, mullions and high transom."""
        inner=q-depth
        self.recess(u,y,w,h,inner,q)
        self.panel(u,y,w,h,GASKET,inner)
        tone=GLASS[(row*7+col*5+self.j)%6]
        if kind==PANE:
            # Stable per-window tint also breaks the previous six-pane
            # repetition of each illuminated or shaded room.
            wave=round(7*sin(2.378*u+5.137*y+1.946*self.j))
            hue=round(5*sin(4.285*y-3.413*u+self.j))
            r,g,b=bytes.fromhex(tone)
            tone=bytes((r+wave,g+hue,b+wave-hue)).hex()
        self.pane(u,y,w-.088,h-.091,inner+.008,tone,kind)
        self.glazing_bar(u,y+h*.221,w,.056,inner+.056,False)
        for j in range(1,bars):
            x=u+w*(j/bars-.5)
            self.glazing_bar(x,y,.053,h-.05,inner+.074)
        if trim:
            # Continuous top drip, projecting edge and soffit. The back
            # of this section is embedded in the masonry and never drawn.
            a,b=u-w*.5-.035,u+w*.5+.035
            p=self.pt
            sill=y-h*.5
            quad(p(a,sill,inner),p(a,sill-.011,q+.067),
                 p(b,sill-.011,q+.067),p(b,sill,inner),CHALK)
            self.panel(u,sill-.04,w+.07,.058,CHALK,q+.067)
            quad(p(a,sill-.069,q+.067),p(a,sill-.069,q-.012),
                 p(b,sill-.069,q-.012),p(b,sill-.069,q+.067),'898371')

    def bands(self,a,b,y0,y1,winw,winh,n,q,tint,row,style=PANE,bars=3):
        lo=y0+(y1-y0)*.537-winh/2
        hi=lo+winh
        self.panel((a+b)*.5,(lo+y0)*.5,b-a,lo-y0,tint,q,PLASTER)
        self.panel((a+b)*.5,(hi+y1)*.5,b-a,y1-hi,tint,q,PLASTER)
        step=(b-a)/n
        for k in range(n):
            e=a+step*k
            x=e+step*.5
            ww=step*winw
            margin=step-ww
            if k==0:
                self.panel(a+margin*.25,(hi+lo)*.5,margin*.5,hi-lo,tint,q,PLASTER)
                self.panel(b-margin*.25,(hi+lo)*.5,margin*.5,hi-lo,tint,q,PLASTER)
            else:self.panel(e,(hi+lo)*.5,margin,hi-lo,tint,q,PLASTER)
            self.window(x,(hi+lo)*.5,ww,winh,q,row,k,bars,style,depth=.147,trim=row>0)

    def open_rail(self,q,n):
        # White top bar separated by a continuous daylight slot in the
        # renovated balcony elevations. Existing roof parapet ends at h+.78.
        y=self.h+.76
        self.slab(self.c,y+.88,self.length+.22,.269,.57,LIME,q-.12)
        self.slab(self.c,y+.69,self.length+.07,.078,.29,HEAD,q-.15)
        for j in range(n+1):
            x=.22+(self.length-.44)*j/n
            self.slab(x,y+.36,.169,.86,.224,CHALK,q-.097)
            self.slab(x,y+.677,.286,.135,.291,STONE,q-.097)

    def fitted_bays(self,count,q=.56,wide=()):
        # Five upper rows above the taller first-floor base. The infill
        # goes back into a cut opening, in front of the old procedural skin.
        w=self.length
        pitch=self.pitch
        for row in range(self.levels):
            lo=row*pitch if row else -.09
            hi=(row+1)*pitch
            tone=IVORY if row else 'cebc9c'
            self.bands(0,w,lo,hi,.847 if row else .799,pitch*(.599 if row else .653),
                       count,q,tone,row,bars=4)
        self.slab(self.c,pitch-.086,w+.03,.241,.263,'e4d4b7',q+.029)
        self.slab(self.c,-.921,w+.04,2.58,.218,'ad9e8c',q-.017,PLASTER)
        self.slab(self.c,.359,w+.047,.067,.27,CHALK,q-.015)
        self.panel(self.c,.282,w,.025,'70685c',q+.095)
        for j in range(count+1):
            x=min(w-.16,max(.16,w*j/count))
            if j in wide:
                self.panel(x,self.h*.586,.14,self.h-pitch,CHALK,q+.018,PLASTER)
                continue
            width=.48 if j in (0,count) else .406
            self.slab(x,(self.h+pitch)*.5,width,self.h-pitch+.03,.218,LIME,q+.024,PLASTER)
            self.panel(x+width*.5+.021,(self.h+pitch)*.5,.038,self.h-pitch,'a99d87',q+.003)
        self.slab(self.c,self.h+.131,w+.124,.38,.66,IVORY,q-.205,PLASTER)
        self.slab(self.c,self.h+.385,w+.18,.118,.71,LIME,q-.19)
        self.open_rail(q,max(4,round(count*.62)))

    def blank_end(self,reverse,q=.65):
        # Campus photos 22 and 24 resolve the cream end wall, a narrow dark
        # service slit and the glass circulation bay on the inner side.
        w=self.length
        def u(x):return w-x if reverse else x
        self.panel(self.c,self.h*.5-.37,w+.018,self.h+.74,IVORY,q,PLASTER)
        self.slab(self.c,-.64,w,2.481,.236,'9c9182',q-.022,PLASTER)
        self.slab(self.c,.597,w+.013,.092,.301,CHALK,q-.029)
        self.slab(self.c,self.h+.016,w+.034,.37,.44,CHALK,q-.068)
        for x in (0.,w):
            d=-.088 if x==w else .088
            self.slab(u(x+d),self.h*.5,.186,self.h+.16,q+.14,IVORY,.5*q,PLASTER)
        # Vertical stack next to the enclosed glazed return, with metal guard.
        cen,slit=u(w*.86),u(w*.663)
        self.slab(cen,self.h*.5,w*.234,self.h+.35,.23,STONE,q+.006)
        self.slab(cen,self.h*.5,w*.222,self.h+.14,.071,GASKET,q+.182)
        for row in range(self.levels):
            y=(row+.5)*self.pitch
            self.pane(cen,y,w*.212,self.pitch-.13,q+.231,'132f37',1)
            for d in (-.035,.035):
                self.panel(cen+w*d,y,.056,self.pitch-.073,'627172',q+.261)
            self.slab(cen,y+self.pitch*.5,w*.23,.115,.22,CHALK,q+.225)
            self.panel(slit,y,w*.073,self.pitch-.08,GASKET,q+.013)
            self.panel(slit,y,w*.046,self.pitch-.38,'423d36',q+.019)
            for v in (-.24,-.188,-.136):
                self.panel(slit,y+self.pitch*v,w*.068,.04,'c7c0ad',q+.066)
            self.slab(u(w*.36),y+self.pitch*.5,w*.716,.131,.177,LIME,q+.045)
        # Opaque piers on both sides of the stair ribbon.
        for x in (.734,.985):self.slab(u(w*x),self.h*.5,.344,self.h+.82,.283,LIME,q+.132,PLASTER)
        self.slab(cen,self.h+.36,w*.262,.57,.62,CHALK,q+.038)
        self.slab(u(w*.696),self.h+.91,.23,1.86,w*.31,IVORY,q-w*.135,PLASTER)

    def returns(self,q,n=None,wall=IVORY):
        n=n or max(2,round(self.length/3.4))
        for row in range(self.levels):
            self.bands(0,self.length,row*self.pitch,(row+1)*self.pitch,.615,
                       self.pitch*.549,n,q,wall,row)
        self.slab(self.c,self.pitch-.089,self.length,.238,.225,LIME,q+.037)
        self.slab(self.c,-.86,self.length+.022,2.663,.14,'96877a',q-.031,PLASTER)
        self.slab(self.c,.478,self.length+.038,.077,.192,CHALK,q-.033)
        for x in (.19,self.length-.19):
            self.slab(x,self.h*.5,.274,self.h+.17,.198,CHALK,q-.024,PLASTER)

    def curtain(self,q,n):
        # Shallow dark vertical frames and paired transoms. Keep the top
        # guard separate; 04:15–20 clearly shows several fine rail lines.
        w=self.length
        step=w/n
        for j in range(n):
            x=(j+.5)*step
            for k in range(4):
                a,b=k*self.pitch+.108,(k+1)*self.pitch-.342
                y=.5*(a+b)
                self.pane(x,y,step-.01,b-a,q,('112435','152b40','182c3e')[(j*7+k)%3],1)
                for z in (.21,.788):
                    self.panel(x,a+z*(b-a),step,.061,'69767b',q+.041)
            if j:self.slab(step*j,self.h*.5,.059,self.h-.29,.107,'596369',q+.033)
        for row in range(5):
            y=row*self.pitch
            self.slab(self.c,y-.09,w+.041,.426,.333,LIME,q-.024)
            self.slab(self.c,y-.313,w+.038,.052,.247,HEAD,q-.047)
        for x in (.063,w-.063):self.slab(x,self.h*.5,.206,self.h+.44,.23,LIME,q+.027)
        self.slab(self.c,-1.06,w+.103,2.849,.49,'9e5545',q-.047,PLASTER)
        self.slab(self.c,.377,w+.112,.094,.522,'b06a54',q-.048)
        for r in range(5):self.panel(self.c,.09-r*.331,w+.077,.024,'743b33',q+.205)
        for j in range(5):
            self.slab(self.c,self.h+.499+j*.174,w+.075,.068,.088,EDGE,q+.06)
        for j in range(n+1):
            self.slab(step*j,self.h+.667,.072,1.123,.071,ALLOY,q+.018)

    def eatery(self):
        c,w=self.c,self.length
        if self.j==10:
            # The entire entrance including canopy and gallery is in the
            # structural layer in order to retain the silhouette on Low.
            return
        if self.j in (7,8,9,11,12,13):
            self.curtain(.934,max(3,round(w/1.108)))
        elif self.j in (0,1,4,14,16):
            n={0:22,1:11,4:12,14:3,16:1}[self.j]
            self.returns(.414,n,'e8dfca')
        elif self.j in (3,5,6,15):
            self.returns(.372,wall='ecdfc3')

    def corner7(self):
        # Follow the existing bowed wall, stopping short of the entrance arch.
        c,w=self.c,self.length
        for r in range(2,6):
            y=(r+.52)*self.pitch
            self.window(c,y,w-.64,1.85,.974,r,1,max(2,round(w/1.31)),1,.134,False)
            self.slab(c,y-1.07,w+.058,.28,.506,IVORY,.787,PLASTER)
            self.slab(c,y+1.168,w+.059,.51,.446,IVORY,.784,PLASTER)
            self.slab(c,y+1.484,w+.09,.124,.535,LIME,.771)
        for x in (.112,w-.112):
            self.slab(x,13.375,.322,13.77,.284,LIME,.881,PLASTER)

    def arch(self,u,y,w,h,q,stone,span=.54):
        # The arch intrados follows an elliptical segment. The recessed
        # rectangular pane below stays continuous behind the curved head.
        from math import cos
        rise=h*(.17 if span<.5 else .28)
        spring=y+h*.5-rise
        a,b=u-.5*w,u+.5*w
        self.window(u,y,.79*w,h,q,0,round(3.*u),3,1)
        for j in range(16):
            def pt(j,r,depth):
                t=pi*j/16
                return self.pt(u+cos(t)*(.395*w+r),spring+sin(t)*(rise+r),depth)
            def cap(j):return self.pt(u+.395*w*cos(pi*j/16),y+h*.5+.077,q+.011)
            quad(pt(j,0,q+.011),pt(j+1,0,q+.011),cap(j+1),cap(j),stone,PLASTER)
            quad(pt(j,0,q+.054),pt(j+1,0,q+.054),pt(j+1,.095,q+.054),pt(j,.095,q+.054),LIME)
            quad(pt(j,0,q+.054),pt(j+1,0,q+.054),pt(j+1,0,q-.116),pt(j,0,q-.116),STONE)
        for x in (u-w*.404,u+w*.404):
            self.slab(x,spring-h*.5+rise*.5,.094,h-rise,.106,LIME,q+.021)

    def gable(self,span):
        from buildkit import tri
        c,h=self.c,self.h
        e=.97
        lo=h+.31
        a,b=self.pt(c-span*.5,lo,e),self.pt(c+span*.5,lo,e)
        t=self.pt(c,lo+span*.165,e)
        tri(a,b,t,LIME)
        for sign0 in (-1,1):
            side=sign0*span*.5
            x=self.pt(c+side,lo,e)
            x1=self.pt(c+side,lo,-.39)
            top=self.pt(c,lo+span*.165,-.39)
            quad(x,t,top,x1,STONE)
            beam(x,t,.138,LIME,6)
            beam(self.pt(c+.77*side,lo+.192,e+.017),self.pt(c,lo+span*.135,e+.017),.042,CHALK,5)
        self.slab(c,lo,span+.39,.22,1.63,LIME,e-.725)

    def two_tone(self,front):
        # The northern elevation of Three has two opaque stair blocks,
        # either end of a broad four-storey strip of enclosed balconies.
        c,h,w,p=self.c,self.h,self.length,self.pitch
        q=.492
        if not front:
            end=w*.133
            for j in range(self.levels):
                self.bands(end,w-end,j*p,(j+1)*p,.896 if j else .674,p*.575,14,q,IVORY,j,bars=4)
                for side in (-1,1):
                    x=c+side*(c-end*.5)
                    self.slab(x,j*p+p*.5,end,p,.172,IVORY,q-.094,PLASTER)
                    self.slab(x,(j+1)*p,end+.021,.108,.221,LIME,q-.071)
                    self.window(x+side*end*.221,(j+.524)*p,end*.318,p*.523,q+.231,j,0,2,1)
                    if j+1<self.levels:
                        self.window(x-side*end*.219,(j+1.03)*p,end*.298,p*.478,q+.231,j,1,2,1)
                self.slab(c,p*(j+1)-.07,w-2*end,.158,.177,LIME,q-.015)
            return
        count=len(SEAMS['3S'])-1
        for row in range(1,self.levels):
            self.bands(0,w,row*p,(row+1)*p,.893,p*.609,count,q,IVORY,row,bars=4)
            self.slab(c,p*row-.062,w,.149,.288,LIME,q-.012)
        self.slab(c,p-.134,w,.218,.46,LIME,q+.029)
        for j in range(count):
            if j in (count//2-1,count//2):continue
            x=(j+.5)*w/count
            self.slab(x,p*.42,w/count,p*1.2,.178,IVORY,q-.1,PLASTER)
            if j in (0,1,7,10,16,17):self.window(x,p*.556,w/count*.648,p*.55,q+.176,0,j)
            else:self.arch(x,p*.54,w/count,p*.615,q+.221,IVORY,.41)
        self.gable(8.052)

    def dorm4(self):
        c,h,w,p=self.c,self.h,self.length,self.pitch
        q=.558
        if self.j==3:
            self.gable(w+.66)
            for j in range(1,self.levels):
                # Cover the provisional uniform window pattern at the
                # centre above the portico. The door remains on wall 3.
                if j<2:continue
                self.slab(c,(j+.5)*p,w,p,.236,IVORY,1.02,PLASTER)
                for k in range(4):
                    x=(k+.5)*w/4
                    if j==self.levels-1:self.arch(x,(j+.54)*p,w/4,.69*p,1.322,IVORY)
                    else:self.window(x,(j+.54)*p,w*.179,p*.642,1.322,j,k,2)
            for side in (-1,1):self.slab(c+side*(c-.18),h*.53,.436,h*1.023,.389,LIME,1.217)
            return
        for k in range(6):
            x=w*(k+.5)/6
            inner=(k<4 if self.j==5 else k>=2)
            span=w/6
            for j in range(self.levels):
                self.slab(x,(j+.5)*p,span,p,.17,IVORY,q-.28,PLASTER)
                if j==0:
                    self.slab(x,.086,span,.84,.152,STONE,q-.092,PLASTER)
                    self.arch(x,.51*p,span,.779*p,q,IVORY)
                elif j==self.levels-1 and inner:
                    self.arch(x,(j+.52)*p,span,.67*p,q,IVORY,.41)
                else:
                    self.window(x,(j+.54)*p,span*(.871 if inner else .599),p*.627,q,j,k,4 if inner else 3)
        for j in range(1,self.levels):
            self.slab(c,p*j,w+.16,.144 if j>1 else .252,.43,LIME,q-.11)
        self.slab(c,h+.23,w+.25,.37,.751,LIME,q-.15)

    def glazing_bar(self,u,y,width,height,q,vertical=True):
        """Three physical return faces around a narrow extruded aluminium bar.
        The buried back and ends are inside the recess. A chamfered
        edge and a raised centreline define the section.
        """
        p=self.pt
        cross=width if vertical else height
        c=cross*.5
        profile=((-c,-.066),(-c+.011,0.),(c,0.),(c,-.066))
        def P(offset,t,d):
            return p(u+offset if vertical else u+t*width,
                     y+t*height if vertical else y+offset,q+d)
        for ((a,d),(b,e)),colour in zip(zip(profile,profile[1:]),
                                         ('8f9698','4a555c','202a30')):
            L=.5 if vertical else -.5
            quad(P(a,-L,d),P(a,L,d),P(b,L,e),P(b,-L,e),colour)

    def west_dorm(self,ten):
        """South elevation of ten (approved post-renovation scheme) and the
        darker block at the far end in aerial 24. Do not extrapolate Ten's
        sealed balcony system onto Eleven.
        """
        w,c,p=self.length,self.c,self.pitch
        t='cc7965' if ten else 'a64d51'
        q=.754
        if ten and self.j==2:
            n=len(SEAMS['10S'])-1
            for k in range(6):
                base=k*p
                tone='e3a271' if k==0 else 'ece9e2'
                self.bands(0,w,base,base+p,.822 if k else .704,
                           p*(.611 if k in (0,1,3,5) else .519),n,.69,tone,k,bars=3)
            self.slab(c,-.635,w+.046,1.999,.192,'93877e',.666,PLASTER)
            self.slab(c,p+.028,w+.136,.161,.303,'efb388',.645)
            for k in range(n+1):
                x=max(.12,min(w-.12,k*w/n))
                if k not in (2,7,12):
                    self.slab(x,p*3.5,.274,p*5,.176,LIME,.666,PLASTER)
            for k in (2,7,12):
                x=k*w/n
                for row in (2,4):
                    self.slab(x,p*row,w/n*1.87,.881,.282,'efeee8',.626,PLASTER)
            self.open_rail(.624,8)
        if (ten and self.j in (1,9)) or (not ten and self.j in (3,7)):
            inn=self.j in (1,3)
            def at(f):return w*(f if inn else 1-f)
            if ten:
                self.panel(c,self.h*.5,w+.14,self.h+.44,'f3eee0',q,PLASTER)
                bands=(.054,.938)
                slit=at(.818)
                self.slab(slit,self.h*.5,1.103,self.h+.09,.14,'544a48',q+.114)
                for k in range(self.levels):
                    y=(k+.5)*p
                    self.panel(slit,y,.86,2.76,'374452',q+.194)
                    self.slab(slit,y-1.398,1.435,.209,.814,'cf775f',q+.31)
                    for j in range(3):self.panel(slit,y-1.18+j*.172,1.216,.055,ALLOY,q+.594)
            else:
                self.panel(c,self.h*.5,w+.088,self.h+.66,t,q,PLASTER)
                bands=(.029,.949)
                slit=at(.823)
                for k in range(self.levels):
                    a=(k+.5)*p
                    self.window(slit,a,w*.185,p-.267,.987,k,1,2,1,.13,False)
                    self.slab(c,(k+1)*p,w+.117,.139,.3,'eee9dd',.864)
            for j in bands:
                self.slab(at(j),self.h*.5,w*.121,self.h+.98,.386,t,q+.158,PLASTER)
            self.slab(c,self.h+.593,w+.114,.158,.681,CHALK,.733)
            self.slab(c,-.374,w+.092,1.728,.21,'a57662',.754)
        if not ten and self.j==8:
            self.returns(.689,14,'e2d8d1')
            for j in range(self.levels):
                self.slab(c,p*(j+1),w+.226,.162,.44,LIME,.358)
            for x in (.586,w-.586):
                self.slab(x,self.h*.5,1.251,self.h+.393,.594,t,.419,PLASTER)
        if (ten and self.j in (3,7)) or (not ten and self.j in (1,9)):
            self.panel(c,self.h*.5,w+.032,self.h+.144,t,.837,PLASTER)
            for k in range(6):
                self.slab(c,(k+1)*p,w+.07,.118,.251,LIME,.857)
            for x in (.322,w-.322):
                self.slab(x,self.h*.5,.682,self.h+.8,.302,t,.843,PLASTER)

    def activity(self):
        """Keep the western courtyard, suspended beam, and cafe door open.
        The east and west end faces of the wings differ from the long run.
        """
        w,c,p,j=self.length,self.c,self.pitch,self.j
        ruby='a74f54'
        recess='762f3b'
        if j in (0,1,2,4,15):
            n=round((w-3.)/4.3)
            phase=(w-3.)/n
            for bay in range(n):
                x=1.5+(bay+.5)*phase
                width=phase-.853
                for k in range(4):
                    y=(k+.516)*p
                    self.window(x,y,width-.172,2.09,.877,k,bay,4,1,.205)
                    self.slab(x,y-1.46,width,.819,.246,'d7d4ca',.705,PLASTER)
                    self.slab(x,y+1.471,width,.848,.195,'ded8d0',.715,PLASTER)
                # Rubbed return, with a folded outer cap and dark inner reveal.
                u=x-phase*.5
                self.slab(u,p*1.977,.876,self.h+.221,.557,ruby,.702,PLASTER)
                self.panel(u-.395,p*1.977,.052,self.h+.201,recess,.994)
            self.slab(c,self.h-.241,w+.064,1.142,.438,ruby,.835,PLASTER)
            self.slab(c,self.h+.377,w+.106,.128,.487,CHALK,.844)
            self.slab(c,self.level+.153,w+.024,.662,.209,'7b6662',.819)
        elif j in (3,16):
            # Both short street-facing wings visible in photo 28.
            bays=4
            step=(w-1.7)/bays
            self.slab(c,self.h*.482,w+.013,self.h+.704,.278,ruby,.344,PLASTER)
            for k in range(bays):
                x=.85+step*(k+.5)
                for r in range(3):
                    y=(r+.557)*p
                    self.slab(x,y,step*.663,p+.01,.204,'eee5d6',.539,PLASTER)
                    self.window(x,y,step*.546,p*.64,.876,r,k,2,1,.164)
            for k in range(bays+1):
                self.slab(.85+step*k,5.918,step*.43,11.96,.72,ruby,.667,PLASTER)
            self.slab(c,11.72,w+.199,.941,.884,ruby,.495,PLASTER)
            for x in (.26,w-.26):self.slab(x,self.h*.5,.708,self.h+.54,.872,ruby,.479,PLASTER)
            # This is a recessed upper row. Do not punch false holes through
            # the shell as the rear of the return is not visible in the photo.
            self.slab(c,13.312,w-1.098,2.324,.268,'5e393a',.628)
            for k in range(4):
                span=(w-1.42)/4
                self.pane(.71+(k+.5)*span,13.312,span-.043,2.096,.773,'20333f',1)
            self.slab(c,12.156,w-.941,.152,.671,CHALK,.682)
            self.slab(c,self.h-.129,w+.135,.945,.795,ruby,.591,PLASTER)
        elif 7<=j<=13:
            # Retain all ground-floor glazing and signage of the coffee shop.
            # The three rows above the circular facade get individual returns.
            n=max(2,round(w/1.29))
            for k in (1,2,3):
                for bay in range(n):
                    span=(w-.31)/n
                    x=.16+span*(bay+.5)
                    self.window(x,(k+.51)*p,span-.111,2.064,.746,k,bay,2,1,.166,False)
                self.slab(c,(k+.193)*p,w+.073,.234,.339,'c0b7aa',.644)
            for x in (.084,w-.084):self.slab(x,self.h*.632,.173,self.h*.706,.221,ruby,.797,PLASTER)

    def gym(self):
        # Keep the elevated blue metal roof untouched. The red slot walls in
        # photographs 22,27,28 and 30 align with the existing module pitch.
        w,c,p,j=self.length,self.c,self.pitch,self.j
        n=round((w-3.6)/3.19)
        span=(w-3.6)/n
        for bay in range(n):
            x=1.8+(bay+.5)*span
            white=j==2 and abs(x-c)<w*.245
            width=span*(.76 if white else .48)
            for level in range(4):
                y=(level+.56)*p
                self.window(x,y,width-.038,2.345,.793,level,bay,2,1,.171,False)
                if not white:
                    self.slab(x,y-1.872,width+.047,1.299,.246,'d4c7b5',.653,PLASTER)
            for s in (-1,1):
                self.slab(x+s*(width*.5+.119),p*1.986,.235,self.h-.24,.483,
                          CHALK if white else 'a74c56',.624,PLASTER)
        self.slab(c,self.h-.077,w+.062,1.021,.812,'a14f55',.45,PLASTER)


    def court_ribbon(self):
        """Exact grid of the existing N building. Never bridge the empty void."""
        w,j=self.length,self.j
        if j in (3,5):
            n=max(2,round((w-2.)/1.72))
            span=(w-2.06)/n
            for row in range(4):
                y=(row+.52)*self.pitch-.06
                for k in range(n):
                    x=1.03+(k+.5)*span
                    self.window(x,y,span-.079,2.211,.404,row,k,2,1,.181)
                self.slab(w*.5,y-1.153,w-2.03,.136,.371,LIME,.327)
        elif j==4:
            for row in range(4):
                for k in range(18):
                    x=.04+(k+.5)*24.92/18
                    self.window(x,.28+(row+.5)*15.97/4,24.92/18-.093,3.508,
                                .378,row,k,2,1,.192,False)


def north_bay(o):
    """Photo 32, recess into the white projecting conference-room frame."""
    f=Skin(o,0,[(-331.62,-579.395),(-331.62,-570.533)])
    for k in range(6):
        x=.01+(k+.5)*8.82/6
        for row in range(4):
            y=3.54+(row+.5)*7.58/4
            f.window(x,y,8.82/6-.08,7.58/4-.093,.686,row,k,2,1,.235,False)
    # Northern return starts above the open column bay.
    f=Skin(o,0,[(-334.54,-616.),(-334.54,-604.9)])
    for k in range(6):
        for row in range(6):
            x=(k+.5)*11.1/6
            y=4.59+(row+.5)*(14.72-4.59)/6
            f.window(x,y,11.1/6-.078,(14.72-4.59)/6-.085,.389,row,k,2,1,.164,False)


def enhance(o,i):
    """Append one visual, collision-free child to each covered building."""
    i=int(i)
    if i==FOOD:
        import dining_hall
        return dining_hall.detail(o)
    if i==ACTIVITY:
        import activity_hall
        return activity_hall.detail(o)
    if i==GYM:
        import ball_hall
        return ball_hall.detail(o)
    if i==NORTH:
        if 'entrance_xyz' in o:return None  # Rebuilt shell includes its glazing grid.
        import ning_details
        return ning_details.detail(o)
    if i not in TARGETS:return None
    assert o['kind']=='building' and o['id']==str(i)
    corners=list(orient(B[i].simplify(.35),1).exterior.coords)
    x,y,z=o['pos']
    rec=node('front5-'+str(i),o['name']+' · 临街立面',x,z,'detail')
    rec.update(pos=list(o['pos']),parent_id=str(i),fits={},walls=[])
    for j in range(len(corners)-1):
        w=Skin(o,j,corners)
        length=len(rec['verts'])
        if i in (SEVEN,EIGHT,NINE,TEN,ELEVEN):
            import residence_skin
            if residence_skin.returns(o,w,i):
                rec['walls'].append(j)
                continue
        def fitted(key,q,wide):
            estimate=fit(SEAMS[key])
            w.fitted_bays(estimate['bays'],q,wide)
            rec['fits'][key]=dict(wall=j,pitch=w.length/estimate['bays'],**estimate)
        if i==FOOD:
            w.eatery()
        elif i in (TEN,ELEVEN):
            w.west_dorm(i==TEN)
            if i==TEN and j==2:
                estimate=fit(SEAMS['10S'])
                rec['fits']['10S']=dict(wall=j,pitch=w.length/estimate['bays'],**estimate)
        elif i==ACTIVITY:
            w.activity()
        elif i==GYM:
            w.gym()
        elif i==NORTH:
            w.court_ribbon()
        elif i in (EIGHT,NINE):
            if j==8:
                fitted('8S' if i==EIGHT else '9S',.688,(3,8,13))
            if j in (3,7):
                w.blank_end(j==7,.712)
            if j in (0,1,2,9,10):
                w.returns((.698 if i==NINE else .494) if j not in (1,9) else .765)
        elif i==SEVEN:
            if j==23:fitted('7SE',.489,(3,7))
            if j==26:fitted('7SW',.489,(1,5,9))
            if j in (0,8):w.returns(.456)
        elif i in (THREE,FOUR):
            if j in ((0,2) if i==THREE else (6,)):
                w.returns(.488,4,'e5d5bb')
            if i==THREE and j in (1,3):
                w.two_tone(j==1)
                if j==1:
                    estimate=fit(SEAMS['3S'])
                    rec['fits']['3S']=dict(wall=j,pitch=w.length/estimate['bays'],**estimate)
            if i==FOUR and j==7:
                w.returns(.484,14)
            if i==FOUR and j in (1,3,5):
                w.dorm4()
        if len(rec['verts'])>length:rec['walls'].append(j)
    if i==NORTH:north_bay(o)
    assert rec['verts'] and not rec['solids'] and rec['pos']==o['pos']
    return rec


if __name__=='__main__':
    import blocks,buildkit as bk
    count=0
    windows=0
    for key,xs in SEAMS.items():
        assert max(np.diff(xs))<3*min(np.diff(xs)) and fit(xs)['row_rms_px']<5.,key
    for i in sorted(TARGETS):
        blocks.building(i,B[i])
        o=bk.nodes[-1]
        before=len(o['verts'])
        v=enhance(o,i)
        a=np.array(v['verts'])
        assert a.shape[1]==12 and np.isfinite(a).all() and len(o['verts'])==before
        assert ((a[:,10:]>=0)&(a[:,10:]<=1)).all()
        count+=len(a)//3
        panes=a[np.rint(a[:,9]*255).astype(int)==PANE]
        if len(panes):
            assert len(panes)%6==0
            uv=panes[:,10:].reshape(-1,6,2)
            assert np.all(uv.min(axis=1)==0) and np.all(uv.max(axis=1)==1)
            windows+=len(uv)
        assert v['parent_id']==o['id'] and v['kind']=='detail'
        if i==NORTH:
            # Nothing inside the central opening, even on gallery level.
            centres=a[:,:3]+np.asarray(o['pos'])
            assert not np.any((centres[:,0]>-386)&(centres[:,0]<-326)&(centres[:,2]>-600)&(centres[:,2]<-585))
        print(i,'triangles',len(a)//3,'walls',v['walls'],'measurements',v['fits'])
    print('Detail groups:',len(TARGETS),'triangles:',count,'individually mapped room panes:',windows)
