shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
uniform mat4 to_room;
uniform vec4 limits;
uniform vec4 elevation;
uniform float decks;
uniform float story_pitch=0.;
uniform sampler2D baked : filter_linear, repeat_disable;
uniform float dark = 0.;
uniform float season = 1.;
uniform bool full = true;
uniform bool aged = false;
uniform bool dining = false;
uniform float repeat_height=0.;
varying vec3 part;
uniform vec3 reading = vec3(0.,-100.,0.);
varying vec3 p;
varying vec3 n;
varying vec3 eye;
varying flat float kind;

void vertex(){
    part=VERTEX;
    vec4 w = MODEL_MATRIX*vec4(VERTEX,1.);
    p = (to_room*w).xyz;
    n = normalize(mat3(to_room)*MODEL_NORMAL_MATRIX*NORMAL);
    eye = mat3(to_room)*(CAMERA_POSITION_WORLD-w.xyz);
    kind = round(COLOR.a*255.);
}

float hash(vec2 u){
    vec3 h=fract(u.xyx*vec3(.1031,.103,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float mist(vec2 u){
    vec2 i=floor(u);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(u));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
float grout(vec2 uv,float thickness){
    vec2 a=abs(fract(uv+.5)-.5);
    vec2 g=max(.0005*vec2(1.),fwidth(uv));
    vec2 b=(1.-smoothstep(vec2(thickness)-.52*g,vec2(thickness)+.52*g,a))*min(vec2(1.),vec2(2.*thickness)/g);
    return max(b.x,b.y);
}
void fragment(){
    vec3 face=normalize(n);
    vec3 aim=normalize(eye);
    if (dot(face,aim)<0.)face=-face;
    vec3 side=abs(face);
    vec2 uv=side.y>.68 ? p.xz : side.x>side.z ? p.zy : p.xy;
    float level=p.y>=elevation.w-.081 ? 3.:p.y>=elevation.z-.081 ? 2.:p.y>=elevation.y-.081 ? 1.:0.;
    float h=p.y-elevation[int(level)];
    if(story_pitch>0. && p.y>=elevation.y-.081){
        level=clamp(1.+floor((p.y-elevation.y+.081)/story_pitch),1.,decks-1.);
        h=p.y-elevation.y-(level-1.)*story_pitch;
    }
    if(repeat_height>.01)h=mod(h+.074,repeat_height)-.074;
    vec2 chart=clamp((p.xz*vec2(1.,-1.)-limits.xy)/limits.zw,vec2(.002),vec2(.998));
    vec3 light=texture(baked,vec2(chart.x,(chart.y+level)/decks)).rgb;
    vec3 c=COLOR.rgb;
    float facing=max(0.,dot(face,aim));
    float edge=pow(1.-facing,3.);
    float sky=light.b*(1.-dark);
    float near_field=(1.-smoothstep(7.,31.,length(eye)))*float(full);
    float micro=(hash(floor(uv*398.))-.5)*near_field;
    float cloud=mist(uv*1.67);
    float lamp=light.g;
    vec3 energy=mix(vec3(.734,.751,.782),vec3(.64,.633,.613),dark)+lamp*vec3(.211,.192,.152)+sky*vec3(.20,.244,.294);
    float ambient=1.-light.r*(.094+.518*exp(-max(0.,h)*1.72));
    vec3 desk=p-reading;
    float beam=1.-smoothstep(.03,1.28,length(desk*vec3(1.13,.9,1.13)));
    energy+=vec3(.78,.544,.267)*beam*max(.0,.33-.67*desk.y);
    float direct=.835+dot(face,normalize(vec3(-.56,.88,.315)))*.198+.091*face.y;
    // Low pools of light, with contact darkening at the floor and the top
    // of the wainscot. Keep the same white point as the outdoor summer sun.
    energy*=ambient*direct;
    energy*=1.-.19*light.r*exp(-abs(h)*3.8);
    energy+=sky*vec3(.093,.084,.042)*(.42+.58*face.y);
    energy*=mix(vec3(1.031,1.008,.963),vec3(1.057,.99,.908),dark);

    if (kind==5.){
        c*=vec3(1.32,1.35,1.42);
    }else if(kind==16.){
        c=mix(vec3(1.09,1.128,1.20)*(.96+.065*cloud),vec3(.23,.335,.478),dark);
    }else if(kind==17.){
        // Painted aluminium baffles under the atrium balcony.
        float band=grout(uv*vec2(5.6,.001)+.137,.147);
        c=energy*(c*(1.-.568*band)+.075*(1.-band));
    }else if(kind==18.){
        vec2 g=uv*1.226;
        c*=energy*(1.-.242*grout(g,.004)+micro*.034);
        vec3 reflected=reflect(-aim,face);
        vec2 lum=reflected.xz/max(.075,abs(reflected.y));
        vec2 stain=p.xz+lum*4.56;
        vec2 pattern=fract(stain/2.92+.5)-.5;
        float speck=1.-smoothstep(.007,.075,length(pattern));
        float glare=1.-smoothstep(.0,13.,length(p.xz+lum*17.2-vec2(0.,-29.52)));
        c+=(.196*glare+.192*speck)*ambient+.119*edge;
    }else if(kind==6.){
        // Receding courtyard and nearer foliage move at different depths.
        // The glazing shows a proxy, not a survey of the opposite buildings.
        vec2 sight=vec2(dot(aim,vec3(face.z,0.,-face.x)),aim.y)/max(.24,facing);
        vec2 far_uv=uv-sight*28.;
        vec2 tree_uv=uv-sight*8.4;
        float horizon=far_uv.y;
        vec3 yard=mix(vec3(.61,.677,.51),vec3(.726,.77,.716),step(.72,fract(far_uv.x*.061)));
        c=mix(yard,mix(vec3(.99,1.031,1.06),vec3(.57,.766,.947),smoothstep(2.,32.,horizon)),smoothstep(-.5,.3,horizon));
        float roof=8.+8.*hash(vec2(floor(far_uv.x/28.),.5));
        vec2 win=abs(fract(far_uv/vec2(3.35,3.64))-.5);
        float frame=1.-smoothstep(.19,.276,max(win.x,win.y));
        float block=smoothstep(.25,1.,horizon)*(1.-smoothstep(roof,roof+.32,horizon))*smoothstep(.049,.064,fract(far_uv.x/28.));
        vec3 housing=mix(vec3(.922,.913,.847),vec3(.433,.562,.629),frame);
        c=mix(c,housing,.86*block);
        float crown=mist(tree_uv*.317)*.58+mist(tree_uv*1.76)*.272+mist(tree_uv*5.7)*.148;
        float mask=smoothstep(.39,.65,crown)*smoothstep(-2.,1.,tree_uv.y)*(1.-smoothstep(3.,10.,tree_uv.y));
        vec3 tree=season>2.5?vec3(.784,.844,.852):season>1.5?vec3(.85,.664,.318):vec3(.397,.61,.31);
        c=mix(c,tree*(.59+.743*crown),mask);
        c=mix(c,vec3(.127,.173,.239)+vec3(.66,.48,.259)*block*frame*step(.708,hash(floor(far_uv/3.5))),dark);
        c=mix(c,vec3(.713,.806,.84),.085+.197*edge);
    }else{
        float highlight=.0;
        if(kind==1. || kind==12.){
            vec2 grid=uv*(kind==12.?vec2(3.333,3.333):vec2(1.383,1.383));
            c*=.986+.03*hash(floor(grid))-.224*grout(grid,.0041)+micro*.03;
            highlight=(.058+.16*edge)*(.22+.78*lamp+.59*sky);
        }else if(kind==2.){
            vec2 g=uv*vec2(4.91,68.7);
            float grain=mist(g+vec2(.5,3.3*mist(uv*4.)));
            c*=(.903+.184*grain+.048*micro+.072*(cloud-.5));
            highlight=.067*edge;
        }else if(kind==3.){
            c*=.92+.07*cloud+.032*micro;
            highlight=.16*edge+.10*smoothstep(.34,.85,facing)*(.5+lamp);
        }else if(kind==8.){
            c*=(1.-.274*grout(uv/.60,.0096))*(.979+.048*cloud);
            energy=vec3(.663,.675,.691)+light.g*vec3(.264,.247,.223)+.138*sky;
        }else if(kind==9.){
            c*=.953+.069*cloud+.072*micro+.042*(mist(uv*18.)-.5);
            highlight=.112*edge*(lamp+sky+.17);
        }else if(kind==10.){
            c*=1.-.383*grout(uv*vec2(12.,.001)+.3,.075);
        }else if(kind==11. || kind==4.){
            float threads=.5+.5*cos(uv.x*313.)*cos(uv.y*322.);
            c*=.925+.067*micro+.098*mist(uv*8.5)+.039*threads*near_field;
            if(kind==11.)c*=.979+.042*mist(uv*vec2(33.,6.));
            highlight=.094*edge;
        }else if(kind==13.){
            c*=.912+.169*cloud+.061*micro;
            highlight=.067*(mist(uv*vec2(.615,22.))+.2);
        }else if(kind==14.){
            energy=mix(energy,vec3(1.),.68);
        }else{
            c*=.984+.035*cloud+.041*micro;
        }
        c=c*energy+vec3(.936,.959,1.)*highlight*ambient;
    }
    if(dining){
        // Broad light pools stay fixed in the hall. Add a small stone grain
        // and the grazing reflection of ceiling strips to the existing finish.
        float stone=mist(uv*5.8)+.63*mist(uv*13.3+cloud*1.83)-.815;
        if(kind==1.){
            float seams=grout(uv*1.383,.005);
            c*=vec3(.977,.954,.913)*(.948+.074*stone-.104*seams);
            vec3 beamDir=reflect(-aim,face);
            vec2 overhead=p.xz+beamDir.xz*max(0.,3.68-h)/max(.18,beamDir.y);
            vec2 delta=abs(fract((overhead-vec2(3.793,-16.729))/vec2(5.54,3.2845)+.5)-.5);
            float gloss=exp(-dot(delta*vec2(9.,4.),delta*vec2(9.,4.)));
            c+=vec3(.105,.096,.078)*gloss*ambient*(.36+.64*edge)*near_field;
        }else if(kind==9.){
            c*=.956+.109*stone-.105*grout(uv*vec2(1.231,1.811),.004);
        }else if(kind==8.){
            c*=vec3(1.039,1.004,.95)*(.948+.028*stone);
        }
        if(kind!=5. && kind!=6.){
            c*=1.-.24*light.r*exp(-max(0.,h)*2.255);
            c+=vec3(.082,.036,.009)*lamp*c;
        }
    }
    if(aged && kind!=5. && kind!=6.) {
        float s=mist(uv*5.7)*.43+mist(uv*19.3)*.32+mist(uv*71.)*.17+.08*cloud;
        float grime=smoothstep(.28,.68,s);
        float shoe=1.-smoothstep(.0,.71,h);
        if(kind==0. && abs(face.y)<.19){
            // Painted lower wall, stained at the skirting and under the windows.
            float tide=1.-smoothstep(1.092,1.108,h+.018*(s-.5));
            c*=mix(vec3(.933,.886,.773),vec3(.523,.69,.676),tide);
            float low=exp(-2.38*max(0.,h-.133));
            float chips=smoothstep(.657,.792,s+.196*low+.096*(1.-smoothstep(.0,.139,abs(h-1.1))));
            c=mix(c,vec3(.567,.492,.382)*(.599+.551*cloud),chips*.68);
            c*=.822+.25*cloud-.22*low*grime;
            float crack=abs(mist(uv*vec2(2.1,1.13)+.032*mist(uv*11.5))-.41);
            c*=1.-.31*(1.-smoothstep(.001,.009,crack))*smoothstep(.52,.689,s);
        }else if(kind==2. || kind==19.){
            vec2 wood=side.y>.6 ? part.zx:side.x>.6 ? part.zy:part.xy;
            float stains=mist(wood*vec2(4.7,29.)+.21*cloud);
            float grain=mist(wood*vec2(6.,121.)+.063*cloud);
            c*=vec3(.909,.781,.668)*(.75+.227*stains+.106*grain+.073*cloud);
            float edge_wear=kind==19.?smoothstep(.151,.314,part.x+.114*(s-.5)):shoe*.69;
            float scratches=mist(wood*vec2(9.,130.)+.16*sin(wood.x*9.));
            c=mix(c,vec3(.883,.676,.43),.62*edge_wear*smoothstep(.36,.71,s));
            c*=1.-.27*grime*shoe-.135*smoothstep(.725,.886,scratches)*near_field;
        }else if(kind==3.){
            // Cream enamel worn through around welded joints and ladder rungs.
            float join=1.-smoothstep(.025,.19,min(abs(h-1.752),abs(h-.439)));
            float wear=s+.084*shoe+.064*join+.065*mist(uv*3.62)-.106*smoothstep(2.05,2.36,h);
            c*=vec3(.826,.819,.697)*(.75+.308*cloud);
            c=mix(c,vec3(.433,.345,.234),smoothstep(.705,.819,wear));
            c=mix(c,vec3(.256,.245,.207),smoothstep(.794,.91,wear));
        }else if(kind==9.||kind==1.||kind==12.){
            vec2 q=uv*1.99;
            float joint=grout(q,.003);
            float ring=mist(uv*vec2(2.91,1.763));
            float patch=mist(uv*1.19+.489*mist(uv*3.71));
            c*=.638+.269*patch+.117*ring+.084*s-.239*joint;
            c*=vec3(.989,.962,.889);
            c*=1.-.37*light.r*shoe-.29*smoothstep(.625,.817,s+light.r*.129);
            float scuff=mist(mat2(vec2(.823,.568),vec2(-.568,.823))*uv*vec2(7.,123.));
            c*=1.-.215*smoothstep(.705,.91,scuff)*smoothstep(.49,.712,ring);
        }else if(kind==8.) {
            float leak=mist(uv*1.236+.42*mist(uv*4.07));
            c*=vec3(.943,.909,.82)*(.914+.128*s-.125*smoothstep(.68,.82,leak));
        }else if(kind==11.){
            c*=vec3(.935,.918,.839)*(.798+.276*cloud);
        }else if(kind==4. && side.y<.32){
            c*=.878+.141*cloud-.24*shoe*grime;
            c=mix(c,vec3(.576,.509,.401),.6*smoothstep(.622,.807,s+.064*shoe));
        }else c*=.852+.123*cloud;
    }
    ALBEDO=pow(max(vec3(.0),c),vec3(2.2));
}
