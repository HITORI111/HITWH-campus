shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
#include "res://scripts/campus_color.gdshaderinc"
uniform mat4 to_room;
uniform vec4 limits;
uniform vec4 elevation;
uniform float decks;
uniform float story_pitch=0.;
uniform sampler2D baked : filter_linear, repeat_disable;
uniform float dark = 0.;
uniform float season = 1.;
uniform bool full = true;
uniform bool aged = false;
uniform bool dining = false;
uniform float repeat_height=0.;
varying vec3 part;
varying vec3 part_normal;
uniform vec3 reading = vec3(0.,-100.,0.);
varying vec3 p;
varying vec3 n;
varying vec3 eye;
varying flat float kind;

void vertex(){
    part=VERTEX;
    part_normal=NORMAL;
    vec4 w = MODEL_MATRIX*vec4(VERTEX,1.);
    p = (to_room*w).xyz;
    n = normalize(mat3(to_room)*MODEL_NORMAL_MATRIX*NORMAL);
    eye = mat3(to_room)*(CAMERA_POSITION_WORLD-w.xyz);
    kind = round(COLOR.a*255.);
}

float hash(vec2 u){
    vec3 h=fract(u.xyx*vec3(.1031,.103,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float mist(vec2 u){
    vec2 i=floor(u);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(u));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
float grout(vec2 uv,float thickness){
    vec2 a=abs(fract(uv+.5)-.5);
    vec2 g=max(.0005*vec2(1.),fwidth(uv));
    vec2 b=(1.-smoothstep(vec2(thickness)-.52*g,vec2(thickness)+.52*g,a))*min(vec2(1.),vec2(2.*thickness)/g);
    return max(b.x,b.y);
}
// Coordinates follow a rotated desk or chair, even in a MultiMesh.
// Each face projects its long axis in metres. Soften the finish before
// grooves fall below a pixel, and retain the silhouette in light mode.
vec2 surface_uv(vec3 q,vec3 axis){
    vec3 a=abs(axis);
    return a.y>max(a.x,a.z) ? q.xz : a.x>a.z ? q.zy : q.xy;
}

float grain_veneer(vec2 q,float near_field){
    float curl=mist(q*vec2(1.43,4.14));
    float run=q.y+.035*curl+.009*sin(5.7*q.x+3.6*curl);
    float coarse=mist(vec2(1.83*q.x,24.*run));
    float fine=near_field*(1.-smoothstep(.002,.014,fwidth(run)));
    float detail=0.;
    if(fine>.001){
        detail=mist(vec2(4.74*q.x,119.*run+coarse*1.9))-.5;
    }
    return 1.+.078*(coarse-.5)+.036*(curl-.5)+.056*detail*fine;
}

float upholstery(vec2 q,float near_field){
    vec2 thread=q*vec2(236.,287.);
    float fade=near_field*(1.-smoothstep(.16,.84,length(fwidth(thread))));
    float weave=.0;
    if(fade>.001){
        weave=cos(thread.x*6.283)*cos(thread.y*6.283);
    }
    return .968+.068*mist(q*8.21)+fade*.042*weave;
}

void fragment(){
    vec3 face=normalize(n);
    vec3 aim=normalize(eye);
    if (dot(face,aim)<0.)face=-face;
    vec3 side=abs(face);
    vec2 uv=side.y>.68 ? p.xz : side.x>side.z ? p.zy : p.xy;
    float level=p.y>=elevation.w-.081 ? 3.:p.y>=elevation.z-.081 ? 2.:p.y>=elevation.y-.081 ? 1.:0.;
    float h=p.y-elevation[int(level)];
    if(story_pitch>0. && p.y>=elevation.y-.081){
        level=clamp(1.+floor((p.y-elevation.y+.081)/story_pitch),1.,decks-1.);
        h=p.y-elevation.y-(level-1.)*story_pitch;
    }
    if(repeat_height>.01)h=mod(h+.074,repeat_height)-.074;
    vec2 chart=clamp((p.xz*vec2(1.,-1.)-limits.xy)/limits.zw,vec2(.002),vec2(.998));
    vec3 light=texture(baked,vec2(chart.x,(chart.y+level)/decks)).rgb;
    vec3 c=COLOR.rgb;
    float facing=clamp(dot(face,aim),0.,1.);
    float edge=pow(1.-facing,3.);
    float sky=light.b*(1.-dark);
    float near_field=(1.-smoothstep(7.,31.,length(eye)))*float(full);
    vec2 footprint=fwidth(uv);
    float grain_fade=near_field*(1.-smoothstep(.0012,.0053,length(footprint)));
    float micro=(hash(floor(uv*398.))-.5)*grain_fade;
    float cloud=mist(uv*1.67);
    float lamp=light.g;
    // The atlas stores contact, luminaires and glazing separately. Bounce
    // from the walls reaches the backs of seats even in a windowless row.
    // Work in the same display palette as the authored swatches until output.
    float floor_face=(kind==1. || kind==9. || kind==18.) ? smoothstep(.78,.96,face.y) : .0;
    float contact=light.r*max(floor_face,exp(-max(0.,h)*2.95));
    float ambient=1.-.063*light.r-.407*contact;
    vec3 energy=mix(vec3(.810,.837,.863),vec3(.56,.585,.638),dark);
    energy+=lamp*mix(vec3(.228,.199,.146),vec3(.385,.312,.214),dark);
    // Warm light on horizontal surfaces, cool sky bounced onto walls.
    energy+=sky*mix(vec3(.167,.214,.255),vec3(.356,.295,.194),max(face.y,.0));
    energy+=vec3(.025,.018,.009)*(1.-dark)*smoothstep(.15,1.97,h);
    float direct=.888+.187*dot(face,normalize(vec3(-.59,.76,.38)))+.041*face.y;
    // Downward-facing soffits receive diffuse floor return.
    direct+=.078*max(-face.y,0.);
    energy*=ambient*direct;
    vec3 desk=p-reading;
    float beam=1.-smoothstep(.03,1.28,length(desk*vec3(1.13,.9,1.13)));
    energy+=vec3(.75,.54,.29)*beam*max(.0,.33-.67*desk.y);

    if (kind==5.){
        c*=vec3(1.24,1.25,1.27);
    }else if(kind==16.){
        c=mix(vec3(1.09,1.128,1.20)*(.96+.065*cloud),vec3(.23,.335,.478),dark);
    }else if(kind==17.){
        // Painted aluminium baffles under the atrium balcony.
        float band=grout(uv*vec2(5.6,.001)+.137,.147);
        c=energy*(c*(1.-.568*band)+.075*(1.-band));
    }else if(kind==18. || (dining && kind==1.)){
        // Polished stone. Reflect the existing pools of window and lamp
        // light across the floor instead of stamping a second grid of dots.
        vec3 ray=reflect(-aim,face);
        vec2 offset=ray.xz*min(9.,3.4/max(.18,ray.y));
        vec2 reflected=clamp(chart+offset*vec2(1.,-1.)/limits.zw,vec2(.002),vec2(.998));
        vec2 sources=texture(baked,vec2(reflected.x,(reflected.y+level)/decks)).gb;
        float sheen=dot(sources,vec2(.116,.24*(1.-dark)))*(.32+.68*edge);
        c*=energy*(.961-.182*grout(uv*1.226,.0048)+.037*(cloud-.5));
        c+=vec3(.915,.961,1.)*(sheen+.041*edge)*ambient;
    }else if(kind==6.){
        // Receding courtyard and nearer foliage move at different depths.
        // The glazing shows a proxy, not a survey of the opposite buildings.
        vec2 sight=vec2(dot(aim,vec3(face.z,0.,-face.x)),aim.y)/max(.24,facing);
        vec2 far_uv=uv-sight*28.;
        vec2 tree_uv=uv-sight*8.4;
        float horizon=far_uv.y;
        vec3 yard=mix(vec3(.61,.677,.51),vec3(.726,.77,.716),step(.72,fract(far_uv.x*.061)));
        c=mix(yard,mix(vec3(.99,1.031,1.06),vec3(.57,.766,.947),smoothstep(2.,32.,horizon)),smoothstep(-.5,.3,horizon));
        float roof=8.+8.*hash(vec2(floor(far_uv.x/28.),.5));
        vec2 win=abs(fract(far_uv/vec2(3.35,3.64))-.5);
        float frame=1.-smoothstep(.19,.276,max(win.x,win.y));
        float block=smoothstep(.25,1.,horizon)*(1.-smoothstep(roof,roof+.32,horizon))*smoothstep(.049,.064,fract(far_uv.x/28.));
        vec3 housing=mix(vec3(.922,.913,.847),vec3(.433,.562,.629),frame);
        c=mix(c,housing,.86*block);
        // A second, closer layer breaks the skyline into clusters. Use a
        // soft edge only at the silhouette so the pane stays transparent.
        float crown=.57*mist(tree_uv*.37)+.26*mist(tree_uv*1.62)+.17*mist(tree_uv*5.7);
        float branch=mist(tree_uv*vec2(.64,.91));
        float canopy=crown+.24*(branch-.5);
        float aa_leaf=clamp(fwidth(canopy),.015,.12);
        float mask=smoothstep(.475-aa_leaf,.535+aa_leaf,canopy)
                   *smoothstep(-1.5,.75,tree_uv.y)*(1.-smoothstep(4.,9.,tree_uv.y));
        vec3 tree=mix(vec3(.255,.435,.367),vec3(.637,.779,.395),smoothstep(.39,.78,crown));
        if(season<.5)tree=mix(tree,vec3(.969,.823,.786),smoothstep(.56,.74,branch));
        if(season>1.5)tree=mix(vec3(.719,.413,.206),vec3(.941,.785,.373),crown);
        if(season>2.5)tree=vec3(.79,.857,.875);
        c=mix(c,tree*(.86+.25*branch),.9*mask);
        c=mix(c,vec3(.127,.173,.239)+vec3(.66,.48,.259)*block*frame*step(.708,hash(floor(far_uv/3.5))),dark);
        // Exterior panes keep their simulated view. A shallow indoor
        // reflection slides over it as the viewer moves past the opening.
        vec3 ray=reflect(-aim,face);
        vec2 ceiling=(p.xz+ray.xz*3.8)/vec2(3.9,2.7);
        vec2 tile=abs(fract(ceiling+.5)-.5);
        vec2 aa=max(fwidth(ceiling),vec2(.008));
        vec2 strip=1.-smoothstep(vec2(.173,.037)-aa,vec2(.173,.037)+aa,tile);
        float lum=strip.x*strip.y*smoothstep(.12,.56,ray.y)
                 *(1.-smoothstep(.035,.25,length(aa)));
        vec3 room=mix(vec3(.183,.278,.313),vec3(.821,.897,.932),smoothstep(-.31,.63,ray.y));
        vec2 interior=uv+sight*5.83;
        float opening=(interior.x+.212*interior.y)/5.4;
        float width=max(.004,fwidth(opening));
        float offset=abs(fract(opening)-.5);
        float reflection=(1.-smoothstep(.017,.139+width,offset))*(1.-smoothstep(.083,.25,width));
        float streak=1.-smoothstep(.006,.022+width,offset);
        c=mix(c,room,.035+.209*edge+.064*dark);
        c+=mix(vec3(.13,.146,.154),vec3(.203,.149,.091),dark)*lum;
        c+=vec3(.056,.061,.068)*reflection*(.54+streak)*(1.-.9*dark);
    }else{
        float highlight=.0;
        vec2 surface=surface_uv(part,part_normal);
        // A large soft window and a smaller light strip provide two
        // lobe widths. The effective roughness varies by finish.
        vec3 ray=reflect(-aim,face);
        float broad=smoothstep(.04,.95,dot(ray,vec3(-.496,.79,.359)));
        float keylight=smoothstep(.75,.999,dot(ray,vec3(.273,.95,.152)));
        float available=.39+.47*lamp+.53*sky;
        // A broad side-light picks out the rolled edges without a mirror coat.
        float softbox=smoothstep(.68,.996,abs(dot(ray,normalize(vec3(.88,.32,.31)))));
        if(kind==20. || kind==23. || kind==24.){
            energy*=.996+.073*face.y-.078*max(-face.y,.0);
            energy+=vec3(.056,.043,.024)*max(.0,face.x)*(1.-dark);
        }
        if(kind==1. || kind==12.){
            vec2 grid=uv*(kind==12.?vec2(3.333,3.333):vec2(1.383,1.383));
            c*=.986+.03*hash(floor(grid))-.147*grout(grid,.0037)+micro*.03;
            highlight=(.039+.088*edge)*(.27+.72*lamp+.55*sky);
        }else if(kind==2. || kind==19. || kind==23.){
            // Timber and clear-coated veneer. Keep a readable top edge
            // without turning the whole tabletop into a mirror.
            c*=grain_veneer(surface,near_field)+.032*micro;
            float varnish=kind==23. ? 1. : .56;
            highlight=available*(.044*edge+.068*varnish*broad+.057*varnish*keylight+.092*softbox);
        }else if(kind==3. || kind==22.){
            // Brushed aluminium receives a narrow highlight. Painted
            // steel stays darker, including where the frame meets a leg.
            float paint=float(kind==22.);
            c*=.945+.041*cloud+.029*micro;
            highlight=available*(.095*edge+.099*broad+.125*keylight)*mix(1.,.58,paint);
        }else if(kind==20.){
            // Moulded shell, with broad daylight rolling over the radius.
            c*=.993+.023*micro;
            highlight=available*(.081*edge+.075*broad+.068*keylight+.122*softbox);
        }else if(kind==21.){
            c*=upholstery(surface,near_field);
            highlight=available*(.023*broad+.079*edge);
        }else if(kind==24.){
            // Satin laminate, quieter than varnish and ungrouted.
            c*=.993+.024*micro+.019*(cloud-.5);
            highlight=available*(.039*edge+.038*broad+.041*keylight);
        }else if(kind==25.){
            c*=.927+.017*micro;
            highlight=available*(.026*edge+.013*broad);

        }else if(kind==8.){
            c*=(1.-.18*grout(uv/.60,.0082))*(.987+.026*cloud);
            energy=mix(vec3(.755,.767,.791),vec3(.513,.539,.581),dark)
                   +lamp*vec3(.242,.224,.184)+.173*sky;
            energy*=1.-.05*smoothstep(.56,.85,light.r);
        }else if(kind==9.){
            c*=.973+.051*cloud+.04*micro+.025*(mist(uv*18.)-.5);
            highlight=.072*edge*(lamp+sky+.17);
        }else if(kind==10.){
            c*=1.-.383*grout(uv*vec2(12.,.001)+.3,.075);
        }else if(kind==11. || kind==4.){
            // LINEN also labels accessories, green leaves and dishware.
            if(kind==11.)c*=upholstery(surface,near_field);
            else c*=.944+.058*micro+.098*mist(uv*8.5);
            highlight=.079*edge+.024*available*broad;
        }else if(kind==13.){
            c*=.974+.04*cloud+.024*micro;
            highlight=.029*available*(.3+broad+.31*edge);
        }else if(kind==14.){
            energy=mix(energy,vec3(1.),.68);
        }else{
            c*=.984+.035*cloud+.041*micro;
        }
        if(kind>=20. && kind<=25.){
            // A short contact shadow under glides, not a stain at seat
            // height on ordinary walls or objects on other storeys.
            float foot=1.-smoothstep(.0,.087,max(.0,h));
            energy*=1.-.143*foot;
            highlight*=1.-.27*foot;
        }
        c=c*energy+vec3(.936,.959,1.)*highlight*ambient;
    }
    if(dining && kind==9.){
        // Restrict the fine joint pattern to the stone finish.
        float stone=mist(uv*5.8)+.63*mist(uv*13.3+cloud*1.83)-.815;
        c*=.986+.055*stone-.061*grout(uv*vec2(1.231,1.811),.003);
    }
    if(aged && kind!=5. && kind!=6.) {
        float s=mist(uv*5.7)*.43+mist(uv*19.3)*.32+mist(uv*71.)*.17+.08*cloud;
        float grime=smoothstep(.28,.68,s);
        float shoe=1.-smoothstep(.0,.71,h);
        if(kind==0. && abs(face.y)<.19){
            // Painted lower wall, stained at the skirting and under the windows.
            float tide=1.-smoothstep(1.092,1.108,h+.018*(s-.5));
            // The painted panels include their own blue-green pigment.
            // Keep the ochre patches in place without double-tinting panels.
            float painted=smoothstep(.03,.18,COLOR.b-COLOR.r);
            vec3 skirt=mix(vec3(.523,.726,.717),vec3(.927,1.018,.935),painted);
            c*=mix(vec3(1.017,.988,.921),skirt,tide);
            float low=exp(-2.38*max(0.,h-.133));
            float chips=smoothstep(.657,.792,s+.196*low+.096*(1.-smoothstep(.0,.139,abs(h-1.1))));
            c=mix(c,vec3(.607,.473,.31)*(.632+.51*cloud)*mix(1.,.713,dark),chips*.81);
            c*=.874+.179*cloud-.162*low*grime;
            float crack=abs(mist(uv*vec2(2.1,1.13)+.032*mist(uv*11.5))-.41);
            c*=1.-.31*(1.-smoothstep(.001,.009,crack))*smoothstep(.52,.689,s);
        }else if(kind==2. || kind==19. || kind==23.){
            vec2 wood=side.y>.6 ? part.zx:side.x>.6 ? part.zy:part.xy;
            float stains=mist(wood*vec2(4.7,29.)+.21*cloud);
            float grain=mist(wood*vec2(6.,121.)+.063*cloud);
            c*=vec3(.988,.904,.849)*(.847+.154*stains+.074*grain+.069*cloud);
            float edge_wear=kind==19.?smoothstep(.151,.314,part.x+.114*(s-.5)):shoe*.69;
            float scratches=mist(wood*vec2(9.,130.)+.16*sin(wood.x*9.));
            c=mix(c,vec3(.883,.676,.43),.62*edge_wear*smoothstep(.36,.71,s));
            c*=1.-.27*grime*shoe-.135*smoothstep(.725,.886,scratches)*near_field;
        }else if(kind==3. || kind==22.){
            // Cream enamel worn through around welded joints and ladder rungs.
            float join=1.-smoothstep(.025,.19,min(abs(h-1.752),abs(h-.439)));
            float wear=s+.084*shoe+.064*join+.065*mist(uv*3.62)-.106*smoothstep(2.05,2.36,h);
            c*=vec3(.959,.947,.879)*(.852+.224*cloud);
            c=mix(c,vec3(.433,.345,.234),smoothstep(.705,.819,wear));
            c=mix(c,vec3(.256,.245,.207),smoothstep(.794,.91,wear));
        }else if(kind==9.||kind==1.||kind==12.){
            vec2 q=uv*1.99;
            float joint=grout(q,.003);
            float ring=mist(uv*vec2(2.91,1.763));
            float patch=mist(uv*1.19+.489*mist(uv*3.71));
            c*=.805+.152*patch+.094*ring+.073*s-.168*joint;
            c*=vec3(.966,.964,.953);
            c*=1.-.167*light.r*shoe-.225*smoothstep(.625,.817,s+light.r*.129);
            float scuff=mist(mat2(vec2(.823,.568),vec2(-.568,.823))*uv*vec2(7.,123.));
            c*=1.-.215*smoothstep(.705,.91,scuff)*smoothstep(.49,.712,ring);
        }else if(kind==8.) {
            float leak=mist(uv*1.236+.42*mist(uv*4.07));
            c*=vec3(.992,.984,.944)*(.923+.134*s-.119*smoothstep(.68,.82,leak));
        }else if(kind==11. || kind==21.){
            c*=vec3(.935,.918,.839)*(.798+.276*cloud);
        }else if(kind==4. && side.y<.32){
            c*=.878+.141*cloud-.24*shoe*grime;
            c=mix(c,vec3(.576,.509,.401),.6*smoothstep(.622,.807,s+.064*shoe));
        }else c*=.852+.123*cloud;
    }
    ALBEDO=campus_output(pow(max(vec3(.0),c),vec3(2.2)));
}
