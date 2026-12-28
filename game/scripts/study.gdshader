shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2DArray maps : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform float dark=0.;
uniform float season=1.;
uniform vec3 origin;
uniform float pitch=3.6;
varying vec3 p;
varying vec3 n;
varying flat vec2 media;

void vertex(){
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    media=UV2;
}
float grain(vec2 u){
    return fract(52.982*fract(dot(u,vec2(.06711056,.00583715))));
}
void fragment(){
    float id=round(media.y);
    vec4 texel=vec4(1.);
    if(media.x>-.5)texel=texture(maps,vec3(UV,round(media.x)));
    if(texel.a<.31)discard;
    vec3 face=normalize(n);
    vec3 dir=normalize(CAMERA_POSITION_WORLD-p);
    if(dot(face,dir)<0.)face=-face;
    vec3 rgb=COLOR.rgb*texel.rgb;
    float rim=pow(1.-max(.0,dot(face,dir)),3.);
    float key=.89+.23*face.y+.19*dot(face,normalize(vec3(.77,.65,.29)));
    float height=mod(p.y-origin.y+.027,pitch);
    // Gentle falloff near the skirting. Wide and narrow pools from repeated
    // luminaires are world-fixed, so they never follow the visitor.
    vec2 plane=(p.xz-origin.xz)/vec2(3.24,3.86);
    float radial=length(fract(plane+.5)-.5);
    float pool=.89+.20*exp(-radial*radial*8.);
    key*=pool*(1.-.32*exp(-4.76*height)*(1.-abs(face.y)));
    float mottle=grain(floor((p.xz+p.y*vec2(.44,.981))*231.))-.5;
    vec3 c=rgb*key*.887*mix(vec3(1.047,1.01,.939),vec3(.86,.772,.653),dark);
    c*=1.+.048*mottle*(1.-smoothstep(5.,17.,length(CAMERA_POSITION_WORLD-p)));
    if(id==1.)c+=rgb*1.63;
    if(id==0. && abs(face.y)<.13){
        c*=.972+.03*sin(8.6*p.y+1.31*p.z+.6*p.x);
    }
    if(id==2.)c=mix(c,rgb,.61);
    if(id==3.){
        vec3 r=reflect(-dir,face);
        float lum=pow(max(0.,r.y),6.);
        float stripe=pow(max(0.,cos(3.31*(r.x+r.z)+p.y*.19)),10.);
        c+=vec3(.91,.97,1.)*(.058*lum+.039*stripe+.062*rim)*sqrt(max(rgb,vec3(.01)));
    }
    if(id==4.)c=mix(vec3(.724,.864,.976),vec3(.042,.078,.117),dark);
    ALBEDO=c;
}
