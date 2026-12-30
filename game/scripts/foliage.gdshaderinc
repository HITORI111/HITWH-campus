// Shared palette and transition for full geometry and the 17 viewpoints.
// The third and fourth custom channels are in metres (centre and diameter).
uniform float season=1.;
uniform float dark=0.;
uniform float distance_factor=1.;
float vegetation_seed(vec2 p) {
    vec3 a=fract(p.xyx*vec3(.317,.361,.278));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float detail_fade(float family,float seed,float dist){
    float radius=family==4.||family==5.?38.:(family==3.?83.:98.);
    if(family==6.)radius=59.;
    radius*=distance_factor*(.89+seed*.21);
    return smoothstep(radius*.857,radius*1.075,dist);
}
float dither_at(vec2 p){
    return fract(52.982*fract(dot(floor(p),vec2(.06711056,.00583715))));
}
bool deciduous(float family){
    return family!=2. && family!=4. && family!=5.;
}
vec3 foliage_colour(float family,float hue,float seed,float flower,float upward){
    // Cluster the crown into broad lit and shaded masses. The same
    // family, seed and height also drive the distant view atlas.
    float top=smoothstep(-.54,.91,upward);
    float lit=clamp(hue+.128*(seed-.5)+.128*(top-.5),.0,1.);
    lit=mix(lit,smoothstep(.18,.93,lit),.21);
    float spring=1.-step(.5,season),autumn=step(1.5,season),snow=step(2.5,season);
    vec3 tint=mix(vec3(.026,.077,.055),vec3(.261,.408,.105),lit*lit);
    // Blue-green conifer needles retain their colour through winter.
    if(family==2.) {
        tint=mix(vec3(.014,.055,.048),vec3(.132,.297,.161),lit*lit);
        tint*=1.+spring*.21;
        if(snow>.5)tint=mix(tint,vec3(.704,.792,.865),smoothstep(.17,.658,.83*upward+.43*lit));
    }else if(family==4.||family==5.){
        tint=family==5.?mix(vec3(.084,.156,.041),vec3(.478,.563,.113),lit)
                       :mix(vec3(.021,.079,.052),vec3(.212,.338,.088),lit*lit);
        if(autumn>.5)tint*=vec3(1.269,.841,.903);
        if(snow>.5)tint=mix(tint,vec3(.737,.822,.915),smoothstep(.06,.51,upward+.22*lit));
    }else{
        if(spring>.5)tint=mix(vec3(.05,.124,.049),vec3(.365,.514,.134),lit*lit);
        if(family==3.)tint*=vec3(.848,1.041,1.177);
        if(family==1.&&spring>.5)tint=mix(tint,mix(vec3(.664,.221,.221),vec3(.968,.798,.792),lit),flower);
        if(autumn>.5){
            vec3 orange=mix(vec3(.182,.047,.009),vec3(.758,.329,.036),lit);
            vec3 gold=mix(vec3(.204,.121,.019),vec3(.796,.548,.075),lit);
            tint=mix(orange,gold,smoothstep(.19,.81,seed));
            if(family==3.||seed<.104)tint=mix(tint,vec3(.145,.187,.047),.78);
        }
    }
    vec3 variation=mix(vec3(.734,.891,1.126),vec3(1.132,1.057,.877),seed);
    return tint*mix(variation,vec3(1.),snow*.52);
}
