shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
#include "res://scripts/campus_color.gdshaderinc"
#include "res://scripts/foliage.gdshaderinc"
uniform sampler2D spray:filter_linear_mipmap,repeat_disable;
varying vec3 crown_normal;
varying flat float seed;
varying flat float family;
varying flat float fade;
void vertex(){
    family=mod(INSTANCE_CUSTOM.y,10.);
    seed=vegetation_seed(MODEL_MATRIX[3].xz);
    vec3 center=MODEL_MATRIX[3].xyz+MODEL_MATRIX[1].xyz*INSTANCE_CUSTOM.z;
    fade=INSTANCE_CUSTOM.x==6.&&family==2.?0.:detail_fade(family,seed,distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,center));
    float wind=sin(TIME*1.24+seed*5.17+VERTEX.z*.451+VERTEX.x*.396);
    float flicker=sin(TIME*3.21+COLOR.g*6.28+VERTEX.z*1.32);
    float strength=family==3.?1.81:(family==4.||family==5.?.35:1.);
    VERTEX.x+=(wind*.043+flicker*.015)*COLOR.b*strength;
    VERTEX.y+=.018*flicker*COLOR.b*strength;
    crown_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    if((season>2.5&&deciduous(family)&&distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,center)>48.*distance_factor)||fade>=.999)VERTEX=vec3(0.);
}
void fragment(){
    vec4 leaf=texture(spray,UV,-.24);
    float cutoff=.398-.165*smoothstep(24.,93.,length(VERTEX));
    ALPHA=leaf.a;
    if(season>2.5&&deciduous(family)){
        // Keep the fine leaders below the removed leaves in the near field.
        ALPHA*=1.-smoothstep(.085,.132,leaf.b);
    }
    if(fade>.001 && dither_at(FRAGCOORD.xy)<fade)ALPHA=0.;
    ALPHA_SCISSOR_THRESHOLD=cutoff;
    float tilt=leaf.b-.5;
    vec3 N=normalize(crown_normal+vec3(.415*tilt,.48*tilt,tilt));
    NORMAL=normalize(mat3(VIEW_MATRIX)*N);
    float light=leaf.r*.67+leaf.g*.13+.18*COLOR.b+.076;
    vec3 color=foliage_colour(family,light,seed,1.-step(.065,leaf.g),N.y);
    if(leaf.b<.089)color=vec3(.07,.054,.028);
    // Avoid a solid black core when several sprays overlap in shade.
    color*=(.12+.88*COLOR.r)*(.68+.41*leaf.r)*(.865+.27*COLOR.b);
    ALBEDO=campus_output(color);
    BACKLIGHT=color*.43;
    EMISSION=campus_output(color*(.109+.071*seed)*(1.-dark));
    ROUGHNESS=.86;
}
