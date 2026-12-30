shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap;
#include "res://scripts/campus_color.gdshaderinc"
#include "res://scripts/foliage.gdshaderinc"
varying flat float family;
varying flat float white;
varying flat float fade;
varying vec3 local;
varying vec3 direction;
varying flat float tree;
float h(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float noise(vec2 p){
 vec2 a=floor(p),f=smoothstep(vec2(0.),vec2(1.),fract(p));
 return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+1.),f.x),f.y);
}
void vertex(){
 direction=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 local=VERTEX;
 family=mod(INSTANCE_CUSTOM.y,10.);
    white=1.-step(9.,INSTANCE_CUSTOM.y);
 tree=vegetation_seed(MODEL_MATRIX[3].xz);
 vec3 center=MODEL_MATRIX[3].xyz+MODEL_MATRIX[1].xyz*INSTANCE_CUSTOM.z;
 fade=INSTANCE_CUSTOM.x==6.&&family==2.?0.:detail_fade(family,tree,distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,center));
 if(fade>=.999)VERTEX=vec3(0.);
}
void fragment(){
 vec2 p=UV*vec2(1.13,1.);
 p+=vec2(tree*10.,.24*tree);
 float dist=length(VERTEX);
 float close=1.-smoothstep(8.,35.,dist);
 float patch=noise(p*vec2(8.,4.)+.3*noise(p*3.));
 float flake=noise(p*vec2(28.,17.)+patch);
 float fleck=patch*.62+.38*flake;
 vec3 bark=mix(vec3(.092,.071,.047),vec3(.345,.302,.213),smoothstep(.38,.64,fleck));
 bark=mix(bark,vec3(.424,.378,.285),.77*smoothstep(.58,.614,fleck+.049*tree));
 float scar=noise(p*vec2(78.,14.)+2.*patch);
 bark*=.83+.31*flake-.32*close*smoothstep(.64,.83,scar);
 if(family==2.||family==3.||family==6.){
    float groove=noise(p*vec2(42.,5.2)+.42*noise(p*9.));
    bark=mix(vec3(.052,.039,.023),vec3(.239,.164,.083),.13+.94*groove);
    bark*=.56+.34*flake+.21*scar;
 }
 float bottom=1.164+(tree-.5)*.118+.083*(flake-.5)+.017*(scar-.5);
 float wash=1.-smoothstep(bottom-.011,bottom+.005,local.y);
 vec3 lime=mix(vec3(.44,.443,.409),vec3(.78,.765,.68),.96*flake);
 if((family<1.5||family==3.)&&white>.5)bark=mix(bark,lime,clamp(wash*(.985-.48*smoothstep(.77,.91,scar)),0.,1.));
 bark*=.52+.48*smoothstep(-.017,.23,local.y);
 bark*=.99-.49*smoothstep(2.55,5.13,local.y);
 if(season>2.5)bark=mix(bark,vec3(.76,.826,.889),smoothstep(.45,.84,direction.y+.18*patch));
 NORMAL=normalize(mat3(VIEW_MATRIX)*direction);
 if(fade>.001&&dither_at(FRAGCOORD.xy)<fade)discard;
 ALBEDO=campus_output(bark);
 ROUGHNESS=.97;
}
