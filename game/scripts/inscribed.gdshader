shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://scripts/campus_color.gdshaderinc"
uniform sampler2D inscription : filter_linear_mipmap, repeat_disable;
uniform float season=1.;
uniform float dark=0.;
varying vec3 local;
varying vec3 sn;
float hash(vec2 p) {
    vec3 k=fract(p.xyx*.1031);
    k+=dot(k,k.yzx+33.33);
    return fract((k.x+k.y)*k.z);
}
float noise(vec2 p){
    vec2 i=floor(p),a=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),mix(hash(i+vec2(0,1)),hash(i+1.),a.x),a.y);
}
void vertex(){
    local=VERTEX;
    sn=NORMAL;
}
void fragment(){
    vec2 q=local.xy+vec2(.202,.612)*local.z;
    vec2 grain=mat2(vec2(.92,.36),vec2(-.36,.92))*q;
    float amt=noise(grain*1.74+4.1)*.62+.38*noise(grain*4.76);
    float mineral=noise(grain*vec2(6.7,2.64)+.42*amt);
    float fleck=noise(grain*42.)*.34+.27*noise(grain*85.)+.39*noise(grain*164.);
    float texture_lod=1.-smoothstep(.012,.075,length(fwidth(q)));
    float streak=abs(noise(grain*vec2(7.23,1.65)+.44*amt+.3*mineral)-.53);
    vec3 c=mix(vec3(.411,.195,.076),vec3(.896,.648,.372),.75*amt+.25*mineral);
    float band=smoothstep(.02,.084,streak);
    c*=.889+.124*band+.08*mineral;
    c=mix(c,vec3(.18,.116,.089),smoothstep(.61,.81,fleck)*texture_lod*.72);
    c=mix(c,vec3(.896,.854,.765),(1.-smoothstep(.18,.369,fleck))*texture_lod*.61);
    c*=1.+.43*texture_lod*(.5-fleck);
    c*=mix(vec3(.65,.503,.34),vec3(1.),smoothstep(-.23,1.13,local.y+.22*(mineral-.5)));
    float face=smoothstep(.28,.77,sn.z);
    float ink=texture(inscription,UV).r;
    float w=clamp(.56*fwidth(ink),.021,.234);
    float glyph=face*smoothstep(.5-w,.5+w,ink);
    float rim=smoothstep(.225,.464,ink)*face;
    float cavity=.0049*rim+.011*glyph;
    float depth=-cavity+.00081*(fleck-.5)*texture_lod+.003*amt+.0014*band;
    vec3 normal=normalize(NORMAL);
    vec3 sx=dFdx(VERTEX),sy=dFdy(VERTEX);
    vec3 a=cross(sy,normal),b=cross(normal,sx);
    float det=dot(sx,a);
    vec3 bump=sign(det)*(a*dFdx(depth)+b*dFdy(depth))/max(abs(det),.00000031);
    NORMAL=normalize(normal-clamp(bump,vec3(-.62),vec3(.62)));
    c*=1.-.225*rim;
    c=mix(c,vec3(.52,.013,.019)*(.79+.29*amt+.12*mineral),glyph);
    if(season>2.5)c=mix(c,vec3(.833,.877,.923),smoothstep(.24,.65,sn.y+fleck*.148));
    ALBEDO=campus_output(c);
    ROUGHNESS=.785-.175*glyph+.053*(1.-fleck);
    SPECULAR=.31;
}
