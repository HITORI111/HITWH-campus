"""Glazed entrance pairs and pocket leaves. Mesh names identify reusable templates."""
from .model import *

def make(m):
    assert m.T==(0.,0.,0.,0.)
    done=set()
    for info in m.doors+[dict(width=m.entry[0],height=m.entry[1],style='entrance')]:
        h=info['height'];style=info['style']
        single=info['width']<1.275 and style!='glass'
        info['single']=single
        w=info['width'] if single else info['width']*.5
        template='leaf.'+style+('.s' if single else '.p')+'.%.4f.%.4f'%(w,h)
        info['mesh']=template
        if style=='entrance':m.entrance_template=template
        if template in done:continue
        done.add(template)
        glass=style in ('entrance','glass')
        trim=STEEL if glass else '574333' if style=='oak' else '434e55'
        panel='a9784d' if style=='oak' else '557b96' if style=='blue' else 'b6b9ad'
        k=WOOD if style=='oak' else LINEN
        for sign in ([1] if single else [-1,1]):
            with m.group(template+('.l' if sign<0 else '.r')):
                for s in (-1,1):
                    m.b((w/2-.034)*s,0,h/2,.064,.067,h,trim,ALU)
                m.b(0,0,.06,w,.068,.12,trim,ALU)
                m.b(0,0,h-.044,w,.068,.088,trim,ALU)
                if single:
                    m.b(0,0,h*.5,w-.09,.049,h-.161,panel,k)
                    for side in (-1,1):
                        m.b(0,side*.033,.146,w-.143,.014,.096,SILVER,ALU)
                        if style=='blue':
                            m.b(0,side*.03,h-.41,.411,.038,.394,STEEL,ALU)
                            m.b(0,side*.056,h-.41,.34,.02,.32,'97aeb2',ALU)
                            for j in range(5):m.b(0,side*.048,h-.151-j*.029,w*.387,.018,.012,TRIM,ALU)
                        m.b(-w*.362,side*.047,1.053,.094,.047,.219,STEEL,ALU)
                        m.b(-w*.362+.071,side*.086,1.092,.196,.054,.046,SILVER,ALU)
                    continue
                if glass:
                    m.b(0,0,h*.5+.026,w-.11,.018,h-.194,'86b8c2',GLASS)
                    m.b(0,0,1.143,w-.09,.031,.072,'c3d8d5',ALU)
                    m.b(0,0,1.065,w-.09,.031,.015,'e7eded',ALU)
                else:
                    m.b(0,0,.724,w-.11,.054,1.228,panel,k)
                    m.b(0,0,(h+1.219)*.5,w-.11,.038,h-1.418,'9eb1b0',ALU)
                    m.b(0,0,(h+1.219)*.5,w-.213,.043,h-1.543,'96afb2',GLASS)
                    m.b(0,0,h-.133,w-.11,.058,.094,panel,k)
                    m.b(0,0,1.335,w-.11,.061,.091,trim,ALU)
                    for d in (-1,1):
                        m.b(0,.029*d,.745,w-.246,.012,.951,'ba8b54' if style=='oak' else '759199',k)
                        m.b(0,.04*d,.223,w-.137,.016,.156,SILVER,ALU)
                for d in (-1,1):
                    x=-sign*(w/2-.127)
                    for y in [1.,1.36]:m.b(x,.044*d,y,.033,.047,.041,SILVER,ALU)
                    m.b(x,.062*d,1.181,.033,.032,.439,BRASS if style=='oak' else SILVER,ALU)
