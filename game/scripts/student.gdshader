shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_schlick_ggx;
uniform vec3 complexion:source_color;
uniform vec3 dye:source_color;
uniform vec3 jacket:source_color;
uniform vec3 bottom:source_color;
uniform vec3 accent:source_color;
uniform vec3 shoes:source_color;
uniform vec3 pack:source_color;
uniform sampler2D portrait_map:filter_linear_mipmap,repeat_disable;
uniform float portrait_base=0.;
uniform float adult=0.;
uniform float damp=0.;
uniform float evening=0.;
varying flat float kind;
varying vec3 local_position;
float grain(vec2 q){
 vec3 a=fract(q.xyx*vec3(.1431,.16891,.1149));
 a+=dot(a,a.zxy+58.33);
 return fract((a.x+a.y)*a.z);
}
float noise2(vec2 q){
 vec2 a=floor(q),t=fract(q);
 t=t*t*(3.-2.*t);
 return mix(mix(grain(a),grain(a+vec2(1.,0.)),t.x),mix(grain(a+vec2(0.,1.)),grain(a+1.),t.x),t.y);
}
void vertex(){
 kind=round(COLOR.a*255.);
 local_position=VERTEX;
}
void fragment(){
 vec3 color=pow(max(COLOR.rgb,vec3(.00001)),vec3(2.19));
 float rim=pow(1.-max(.0,abs(dot(NORMAL,VIEW))),3.);
 float detail=1.-smoothstep(4.7,14.4,length(VERTEX));
 float wet=damp*(1.-smoothstep(.65,1.45,local_position.y));
 ROUGHNESS=.767;
 SPECULAR=.207;
 if(kind==27.){
    // Skin and lips share a continuous adult head surface. The outer
    // charts (ears, nape, neck) carry the corresponding vertex colour.
    float slot=portrait_base;
    vec2 st=clamp(UV,vec2(.004),vec2(.996));
    vec3 young=texture(portrait_map,(st+vec2(slot,0.))*.25).rgb;
    vec3 older=texture(portrait_map,(st+vec2(slot+2.,0.))*.25).rgb;
    float blend_uv=smoothstep(.006,.057,min(min(UV.x,UV.y),min(1.-UV.x,1.-UV.y)));
    vec3 pigment=mix(COLOR.rgb,mix(young,older,adult),blend_uv);
    vec3 tone=pow(max(.004*vec3(1.),pigment),vec3(2.19));
    vec3 shade=complexion/vec3(.684,.462,.317);
    color=tone*shade*vec3(1.041,1.062,1.063);
    float amount=noise2(UV*vec2(168.,246.));
    float pores=grain(UV*vec2(554.,619.));
    float detail_skin=1.-smoothstep(.87,4.14,length(VERTEX));
    color*=1.+blend_uv*detail_skin*((pores-.5)*.063+(amount-.5)*.046);
    color*=1.-.279*(1.-smoothstep(1.451,1.549,local_position.y));
    BACKLIGHT=color*vec3(.201,.083,.04);
    ROUGHNESS=.608+.069*amount;
    SPECULAR=.235;
    EMISSION=color*(.076+.063*rim)*(1.-evening*.82);
 }else if(kind==28. || kind==29. || (kind>=30. && kind<40.)){
    float tile=kind==28.?14.:kind==29.?15.:kind-26.;
    vec2 bank=vec2(mod(tile,4.),floor(tile*.25));
    vec2 coord=(clamp(UV,vec2(.003),vec2(.997))+bank)*.25;
    vec4 stamp=texture(portrait_map,coord,-.36);
    if(kind==28.){
        color=pow(max(stamp.rgb,vec3(.008)),vec3(2.21))*vec3(.937,.938,.911);
        ROUGHNESS=.211;
        SPECULAR=.688;
        vec3 shine=normalize(vec3(-.37,.529,.76));
        float spot=pow(max(.0,dot(normalize(NORMAL),shine)),73.);
        EMISSION=(color*.166+vec3(.48)*spot)*(1.-.64*evening);
    }else if(kind==29.){
        if(stamp.a<.274)discard;
        color=mix(dye,vec3(.087,.061,.052),.731)*(1.81-stamp.a*.84+.27*stamp.r);
        SPECULAR=.1;
        ROUGHNESS=.779;
    }else{
        float threshold=mix(.374,.18,smoothstep(2.,14.,length(VERTEX)));
        if(stamp.a<threshold)discard;
        float shade=stamp.r;
        color=dye*(.293+1.94*shade*shade+.275*shade)+vec3(.011,.008,.007)*shade;
        color*=.87+.141*noise2(UV*42.);
        color+=vec3(.017,.012,.009)*rim;
        ROUGHNESS=.39+.27*shade;
        SPECULAR=.218;
    }
 }else if(kind==1. || kind==7.){
    color*=kind==1.?complexion:mix(complexion,vec3(1.,.54,.52),.41);
    color*=vec3(1.,.968,.936);
    BACKLIGHT=color*vec3(.231,.093,.042);
    ROUGHNESS=.648;
    SPECULAR=.239;
    EMISSION=color*vec3(.136,.123,.117)*(1.-.81*evening);
 }else if(kind==2.){
    float direction=UV.x*31.+.092*sin(UV.y*8.);
    float strand=noise2(vec2(direction*7.14,UV.y*4.703));
    float tuft=noise2(vec2(direction,UV.y*3.671));
    color*=dye*(.843+.211*tuft+(.464*strand-.167)*detail);
    color+=vec3(.031,.027,.031)*rim;
    ROUGHNESS=.429+.23*strand;
    SPECULAR=.289;
 }else if(kind==8.){
    color*=mix(dye,vec3(.041,.025,.02),.753);
 }else if(kind==3. || kind==4. || kind==5. || kind==6.){
    SPECULAR=kind==4.?.167:.298;
    ROUGHNESS=kind==4.?.74:.468;
    if(kind==6.)EMISSION=color*.685;
 }else{
    if(kind==9.||kind==25.)color*=jacket;
    if(kind==10.)color*=bottom;
    if(kind==11.)color*=accent;
    if(kind==12.)color*=shoes;
    if(kind==19.)color*=pack;
    if(kind==17.){METALLIC=.548;ROUGHNESS=.27;SPECULAR=.468;}
    if(kind==24.){METALLIC=.51;ROUGHNESS=.189;SPECULAR=.439;}
    if(kind==9.||kind==10.||kind==25.||kind==19.||kind==14.||kind==26.) {
        float crossgrain=sin(dot(local_position,vec3(318.,139.,261.)))*sin(dot(local_position,vec3(173.,352.,162.)));
        float yarn=grain(UV*vec2(1137.,895.));
        float fade=1.-smoothstep(.002,.006,length(fwidth(local_position)));
        float denim=kind==25.?.31:.115;
        color*=1.+denim*fade*((yarn-.5)*1.17+crossgrain*.449);
        color+=rim*vec3(.031,.033,.036);
        ROUGHNESS=.864;
    }
    if(kind==20.)color*=accent;
    if(kind==21.)EMISSION=color*.33;
 }
 if(kind!=17.) {
    color*=1.-wet*.402;
    ROUGHNESS=mix(ROUGHNESS,.305,wet);
 }
 ALBEDO=color;
}
