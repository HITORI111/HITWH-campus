shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, fog_disabled;
uniform sampler2DArray maps : source_color,filter_linear_mipmap,repeat_enable;
uniform float dark=0.;
varying flat vec2 media;
varying vec3 glass_n;

void vertex(){
    media=UV2;
    glass_n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}

void fragment(){
    vec4 texel=vec4(1.);
    if(media.x>-.5)texel=texture(maps,vec3(UV,round(media.x)));
    // Shadow decals share this transparent draw path. Their alpha and
    // colour must be independent of the viewing direction and weather.
    vec3 colour=COLOR.rgb*texel.rgb;
    float opacity=COLOR.a;
    if(media.y>=5.5){
        vec3 eye=normalize(mat3(INV_VIEW_MATRIX)*VIEW);
        vec3 face=normalize(glass_n);
        float edge=pow(1.-clamp(abs(dot(face,eye)),0.,1.),3.);
        vec3 ray=reflect(-eye,face);
        float sky=smoothstep(-.27,.51,ray.y);
        vec3 reflected=mix(vec3(.091,.159,.191),vec3(.394,.618,.77),sky);
        float glint=pow(max(.0,dot(ray,vec3(.417,.453,.788))),24.);
        colour=mix(colour,reflected,.22+.51*edge)*(1.-.57*dark);
        colour+=vec3(.47,.549,.621)*glint*(1.-dark);
        opacity=mix(opacity*.78,.46,edge);
    }
    ALBEDO=colour;
    ALPHA=texel.a*opacity;
}
