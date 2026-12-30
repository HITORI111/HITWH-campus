shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform float limit = 31.0;
uniform float season = 1.0;
uniform float dark = 0.0;
varying vec3 pigment;

void vertex() {
	vec3 base = MODEL_MATRIX[3].xyz;
	float dist = distance(base,CAMERA_POSITION_WORLD);
	float lod = 1.-smoothstep(limit*.58,limit,dist);
	float hue = fract(52.982*fract(dot(base.xz,vec2(.06711,.00583))));
	float wave = dot(base.xz,vec2(.82,.57));
	float gust = sin(wave+TIME*1.36)+.45*sin(1.86*wave+base.z*.67+TIME*2.08);
	float patch_t = .5+.5*sin(base.z*.5+sin(base.x*.85)+base.x*.25);
	float mix_t = .39*UV.y+.37*hue+.24*patch_t;
	float t = UV.x;
	VERTEX.y = VERTEX.y*lod - (1.-lod)*.045;
	VERTEX.xz += vec2(.022,.009)*gust*t*t*lod;
	vec3 leaf = mix(vec3(.026,.16,.041),vec3(.248,.431,.075),mix_t);
	if (season < .5) leaf *= vec3(1.16,1.25,1.55);
	if (season > 1.5) leaf = mix(vec3(.145,.165,.040),vec3(.618,.406,.095),mix_t);
	float dry = smoothstep(.72,.95,mix_t+.12*patch_t);
	leaf += vec3(.13,.04,.01)*dry;
	pigment = leaf * (.37+1.08*t) + vec3(.087,.075,.013)*t*t;
}

void fragment() {
	ALBEDO=campus_output(pigment);
	ROUGHNESS = .97;
	BACKLIGHT = pigment * .21 * (1.-dark);
}
