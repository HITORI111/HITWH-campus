shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
void fragment(){
    // Metric diamonds. Integrate to the mean wire coverage as the pitch
    // drops below one pixel; avoid abrupt switches or a solid opaque wall.
    vec2 u=vec2(UV.x+UV.y,UV.x-UV.y)/.126;
    vec2 aa=clamp(fwidth(u)*.54,vec2(.006),vec2(2.));
    vec2 d=abs(fract(u+.5)-.5);
    vec2 net=(vec2(1.)-smoothstep(.023-aa,.023+aa,d))*min(vec2(1.),.054/aa);
    net=mix(net,vec2(.047),smoothstep(.153,.514,aa));
    float m=net.x+net.y-net.x*net.y;
    ALPHA=clamp(m*.982,.0,1.);
    ALBEDO=vec3(.018,.093,.066)*(.94+.28*net.x);
    ROUGHNESS=.82;
}
