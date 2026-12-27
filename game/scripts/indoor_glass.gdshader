shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, blend_mix;
void fragment(){
    float edge=pow(1.-abs(dot(normalize(NORMAL),VIEW)),2.);
    float glint=smoothstep(.74,1.,sin(11.*VIEW.x+6.*VIEW.y));
    ALBEDO=pow(COLOR.rgb,vec3(2.2))*(.85+.51*edge+.224*glint);
    ALPHA=.173+.31*edge+.047*glint;
}
