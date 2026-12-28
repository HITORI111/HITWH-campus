shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, fog_disabled;
uniform sampler2DArray maps : source_color,filter_linear_mipmap,repeat_enable;
varying flat vec2 media;
void vertex(){ media=UV2; }
void fragment(){
    vec4 texel=vec4(1.);
    if(media.x>-.5)texel=texture(maps,vec3(UV,round(media.x)));
    float rim=pow(1.-abs(dot(normalize(NORMAL),VIEW)),3.);
    bool shadow=media.y<5.5;
    ALBEDO=COLOR.rgb*texel.rgb+(shadow?vec3(.0):vec3(.043,.098,.111)*rim);
    ALPHA=texel.a*(shadow?COLOR.a:mix(COLOR.a,.66,rim));
}
