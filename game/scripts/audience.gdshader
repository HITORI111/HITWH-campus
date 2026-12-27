shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform float night=0.;
varying vec3 tint;
void vertex(){
    float seed=INSTANCE_CUSTOM.w;
    float hue=round(COLOR.a*255.);
    tint=pow(max(COLOR.rgb,vec3(.004)),vec3(2.2));
    if(hue==1. || hue==7.)tint*=mix(vec3(.52,.233,.137),vec3(1.,.683,.419),fract(seed*167.13));
    else if(hue==2.||hue==8.)tint*=mix(vec3(.015,.013,.023),vec3(.139,.056,.045),fract(seed*103.43));
    else if(hue==9. || hue==25.)tint*=INSTANCE_CUSTOM.xyz;
    else if(hue==10.)tint*=mix(vec3(.02,.03,.05),vec3(.122,.185,.263),fract(seed*13.25));
    else if(hue==11.)tint=mix(vec3(.88,.69,.45),vec3(.887),seed)*tint;
    else if(hue==12.)tint*=mix(vec3(.129),vec3(.76),seed);
    float high=smoothstep(.08,.756,VERTEX.y);
    float pulse=sin(TIME*2.83+seed*31.41+MODEL_MATRIX[3].x);
    VERTEX.x+=.027*high*pulse;
    VERTEX.z+=.014*high*sin(TIME*1.772+seed*51.63);
}
void fragment(){
    ALBEDO=tint;
    ROUGHNESS=.89;
    EMISSION=tint*.054*night;
}
