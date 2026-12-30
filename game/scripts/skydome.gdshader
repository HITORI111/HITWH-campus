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
 vec3 horizon=mix(vec3(.443,.748,1.021),vec3(.055,.079,.16),dark);
 vec3 zenith=mix(mix(vec3(.039,.214,.562),vec3(.267,.47,.608),snow),vec3(.004,.008,.033),dark);
 vec3 c=mix(horizon,zenith,1.-exp(-3.75*h));
 // A lit rim and a soft lower deck share the same warped cloud field.
 // Keep the distant layer faint where the projection meets the horizon.
 vec2 a=dir.xz/(h+.125)*2.16;
 a+=.32*(vec2(n(a*.86),n(a*.76+12.))-.5);
 vec2 b=mat2(vec2(.8,.6),vec2(-.6,.8))*a;
 float g=.49*n(a)+.256*n(b*2.31)+.144*n(a*4.91)+.073*n(b*10.6)+.037*n(a*23.);
 float altitude=smoothstep(.033,.231,h);
 float edge=smoothstep(.545,.568,g);
 float body=smoothstep(.558,.608,g);
 float clouds=altitude*(.29*edge+.71*body);
 float tint=smoothstep(.528,.732,g-.13*n(b*2.31+vec2(.0,.36))+.087*n(b*8.1));
 vec3 vapour=mix(vec3(.625,.751,.917),vec3(1.23,1.179,1.081),tint);
 vapour+=vec3(.21,.184,.132)*edge*(1.-body);
 c=mix(c,mix(vapour,vec3(.085,.115,.21),dark),clouds*.91);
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
