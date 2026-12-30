shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://scripts/campus_color.gdshaderinc"
#include "res://scripts/foliage.gdshaderinc"
uniform sampler2D atlas:filter_linear_mipmap,repeat_disable;
uniform bool reflection_view=false;
uniform bool plan=false;
varying flat float seed;
varying flat float family;
varying flat float white;
varying flat float fade;
varying flat float far_cut;
varying vec3 sphere;
varying flat float threshold;
varying vec2 uv;
void vertex(){
    vec3 pivot=MODEL_MATRIX[3].xyz+MODEL_MATRIX[1].xyz*INSTANCE_CUSTOM.z;
    seed=vegetation_seed(pivot.xz);
    vec3 diff=MAIN_CAM_INV_VIEW_MATRIX[3].xyz-pivot;
    float dist=plan?135.:length(diff);
    family=mod(INSTANCE_CUSTOM.y,10.);
    white=1.-step(9.,INSTANCE_CUSTOM.y);
    float tile=INSTANCE_CUSTOM.x;
    bool bare=season>2.5 && deciduous(family);
    if(bare)tile=tile<=3.?tile+9.:(family==3.?13.:14.);
    vec3 to_eye=normalize(transpose(mat3(MODEL_MATRIX))*diff);
    if(plan)to_eye=vec3(.0,1.,.0001);
    float angle=atan(to_eye.x,to_eye.z);
    float mid=step(.38268,to_eye.y);
    float high=step(.92388,to_eye.y);
    float view=mod(round(angle*1.27323954)+8.,8.)+8.*mid;
    view=mix(view,16.,high);
    float index=tile*17.+view;
    vec2 offset=vec2(mod(index,16.),floor(index/16.));
    uv=(UV+offset)/16.;
    // Near-vertical views retain the actual orientation of a crown. Both
    // the card and the orthographic representation look down the Y axis.
    vec3 right=mix(vec3(cos(angle),0,-sin(angle)),vec3(1.,0.,0.),high);
    vec3 up=normalize(cross(to_eye,right));
    right=normalize(cross(up,to_eye));
    vec3 face=mix(to_eye,vec3(0.,1.,0.),high);
    vec2 point=VERTEX.xy;
    vec3 radial=right*(point.x*2.63)+up*(point.y*1.41-.168)+face*.51;
    sphere=normalize(MODEL_NORMAL_MATRIX*radial);
    vec3 geo=right*point.x+up*point.y;
    geo.x+=sin(TIME*1.31+seed*4.81)*.0019*(1.-UV.y);
    VERTEX=vec3(0.,INSTANCE_CUSTOM.z,0.)+geo*.5*INSTANCE_CUSTOM.w;
    fade=reflection_view?1.:detail_fade(family,seed,dist);
    float end=family==4.||family==5.?297.*max(distance_factor,.72):1540.*max(distance_factor,.629);
    far_cut=1.-smoothstep(.84*end,end,dist);
    if(fade<=.001||far_cut<=.001)VERTEX=vec3(0.);
    threshold=bare?mix(.104,.064,smoothstep(122.,270.,dist)):mix(.362,.297,smoothstep(118.,441.,dist));
}
void fragment(){
    vec4 stamp=texture(atlas,uv,-.54);
    float ratio=min(fade,far_cut);
    ALPHA=stamp.a;
    if(ratio<.999 && dither_at(FRAGCOORD.xy)>=ratio)ALPHA=0.;
    ALPHA_SCISSOR_THRESHOLD=threshold;
    float h=stamp.b*2.-1.;
    vec3 N=normalize(vec3(sphere.x,.29*sphere.y+h+.13,sphere.z));
    NORMAL=normalize(mat3(VIEW_MATRIX)*N);
    float flower=smoothstep(.48,.85,stamp.r)*.74;
    vec3 c=foliage_colour(family,stamp.r,seed,flower,h);
    c*=clamp((stamp.g-.34)/.485,.37,1.19);
    vec3 bark=mix(vec3(.064,.049,.033),vec3(.302,.244,.16),stamp.r);
    if(stamp.r>.75&&white>.5)bark=vec3(.648,.626,.59);
    if(season>2.5)bark=mix(bark,vec3(.724,.785,.847),smoothstep(.35,.73,h));
    c=mix(bark,c,smoothstep(.16,.356,stamp.g));
    ALBEDO=campus_output(c);
    BACKLIGHT=c*.349;
    EMISSION=campus_output(c*(.108+.077*seed)*(1.-dark));
    ROUGHNESS=.92;
}
