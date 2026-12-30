shader_type spatial;
render_mode cull_disabled,blend_mix,unshaded;
#include "res://scripts/campus_color.gdshaderinc"
uniform sampler2D levels:filter_linear,repeat_disable;
uniform sampler2D scenery:filter_linear,repeat_disable;
uniform vec4 area;
uniform vec3 traits;
uniform float season=1.;
uniform float night=0.;
uniform float seconds=0.;
uniform vec4 rings[8];
uniform vec4 tracks[4];
uniform bool use_mirror=false;
uniform vec3 mirror_position;
uniform vec3 mirror_forward;
uniform vec3 mirror_up;
uniform vec3 mirror_right;
uniform vec2 projection_scale;
varying vec3 position;
float hash(vec2 p){
 vec3 v=fract(p.xyx*vec3(.113,.097,.037));
 v+=dot(v,v.zyx+19.13);
 return fract((v.x+v.y)*v.z);
}
float noise2(vec2 p){
 vec2 a=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(hash(a),hash(a+vec2(1.,0.)),f.x),mix(hash(a+vec2(0.,1.)),hash(a+1.),f.x),f.y);
}
void vertex(){
 position=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 vec2 p=position.xz;
 vec3 info=texture(levels,(p-area.xy)/area.zw).rgb;
 float depth=3.*info.r;
 float shore=14.*info.g;
 float winter=step(2.5,season);
 float frost=winter*mix(1.-smoothstep(.82,1.515,depth),1.,traits.x);
 float dist=distance(position,CAMERA_POSITION_WORLD);
 float near=1.-smoothstep(58.,161.,dist);
 float sun=1.-night;
 float tt=seconds;
 // Several incommensurate waves. Use their analytic derivatives and
 // a band-limited capillary component for smooth normal reconstruction.
 vec2 q=mat2(vec2(.867,.498),vec2(-.498,.867))*p;
 float broad=noise2(q*.24+vec2(.077,-.033)*tt);
 float s1=dot(q,vec2(1.747,3.891))+1.81*tt+2.79*broad;
 float s2=dot(q,vec2(-4.182,6.37))-2.40*tt+broad;
 float wrinkle=noise2(q*vec2(1.92,3.54)+.277*tt);
 vec2 tilt=vec2(.25,.75)*cos(s1)*.022+vec2(.735,-.53)*cos(s2)*.014;
 tilt+=near*vec2(.64,1.)*(wrinkle-.5)*.086;
 tilt+=vec2(.211,-1.)*sin(q.y*18.5+2.27*tt-1.51*q.x+6.*wrinkle)*.0128*near;
 tilt+=vec2(.72,.51)*(broad-.43)*.071;
 float foam=0.;
 float body_shadow=0.;
 if(near>.001){
    for(int j=0;j<8;j++){
        float age=seconds-rings[j].z;
        if(age<.0||age>3.4||rings[j].w<.003)continue;
        vec2 delta=p-rings[j].xy;
        float radius=length(delta);
        float k=radius-age*1.289;
        float wave=exp(-k*k*5.)*(1.-smoothstep(.27,3.4,age))*rings[j].w;
        tilt+=delta/(.15+radius)*cos(k*22.)*.145*wave;
        foam+=wave*smoothstep(.52,1.,cos(k*27.))*.12;
    }
    if(traits.y>.5){
        for(int j=0;j<4;j++){
            vec2 d=tracks[j].zw;
            float speed=length(d);
            vec2 local=p-tracks[j].xy;
            vec2 axis=speed>.022?d/speed:vec2(.4,.9165);
            float span=dot(local,axis);
            float side=dot(local,vec2(axis.y,-axis.x));
            vec2 base=vec2(span-.019,side);
            float radius=length(base/vec2(.524,.274));
            body_shadow+=.81*exp(-radius*radius*1.14)+.08*exp(-radius*.397);
            if(speed<.022)continue;
            d=axis;
            float bow=sin(radius*27.+tt*.837)*exp(-7.*abs(radius-1.13));
            tilt+=vec2(d.y,-d.x)*sign(side)*bow*.098;
            foam+=.086*abs(bow);
            float back=-dot(local,d);
            if(back<0.||back>4.91)continue;
            float spread=dot(local,vec2(d.y,-d.x));
            float line=abs(spread)-(.214+back*.328)+.046*sin(back*5.37+tt);
            float theta=line*27.+tt*1.55-back*2.312+sin(local.x*7.+tt-.13)*.514;
            float wave=(1.-smoothstep(.02,.472,abs(line)))*smoothstep(.08,.38,back)*
                       (1.-smoothstep(.28,3.027,back))*min(1.,speed*1.85);
            tilt+=(d*.32+vec2(d.y,-d.x)*sign(spread))*.109*sin(theta)*wave;
            foam+=max(0.,cos(theta))*wave*.094;
        }
    }
 }
 tilt*=1.-.957*frost;
 vec3 N=normalize(vec3(tilt.x,1.,tilt.y));
 vec3 to_eye=normalize(CAMERA_POSITION_WORLD-position);
 vec3 bounce=reflect(-to_eye,N);
 float glance=clamp(dot(N,to_eye),0.,1.);
 float fresnel=.109+.783*pow(1.-glance,3.42);
 vec3 zenith=mix(vec3(.536,.763,.912),vec3(.031,.097,.233),night);
 vec3 sky=zenith*(1.-.42*smoothstep(.11,.9,bounce.y));
 float edge=1.-smoothstep(1.12,8.1,shore);
 vec3 tree=mix(vec3(.037,.132,.056),vec3(.139,.29,.091),broad);
 if(season>1.5)tree=mix(vec3(.237,.126,.058),vec3(.663,.441,.096),broad);
 if(season>2.5)tree=vec3(.216,.227,.247);
 vec3 reflection=mix(sky,tree*(1.-.766*night),clamp(edge*.84+.364-bounce.y,0.,.894));
 if(use_mirror){
    vec3 rel=position-mirror_position;
    float front=dot(rel,mirror_forward);
    vec2 coord=vec2(dot(rel,mirror_right),dot(rel,mirror_up))/max(.01,front)*projection_scale+.5;
    coord+=vec2(tilt.x+tilt.y*.24,tilt.y)*(.278+.148*glance);
    float visible=smoothstep(.02,.094,min(min(coord.x,1.-coord.x),min(coord.y,1.-coord.y)));
    visible*=step(.1,front);
    vec3 scene=texture(scenery,clamp(coord,vec2(.006),vec2(.994))).rgb;
    scene=pow(max(scene,vec3(.001)),vec3(1.68));
    reflection=mix(reflection,scene,visible*.963);
 }
 vec3 shallow=mix(vec3(.108,.166,.092),vec3(.196,.223,.055),traits.y);
 vec3 deeper=mix(vec3(.011,.089,.077),vec3(.096,.14,.017),traits.y);
 vec3 color=mix(shallow,deeper,smoothstep(.01,1.97,depth));
 color*=.777+.388*broad+.131*wrinkle;
 color*=mix(.784,1.,smoothstep(.47,3.,shore));
 float wash=(.103+.526*fresnel)*(1.-.265*traits.y);
 color=mix(color,reflection*vec3(.508,.611,.678),wash);
 color+=vec3(.031,.047,.008)*traits.y*sun;
 color+=foam*vec3(.42,.515,.544);
 // Distant lotus cover continues beyond the individual stereoscopic pads.
 if(traits.x>.5 && season<2.5){
    float turnon=smoothstep(69.,111.,dist);
    float lily=smoothstep(.42,.81,info.b+.41*(wrinkle-.45));
    color=mix(color,mix(vec3(.071,.193,.041),vec3(.345,.478,.117),wrinkle),turnon*lily*.92);
 }
 vec3 light=normalize(vec3(.499,.583,.647));
 float fire=pow(max(0.,dot(bounce,light)),552.);
 float glitter=(.63+.87*wrinkle)*fire*sun;
 // The submerged floor and its visible ice strip use the same thresholds.
 if(winter>.5){
    float grain=noise2(p*.657);
    float snow=smoothstep(.12,.634,grain-.35*depth+.08*broad);
    if(traits.x>.5)snow=.917+.057*grain+.021*noise2(p*2.437);
    vec3 ice=mix(mix(vec3(.232,.307,.334),reflection,.38),vec3(.702,.808,.885),snow);
    ice*=.89+.082*grain+.062*noise2(p*6.1);
    color=mix(color,ice,frost);
    fresnel=mix(fresnel,.194,frost);
 }
 NORMAL=normalize(mat3(VIEW_MATRIX)*N);
 ROUGHNESS=.168+.093*wrinkle+.432*frost;
 SPECULAR=.374;
 color+=reflection*(.026+.058*fresnel)*(1.-frost*.84);
 color+=vec3(1.,.886,.663)*glitter*.649*(1.-frost*.87);
 color*=1.-min(.84,body_shadow);
 ALBEDO=campus_output(color*mix(1.06,.205,night));
 ALPHA=clamp(.662+.249*smoothstep(.03,1.22,depth)+.207*fresnel+frost,.64,.998);
}
