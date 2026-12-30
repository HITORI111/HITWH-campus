shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap,specular_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform float season=1.;
uniform float dark=0.;
varying flat float kind;
varying vec3 loc;
varying vec3 axis;
float hash(vec2 v){vec3 p=fract(v.xyx*vec3(.3283,.1078,.469));p+=dot(p,p.zxy+37.34);return fract(p.x*p.z+p.y);}
void vertex(){
    kind=round(COLOR.a*255.);
    loc=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    axis=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
    vec3 top=COLOR.rgb;
    float pitch=length(fwidth(UV));
    float tone=hash(floor(loc.xz*.019));
    if(kind==6.) {
        vec2 window=fract(UV);
        vec2 band=abs(window-.5);
        vec2 id=floor(UV);
        vec2 n=normalize(axis.xz+vec2(.00001));
        float random=hash(id+n*75.71);
        float corner=hash(floor(id*.5)+vec2(.15,2.68)+n*4.);
        float bay=step(.68,hash(vec2(id.x,n.x*4.3+3.14)));
        float row=max(band.x-(.268+.092*bay),band.y-(.29+.061*bay));
        float filtering=clamp(.009+.46*pitch,.016,.259);
        float aperture=1.-smoothstep(-filtering,filtering,row);
        float haze=smoothstep(.451,1.05,pitch);
        aperture=mix(aperture,.323,haze);
        float facing=dot(normalize(CAMERA_POSITION_WORLD-loc),axis);
        vec3 panes=mix(vec3(.047,.074,.128),vec3(.305,.331,.318),random);
        float lace=1.-smoothstep(.102,.147,abs(window.x-.157-.539*step(.43,random)));
        panes=mix(panes,vec3(.422,.404,.366),lace*(1.-haze)*smoothstep(.53,.87,random));
        float mullion=1.-smoothstep(.014,.022+filtering,min(band.x,abs(window.y-.697)));
        panes=mix(panes,vec3(.673,.637,.584),mullion*(1.-smoothstep(.037,.24,pitch)));
        panes+=.105*pow(1.-abs(facing),3.);
        float frame=1.-smoothstep(.023,.039+filtering,abs(row));
        float strip=step(.79,hash(vec2(id.x,n.x*3.89)));
        vec3 stone=mix(top,top*vec3(.796,.749,.684),strip*.65);
        stone=mix(stone,vec3(.815,.774,.679),frame*(1.-haze));
        top=mix(stone*(.8+.14*tone+.066*corner),panes,aperture);
        float lip=(1.-smoothstep(.0,filtering+.014,abs(window.y-.127)))*(1.-haze);
        top*=1.-.243*lip;
        EMISSION=vec3(.681,.412,.177)*dark*aperture*smoothstep(.51,.564,random)*(.13+.38*random);
    }else{
        if(axis.y>.2)top*=.868+.135*hash(floor(loc.xz*.182));
        if(season>2.5)top=mix(top,vec3(.841,.891,.931),smoothstep(.32,.9,axis.y));
    }
    EMISSION=campus_output(EMISSION);
    ALBEDO=campus_output(top);
    ROUGHNESS=.92;
}
