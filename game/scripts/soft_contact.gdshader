shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
varying float strength;
void vertex() {
    strength=INSTANCE_CUSTOM.x;
}
void fragment() {
    vec2 q=2.*(UV-.5);
    float d=dot(q,q);
    float soft=max(0.,1.-d);
    ALBEDO=vec3(.012,.016,.019);
    ALPHA=strength*soft*soft*(1.-.24*d);
}
