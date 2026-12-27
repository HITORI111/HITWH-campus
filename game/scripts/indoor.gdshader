shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
uniform mat4 to_room;
uniform vec4 limits;
uniform vec4 elevation;
uniform float decks;
uniform sampler2D baked : filter_linear, repeat_disable;
uniform float dark = 0.;
uniform float season = 1.;
uniform bool full = true;
varying vec3 p;
varying vec3 n;
varying vec3 eye;
varying flat float kind;

void vertex(){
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
    float direct=.865+dot(face,normalize(vec3(-.56,.88,.315)))*.198+.091*face.y;
    energy*=ambient*direct;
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
        // Frosted windows admit cool light, with blurred canopy and sky beyond.
        vec2 t=uv+vec2(aim.x+aim.z,aim.y)*1.35;
        float row=mist(t*vec2(.29,.48))*.54+mist(t*1.66)*.31+mist(t*5.92)*.15;
        float green=smoothstep(.35,.68,row+.416-h*.197);
        vec3 tree=season>2.5 ? vec3(.763,.811,.83):season>1.5?vec3(.775,.663,.374):vec3(.545,.702,.495);
        c=mix(mix(vec3(1.08,1.1,1.08),vec3(.725,.885,1.04),smoothstep(.8,4.11,h)),tree,.579*green);
        c=mix(c,vec3(.146,.213,.281)+vec3(.23,.195,.114)*pow(row,4.),dark);
        c+=.055*edge;
    }else{
        float highlight=.0;
        if(kind==1. || kind==12.){
            vec2 grid=uv*(kind==12.?vec2(3.333,3.333):vec2(1.383,1.383));
            c*=.986+.03*hash(floor(grid))-.224*grout(grid,.0041)+micro*.03;
            highlight=(.058+.16*edge)*(.22+.78*lamp+.59*sky);
        }else if(kind==2.){
            vec2 g=uv*vec2(4.91,68.7);
            float grain=mist(g+vec2(.5,2.8*mist(uv*4.)));
            c*=(.937+.126*grain+.078*micro+.065*(cloud-.5));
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
            c*=.967+.092*micro+.047*mist(uv*12.);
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
    ALBEDO=pow(max(vec3(.0),c),vec3(2.2));
}
