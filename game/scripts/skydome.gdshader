shader_type sky;
render_mode disable_fog;
#include "res://scripts/campus_color.gdshaderinc"
uniform float dark=0.;
uniform float season=1.;
uniform vec3 sun_axis=vec3(.43,.59,.69);
float rand(vec2 p){vec3 k=fract(p.xyx*.1031);k+=dot(k,k.yzx+33.33);return fract((k.x+k.y)*k.z);}
float n(vec2 v){
 vec2 p=floor(v); vec2 f=smoothstep(vec2(0.),vec2(1.),fract(v));
 return mix(mix(rand(p),rand(p+vec2(1.,0.)),f.x),mix(rand(p+vec2(0.,1.)),rand(p+vec2(1.)),f.x),f.y);
}
void sky(){
 vec3 dir=EYEDIR;
 float h=max(.0,dir.y);
 float snow=step(2.5,season);
 vec3 horizon=mix(vec3(.289,.64,.961),vec3(.055,.079,.16),dark);
 vec3 zenith=mix(mix(vec3(.021,.171,.561),vec3(.267,.47,.608),snow),vec3(.004,.008,.033),dark);
 vec3 c=mix(horizon,zenith,1.-exp(-3.75*h));
 vec2 a=dir.xz/(h+.07)*1.8;
 float g=n(a)*.5+n(a*2.2)*.26+n(a*4.7)*.14+n(a*10.6)*.07+n(a*19.)*.03;
 float clouds=smoothstep(.547,.706,g)*smoothstep(.034,.275,h);
 float thin=smoothstep(.55,.76,n(a*vec2(2.77,1.3)+.31*g)*.59+n(a*vec2(7.1,4.22))*.34+.098*n(a*18.));
 clouds=clamp(clouds*.821+thin*.342*smoothstep(.04,.259,h),0.,1.);
 c=mix(c,mix(vec3(1.08,1.08,1.07),vec3(.085,.115,.21),dark),clouds*.81);
 if(snow>.5){
    vec3 white=mix(vec3(.793,.834,.926),vec3(.301,.378,.565),smoothstep(.0,.988,h));
    white*=.884+.137*g+.093*clouds;
    c=mix(c,white*(1.-dark*.924),.823);
 }
 float glow=max(dot(dir,normalize(sun_axis)),0.);
 c+=pow(glow,12.)*mix(vec3(.5,.4,.28),vec3(.12,.15,.25),dark);
 c+=mix(vec3(2.19,2.04,1.83),vec3(.64,.754,.997),dark)*smoothstep(.99959,.99993,glow);
 if(dark>.5) {
    // Sparse pinpoints with limited energy as the ray approaches the horizon.
    vec2 stars=dir.xz/(1.+dir.y)*137.;
    vec2 cell=floor(stars);
    float choice=rand(cell);
    vec2 local=fract(stars)-.24-.52*vec2(rand(cell+.81),rand(cell-.38));
    float halo=exp(-dot(local,local)*164.);
    c+=step(.968,choice)*halo*smoothstep(.065,.365,h)*(1.-clouds)*vec3(.38,.423,.51);
 }
 COLOR=campus_output(c);
}
