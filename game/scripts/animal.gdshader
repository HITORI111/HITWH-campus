shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_schlick_ggx;
uniform vec3 markings:source_color=vec3(.183,.136,.07);
uniform vec3 coat:source_color=vec3(.75,.403,.186);
uniform int pattern=0;
varying vec3 local_point;
varying flat float kind;
float grain(vec2 co){
 vec3 a=fract(co.xyx*.11761);a+=dot(a,a.yzx+26.17);return fract((a.x+a.y)*a.z);
}
float weave(vec2 p){
 vec2 a=floor(p),t=fract(p);
 t=t*t*(3.-2.*t);
 return mix(mix(grain(a),grain(a+vec2(1.,0.)),t.x),mix(grain(a+vec2(0.,1.)),grain(a+1.),t.x),t.y);
}
void vertex(){
 local_point=VERTEX;
 kind=round(COLOR.a*255.);
}
void fragment(){
 float close=1.-smoothstep(3.,18.,length(VERTEX));
 float rim=pow(1.-abs(dot(NORMAL,VIEW)),3.);
 vec3 col=pow(max(COLOR.rgb,vec3(.0001)),vec3(2.17));
 ROUGHNESS=.63;
 SPECULAR=.295;
 if(kind==1.){
    float band=sin(53.*UV.y+9.*sin(UV.x*18.));
    float dash=weave(UV*vec2(223.,39.));
    col*=.686+.216*dash+.079*band*close;
    col+=vec3(.009,.012,.018)*rim;
    ROUGHNESS=.484+.16*dash;
    SPECULAR=.319;
 }else if(kind==2.){
    ROUGHNESS=.172;
    SPECULAR=.787;
 }else if(kind==3.){
    ROUGHNESS=.371;
    col*=1.+.146*close*weave(UV*vec2(60.,128.));
 }else if(kind>=6. && kind<=9.){
    vec2 coord=UV;
    float fibers=weave(coord*vec2(245.,91.));
    float mottled=weave(coord*vec2(7.,3.));
    float w=weave(coord*vec2(24.,36.));
    float patch=sin(50.*coord.y+3.8*sin(12.566*coord.x)+1.4*w+2.64*mottled+1.38*fibers);
    if(kind==7.)patch=cos(83.*abs(coord.x-.5)+sin(13.23*coord.y)*.87+mottled+w+fibers);
    if(kind==9.)patch=cos(coord.y*51.+mottled*.55);
    vec3 tone=mix(coat,markings,.69*smoothstep(.289,.943,patch)*(.7+.32*weave(coord*8.3)));
    vec3 ivory=vec3(.874,.793,.647);
    if(pattern==1){
        tone=mix(coat,markings,mottled*.63);
        if(kind==7.)tone=mix(tone,ivory,1.-smoothstep(.0,.028,abs(coord.x-.5)-.019*coord.y));
    }
    if(pattern==2){
        float dark=smoothstep(.51,.585,mottled+.054*w);
        float orange=smoothstep(.528,.579,weave(coord*vec2(4.,5.)+3.76));
        tone=mix(coat,vec3(.693,.27,.058),orange);
        tone=mix(tone,markings,dark);
    }
    if(pattern==4)tone=coat*(.83+.241*mottled);
    if(kind==6.)tone=mix(tone,ivory,.63*(1.-smoothstep(.118,.224,abs(UV.x-.25))));
    if(kind==8.)tone=mix(tone,ivory,smoothstep(.59,.79,coord.y+.029*mottled));
    if(kind==7.&&pattern!=2)tone=mix(tone,ivory,smoothstep(.667,.812,coord.y)*.896);
    if(kind==9.)tone=mix(tone,markings,smoothstep(.867,.932,coord.y));
    float buff=weave(coord*vec2(296.,33.)+w*.26);
    col*=tone*(.685+.294*fibers+.144*w+.263*buff);
    col+=rim*.056;
    ROUGHNESS=.93;
    SPECULAR=.174;
 }else if(kind==12.){
    col=pattern==1?vec3(.418,.264,.039):vec3(.216,.389,.147);
    ROUGHNESS=.133;
 }else if(kind==5.){
    EMISSION=.247*col;
 }
 ALBEDO=col;
}
