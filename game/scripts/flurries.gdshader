shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,shadows_disabled;
uniform float dusk=0.;
uniform float intensity=.52;
uniform float shelter=1.;
varying flat float glow;
varying flat float blur;
vec3 rnd(float i){
    vec3 p=fract(vec3(i)*vec3(.11319,.10313,.09731));
    p+=dot(p,p.yzx+27.17);
    return fract((p.xxy+p.yzz)*p.zyx);
}
void vertex(){
    // Fixed particles wrap at the outer edge of a world-aligned cell.
    // An observer can pass a flake without dragging a screen overlay.
    float i=float(INSTANCE_ID)+.931;
    vec3 a=rnd(i),b=rnd(i+31.82);
    vec3 size=vec3(22.,16.,22.);
    vec3 eye=CAMERA_POSITION_WORLD;
    float t=TIME;
    float fall=.795+b.y*.974;
    float drift=.21+.491*a.z;
    vec3 here=a*size;
    here+=vec3(t*drift+.426*sin(t*.837+a.x*27.)+.19*cos(t*.493+b.z*6.),-fall*t,t*.156+.331*cos(t*.711+b.x*24.));
    vec3 d=mod(here-eye+.5*size,size)-size*.5;
    float dist=length(d);
    float fade=(1.-smoothstep(7.493,10.77,dist))*smoothstep(.364,1.024,dist);
    fade*=1.-smoothstep(6.83,7.94,abs(d.y));
    glow=fade*(.521+.373*b.x)*shelter*min(1.,intensity*1.833);
    glow*=.777+.223*b.z;
    blur=1.-smoothstep(1.215,3.59,dist);
    float w=(.0042+.013*a.y*a.y+dist*.00116)*(1.+1.324*blur);
    vec4 point=VIEW_MATRIX*vec4(eye+d,1.);
    vec2 q=VERTEX.xy*w;
    q.y*=1.+.54*fall;
    q.x-=q.y*.192;
    point.xy+=q;
    if(glow<.021)point.xy=vec2(4000.);
    POSITION=PROJECTION_MATRIX*point;
}
void fragment(){
    vec2 p=UV*2.-1.;
    float opacity=1.-smoothstep(.12,.935,dot(p,p));
    ALBEDO=mix(vec3(.986,1.,1.046),vec3(.546,.656,.812),dusk);
    ALPHA=opacity*glow*(1.-.497*blur);
}
