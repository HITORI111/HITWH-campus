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
    float lit=clamp(hue+seed*.16-.079,.0,1.);
    float spring=1.-step(.5,season),autumn=step(1.5,season),snow=step(2.5,season);
    vec3 tint=mix(vec3(.019,.061,.019),vec3(.204,.356,.057),lit*lit);
    // Blue-green conifer needles retain their colour through winter.
    if(family==2.) {
        tint=mix(vec3(.009,.044,.029),vec3(.117,.271,.126),lit*lit);
        tint*=1.+spring*.21;
        if(snow>.5)tint=mix(tint,vec3(.704,.792,.865),smoothstep(.17,.658,.83*upward+.43*lit));
    }else if(family==4.||family==5.){
        tint=family==5.?mix(vec3(.086,.152,.022),vec3(.45,.562,.056),lit)
                       :mix(vec3(.014,.063,.024),vec3(.191,.301,.046),lit*lit);
        if(autumn>.5)tint*=vec3(1.269,.841,.903);
        if(snow>.5)tint=mix(tint,vec3(.737,.822,.915),smoothstep(.06,.51,upward+.22*lit));
    }else{
        if(spring>.5)tint=mix(vec3(.051,.128,.032),vec3(.366,.534,.074),lit*lit);
        if(family==3.)tint*=vec3(.882,1.144,1.018);
        if(family==1.&&spring>.5)tint=mix(tint,mix(vec3(.664,.221,.221),vec3(.968,.798,.792),lit),flower);
        if(autumn>.5){
            vec3 orange=mix(vec3(.182,.047,.009),vec3(.758,.329,.036),lit);
            vec3 gold=mix(vec3(.204,.121,.019),vec3(.796,.548,.075),lit);
            tint=mix(orange,gold,smoothstep(.19,.81,seed));
            if(family==3.||seed<.104)tint=mix(tint,vec3(.145,.187,.047),.78);
        }
    }
    return tint*mix(vec3(.721,.836,.873),vec3(1.198,1.094,1.042),seed);
}
