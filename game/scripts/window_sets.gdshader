shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform float dark = 0.;
uniform float season = 1.;
uniform float far_limit = 64.;
varying flat vec3 eye;
varying flat vec3 seed;
varying flat float kind;
varying flat float fade;
varying vec3 local;
varying vec3 compressed;
varying vec3 face;

void vertex(){
    // Fit the model between the opaque wall and the original raised glazing
    // bars. Slide each vertex along its sight ray, preserving screen position
    // and front-to-back ordering. The frame itself remains real architecture.
    mat3 basis=mat3(MODEL_MATRIX);
    vec3 span=vec3(length(basis[0]),length(basis[1]),1.);
    vec3 offset=CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz;
    eye=transpose(basis)*offset/(span*span);
    seed=INSTANCE_CUSTOM.xyz;
    kind=round(COLOR.a*255.);
    face=NORMAL;
    local=VERTEX;
    float distance_m=length(offset);
    fade=1.-smoothstep(.68*far_limit,far_limit,distance_m);
    if (eye.z<.045 || fade<=0.) {
        VERTEX=vec3(0.);
    } else {
        float z=.003+.018*(1.+VERTEX.z/3.33);
        VERTEX.xy=eye.xy+(VERTEX.xy-eye.xy)*((eye.z-z)/(eye.z-VERTEX.z));
        VERTEX.z=z;
    }
    compressed=VERTEX;
}
void fragment(){
    vec3 ray=compressed-eye;
    vec2 p=compressed.xy-ray.xy*compressed.z/ray.z;
    vec2 gap=vec2(1.04,.92)-abs(p);
    if(min(gap.x,gap.y)<-.002)discard;
    // Coverage transition keeps distant buildings on their original shader.
    if(fade<.999 && fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))))>fade)discard;
    vec3 dir=normalize(ray);
    float edge=pow(1.+dir.z,3.);
    float inside=.66+.34*smoothstep(.0,.124,min(gap.x,gap.y));
    vec3 n=normalize(face);
    if(dot(n,dir)>0.)n=-n;
    float key=.74+.19*dot(n,normalize(vec3(-.43,.64,1.)))+.12*n.y;
    float sun=(.245+.46*exp(min(.0,local.z*.79)))*(.73+.37*seed.b);
    float shade=1.-.27*smoothstep(.64,1.,abs(local.x)*.53)-.16*smoothstep(.85,1.37,local.y);
    key*=shade;
    vec3 albedo=pow(COLOR.rgb,vec3(2.2));
    if(kind==11.)albedo*=mix(vec3(.65,.83,.98),vec3(1.,.84,.67),seed.r);
    float on=step(.39,seed.g);
    vec3 tint=mix(vec3(1.,.62,.299),vec3(.753,.888,1.),step(.74,seed.b));
    vec3 room=albedo*key*mix(vec3(sun),mix(vec3(.031,.052,.087),tint*.83,on),dark);
    if(kind==5.)room+=albedo*mix(.49,1.34*on,dark);
    float pool=max(0.,1.-length((local-vec3(-.16,-.61,-.69))*vec3(1.8,1.3,1.25)));
    room+=albedo*vec3(.95,.52,.17)*pool*(.27+dark*on);
    vec3 trees=mix(vec3(.09,.164,.098),vec3(.56,.63,.66),step(2.5,season));
    float line=-.14+.094*sin(dir.x*16.+seed.b*5.)+.035*sin(dir.x*51.);
    trees*=.85+.1*sin(19.*(dir.x+dir.y))+.07*sin(27.*dir.y);
    vec3 sky=mix(trees,vec3(.381,.607,.793),smoothstep(line-.052,line+.09,dir.y));
    float fresnel=(.085+.51*edge)*(1.-.84*dark);
    ALBEDO=campus_output(inside*mix(room*vec3(.77,.87,.93),sky,fresnel));
}
