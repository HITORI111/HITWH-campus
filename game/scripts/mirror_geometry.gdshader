shader_type spatial;
render_mode cull_disabled,unshaded,shadows_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform float water_height;
uniform vec3 light_dir;
uniform float night=0.;
uniform float snow=0.;
varying vec3 pigment;
varying float y;
void vertex() {
    vec3 normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    vec3 q=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    y=q.y;
    float id=round(COLOR.a*255.);
    float sun=clamp(dot(normal,light_dir),0.,1.);
    vec3 base=COLOR.rgb;
    if(id==1.||id==16.||id==19.||id==21.)base=mix(vec3(.059,.112,.137),vec3(.43,.292,.162),night*.685);
    if(id==6.||id==7.)base*=.67;
    if(id==4.)base*=vec3(.87,1.2,.83);
    base=mix(base,vec3(.8,.884,.97),snow*smoothstep(.44,.8,normal.y));
    pigment=base*mix(vec3(.421,.481,.52)+vec3(.827,.741,.69)*sun,vec3(.165,.212,.331),night);
    if(id==2.||id==22.)pigment+=base*(.42+night*1.54);
}
void fragment() {
    if(y<water_height-.017)discard;
    ALBEDO=campus_output(pigment);
}
