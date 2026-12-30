shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, blend_mix;
#include "res://scripts/campus_color.gdshaderinc"
uniform float dark=0.;
varying vec3 glass_p;
varying vec3 glass_n;

void vertex(){
    glass_p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    glass_n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}

void fragment(){
    // Most door lites have two faces, whereas the balustrade is a
    // single quad. Keep the transmission high even across several panes.
    vec3 face=normalize(glass_n);
    vec3 eye=normalize(CAMERA_POSITION_WORLD-glass_p);
    float edge=pow(1.-clamp(abs(dot(face,eye)),0.,1.),3.);
    vec3 ray=reflect(-eye,face);
    // Approximate broad daylight and the slim luminaires overhead.
    // Both project in metres into a virtual room behind the glass.
    vec3 room=glass_p+ray*3.8;
    vec2 lights=room.xz/vec2(3.9,2.7);
    vec2 tile=abs(fract(lights+.5)-.5);
    vec2 aa=max(fwidth(lights),vec2(.008));
    vec2 strip=1.-smoothstep(vec2(.173,.037)-aa,vec2(.173,.037)+aa,tile);
    float ceiling=strip.x*strip.y*smoothstep(.08,.51,ray.y)
                 *(1.-smoothstep(.034,.23,length(aa)));
    float sky=smoothstep(-.26,.56,ray.y);
    vec3 tint=pow(max(COLOR.rgb,vec3(0.)),vec3(2.2));
    // Light from a tall interior opening crosses the pane at a
    // different depth than the ceiling reflection. Feather in pixels.
    vec3 far_wall=glass_p+ray*7.1;
    float window=(far_wall.x*.72+far_wall.z*.69+far_wall.y*.314)/5.8;
    float width=max(.004,fwidth(window));
    float band=abs(fract(window)-.5);
    float bright=1.-smoothstep(.007,.031+width,band);
    float soft=1.-smoothstep(.02,.159+width,band);
    float streak=(.67*bright+.33*soft)*(1.-smoothstep(.052,.24,width));
    vec3 diffuse=mix(vec3(.121,.22,.251),vec3(.408,.619,.797),sky);
    ALBEDO=campus_output(mix(tint,diffuse,.81)*(1.-.71*dark)+vec3(.147,.261,.329)*edge
          +mix(vec3(.89,.96,1.),vec3(.9,.68,.32),dark)*ceiling
          +vec3(.743,.862,.916)*streak*(1.-.83*dark));
    ALPHA=.055+.269*edge+.191*ceiling+.137*streak*(1.-.83*dark);
}
