// Procedural colour and packed exterior RGB use linear light. Compatibility
// accepts sRGB at the shader boundary. Never apply this to masks, material
// IDs, vertex data used for wind, or the indoor light atlas.
vec3 campus_output(vec3 linear_rgb) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
    vec3 c = max(vec3(0.), linear_rgb);
    return mix(12.92*c, 1.055*pow(c, vec3(1./2.4)) - .055, step(vec3(.0031308), c));
#else
    return linear_rgb;
#endif
}
