shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform float aspect=2.;
float trace(float d,float radius){
    float w=max(.0007,fwidth(d)*.79);
    return 1.-smoothstep(radius-w,radius+w,abs(d));
}
float segment(vec2 v,vec2 b){
    return length(v-b*clamp(dot(v,b)/max(dot(b,b),.00001),0.,1.));
}
void fragment(){
    vec2 q=vec2(UV.x,1.-UV.y);
    vec2 p=(q-vec2(.764,.461))*vec2(aspect,1.);
    vec3 ink=vec3(.024,.174,.192);
    vec3 orange=vec3(.87,.232,.055);
    vec3 base=mix(vec3(.913,.926,.85),vec3(.81,.88,.833),q.x);
    if(q.y>.862)base=ink;
    if(q.y<.041)base=vec3(.089,.289,.289);
    if(abs(q.x-.055)<.007&&abs(q.y-.622)<.069)base=orange;
    float axes=max(trace(p.x,.0023)*step(abs(p.y),.354),trace(p.y,.0023)*step(abs(p.x),.354));
    base=mix(base,ink,.52*axes);
    base=mix(base,ink,trace(length(p)-.293,.005));
    float phase=TIME*.78;
    vec2 r=vec2(cos(phase),sin(phase))*.293;
    float dots=trace(segment(p-r,vec2(0.,-r.y)),.0027)*step(.48,fract(p.y*42.));
    dots+=trace(segment(p-r,vec2(-r.x,0.)),.0027)*step(.48,fract(p.x*42.));
    base=mix(base,ink,.72*clamp(dots,0.,1.));
    base=mix(base,orange,max(trace(segment(p,r),.0045),trace(length(p-r),.02)));
    ALBEDO=campus_output(base*(.99-.081*dot(q-.5,q-.5)));
}
