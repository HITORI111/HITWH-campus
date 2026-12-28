shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
uniform float season = 1.0;
uniform float dark = 0.0;
uniform bool realism=true;
uniform bool facade_wash=false;
uniform bool gate_lighting=false;
varying vec3 pos;
varying vec3 norm;
varying vec3 local_pos;
varying flat float id;
varying flat float variant;
float hash(vec2 p) {return fract(52.982*fract(dot(p,vec2(0.06711056,0.00583715))));}
float undulation(vec2 uv){
 vec2 base=floor(uv);
 vec2 f=smoothstep(vec2(0.),vec2(1.),fract(uv));
 return mix(mix(hash(base),hash(base+vec2(1.,0.)),f.x),mix(hash(base+vec2(0.,1.)),hash(base+1.),f.x),f.y);
}
// A lattice in world metres keeps the leaf scale the same on the face
// and on the crown. Two independent projections avoid diagonal smearing.
vec3 clipped_leaves(vec3 p,vec3 rgb,vec3 facing) {
    vec3 a=abs(facing);
    vec2 uv=a.y>max(a.x,a.z)?p.xz:a.x>a.z?p.zy:p.xy;
    vec2 g=mat2(vec2(.904,.427),vec2(-.427,.904))*uv;
    float coarse=undulation(g*2.76+vec2(p.y,p.x)*1.25);
    float mottled=undulation(g*9.74+.61*coarse);
    float brightness=.61+.37*coarse+.321*mottled;
    float near=1.-smoothstep(.009,.049,max(length(dFdx(g)),length(dFdy(g))));
    if (near>0.) {
        vec2 st=g*vec2(18.2,21.56)+.87*mottled;
        vec2 q=floor(st);
        float seed=hash(q+vec2(8.1,12.4));
        vec2 point=fract(st)-.5+vec2(seed-.5,hash(q-4.6)-.5)*.39;
        vec2 axis=vec2(cos(6.283*seed),sin(6.283*seed));
        vec2 xy=vec2(dot(point,axis),dot(point,vec2(axis.y,-axis.x)));
        float silhouette=length(xy*vec2(1.59,2.584));
        float plane=1.-smoothstep(.613,.929,silhouette);
        float glint=.55+.6*plane+.296*(seed-.5)+.174*xy.y;
        brightness*=mix(1.,glint,near);
        brightness+=.41*near*smoothstep(.83,.96,seed)*plane;
    }
    return rgb*brightness*mix(vec3(.63,.784,.723),vec3(1.21,1.04,.81),mottled);
}
void vertex(){
    local_pos=VERTEX;
    id=round(COLOR.a*255.);
    pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    norm=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    variant=hash(floor(MODEL_MATRIX[3].xz));
    if(id==11.&&season>2.5) VERTEX=vec3(0.);
    if(id==24.||id==25.){
        float wobble=sin(TIME*1.731+pos.z*2.67+pos.x*2.13);
        VERTEX.y+=.017*wobble;
        VERTEX.x+=.051*max(.0,VERTEX.y)*sin(TIME*1.07+pos.z);
        float progress=season<.5?.716:(season>1.5?.912:1.);
        VERTEX*=progress;
        if(season>2.5 || (id==25. && season!=1.))VERTEX=vec3(0.);
    }
    if(id==8.) {
        VERTEX.x+=sin(TIME*1.7+pos.x*1.3+pos.z*.65)*.07*max(0.,VERTEX.y);
        if(season>2.5)VERTEX.y*=.3;
    }
    if(id==3.||id==5.) {
        VERTEX.x+=sin(TIME*1.25+pos.x*.76+pos.y*.25+pos.z*.15)*.055;
        if(season>2.5) VERTEX=vec3(0.);
    }
}
void fragment(){
    vec3 col=COLOR.rgb;
    float win=0.;
    float frost=step(2.5,season);
    float gloss=.0;
    if(id==6.||id==7.){
        vec2 t=fract(UV);
        float u=abs(t.x-.5);
        float j=step(.16,t.y)*step(t.y,.82);
        float modern=step(6.5,id);
        win=step(u,mix(.302,.358,modern))*j;
        float f=hash(floor(UV)+variant);
        col*=mix(1.,.70,step(.952,t.y));
        col=mix(col,vec3(.16,.19,.23),step(t.y,.1)*modern);
        col=mix(col,vec3(.37,.40,.41),step(u,.365)*step(.106,t.y)*step(t.y,.16));
        col=mix(col,vec3(.028,.096,.148)*(.55+f*.92),win);
        float edge_distance=min(mix(.302,.358,modern)-u,min(t.y-.16,.82-t.y));
        float detail=1.-smoothstep(.04,.24,length(fwidth(UV)));
        col*=1.-win*detail*.41*(1.-smoothstep(.012,.048,edge_distance));
        col=mix(col,vec3(.055,.067,.073),detail*win*(1.-smoothstep(.008,.018,edge_distance)));
        float frame=max(step(u,.017),step(abs(t.y-.63),.021));
        col=mix(col,vec3(.42,.45,.46),frame*win);
        win*=1.-frame;
        EMISSION=vec3(1.,.59,.205)*dark*step(.69,f)*win;
    }
    if(id==1.||win>.5){
        float refl=pow(1.-clamp(abs(dot(NORMAL,VIEW)),0.,1.),2.);
        col+=vec3(.055,.12,.17)*(.22+refl+smoothstep(5.,28.,pos.y)*.54)*(1.-dark);
        // Directional glass: a softer skyline in the lower pane and a sky gradient above.
        vec3 bounce=reflect(normalize(pos-CAMERA_POSITION_WORLD),normalize(norm));
        float horizon=smoothstep(-.09,.34,bounce.y+.018*sin(pos.x*.65+pos.z*.35));
        float glint=pow(max(0.,dot(bounce,normalize(vec3(.55,.5,.68)))),22.);
        col*=.67+.46*horizon;
        col+=vec3(.055,.108,.13)*horizon*(1.-dark)+vec3(.16,.138,.112)*glint;
        gloss=.66;
        if (id==1.) EMISSION+=vec3(1.,.60,.25)*dark*step(.59,hash(floor(pos.xz*.25)+floor(pos.y*.23)))*.86;
    }
    if(id==19.){
        // Dark glass set back beneath deep eaves, also used by narrow
        // service bays. The frame occludes most of the bright sky.
        float fresnel=pow(1.-abs(dot(NORMAL,VIEW)),2.);
        vec3 bounce=reflect(normalize(pos-CAMERA_POSITION_WORLD),normalize(norm));
        float horizon=smoothstep(-.28,.12,bounce.y);
        col=col*.54+mix(vec3(.012,.024,.027),vec3(.043,.075,.112),horizon)*(.63+.67*fresnel)*(1.-dark);
        gloss=.43;
        EMISSION=dark*step(.64,hash(floor(pos.xz*.25)+floor(pos.y*.23)))*vec3(.468,.289,.117);
    }
    if((id==0.||id==6.||id==7.) && win<.5 && abs(norm.y)<.18) {
        vec2 plane=vec2(dot(local_pos.xz,vec2(norm.z,-norm.x)),local_pos.y);
        float fade=1.-smoothstep(.07,.31,length(fwidth(plane)));
        vec2 panel=plane/vec2(1.48,.74);
        vec2 seam=abs(fract(panel)-.5);
        float mortar=smoothstep(.485,.499,max(seam.x,seam.y));
        col*=1.+fade*((hash(floor(panel))-.5)*.052-.098*mortar);
        if(id>5.)col*=.72+.28*smoothstep(.09,1.6,local_pos.y);
    }
    // Recessed windows have explicit reveals and UVs for just the clear opening.
    // The reflection is an analytic approximation of the tree belt, not ray tracing.
    if(id==16. || id==41. || id==37. || id==39. || (realism && id==1. && abs(norm.y)<.24)){
        vec3 dir=normalize(pos-CAMERA_POSITION_WORLD);
        vec3 outward=normalize(norm);
        if(dot(dir,outward)>0.)outward=-outward;
        vec3 bounce=reflect(dir,outward);
        float edge=clamp(-dot(dir,outward),.0,1.);
        float fresnel=.133+.665*pow(1.-edge,4.);
        vec3 projected=pos+bounce*(12./max(.21,edge));
        vec2 horizon=vec2(dot(projected.xz,vec2(outward.z,-outward.x)),projected.y-pos.y+local_pos.y);
        float treeheight=7.2+4.4*undulation(horizon*.076)+1.97*undulation(horizon*.4)+1.4*undulation(horizon*2.);
        float lawn=1.-smoothstep(.4,3.1,horizon.y);
        float sky=smoothstep(treeheight-1.,treeheight+1.,horizon.y);
        float sparkle=undulation(horizon*vec2(.61,.79)+.27);
        vec3 street=mix(vec3(.042,.104,.047),vec3(.185,.263,.077),sparkle);
        if(season>1.5)street=mix(vec3(.117,.081,.04),vec3(.456,.244,.066),sparkle);
        if(season>2.5)street=mix(vec3(.27,.286,.278),vec3(.612,.682,.711),sparkle);
        street=mix(street,vec3(.26,.247,.238),lawn);
        vec3 reflection=mix(street,mix(vec3(.601,.749,.851),vec3(.154,.381,.578),smoothstep(-.12,.63,bounce.y)),sky);
        reflection*=1.-dark*.86;
        if(id==16. || id==41.){
            // Parallax is confined to the room behind each framed window.
            float choice=hash(floor(COLOR.rb*1600.)+vec2(variant,floor(COLOR.g*2900.)));
            vec2 inner=UV+vec2(dot(dir,vec3(outward.z,0.,-outward.x))*.132,dir.y*.164)/max(.33,edge);
            float gather=.094+.347*choice;
            if(id==41.)gather=.037+.214*choice;
            float curtain=1.-smoothstep(gather,gather+.019,min(inner.x,1.-inner.x));
            float pleats=.79+.141*cos(87.*inner.x+choice*6.)+.047*cos(170.*inner.x);
            vec3 cloth=mix(vec3(.335,.295,.217),vec3(.393,.418,.413),choice)*pleats;
            vec3 room=mix(vec3(.015,.028,.034),cloth*.69,curtain);
            float lintel=smoothstep(.785,.81,inner.y);
            room=mix(room,vec3(.17,.174,.165),lintel);
            float occlusion=smoothstep(.0,.096,min(min(UV.x,1.-UV.x),min(UV.y,1.-UV.y)));
            col=mix(room*vec3(.684,.821,.911),reflection*vec3(.704,.871,.968),fresnel+.095)*(.65+.35*occlusion);
            EMISSION=dark*step(.566,choice)*vec3(1.,.626,.289)*(.21+.53*(1.-curtain))*(1.-.57*lintel);
            if(id==41.){
                col=mix(col,reflection*vec3(.34,.42,.52),.44);
                EMISSION*=.63;
            }
        }else if(id==39.){
            // Blue-grey refraction glass on the dining stair, much darker
            // than the recessed curtain wall on the library. The long bright
            // strips belong to physical mullions, not painted reflections.
            float exposure=.55+.156*undulation(horizon*.527)+.195*sky;
            vec3 film=mix(vec3(.009,.019,.039),vec3(.022,.045,.095),edge);
            float light=mix(.113,.269,1.-edge);
            col=mix(col*.265,film*exposure,.762)+reflection*vec3(.23,.354,.557)*light;
            EMISSION=vec3(.21,.274,.287)*dark*step(.603,hash(vec2(variant,floor(local_pos.y/4.13))));
        }else if(id==37.){
            // Recessed curtain wall at the library. Continuous reflections
            // cross several panes, while the lit interior stays behind them.
            float pane=floor(local_pos.y*.65);
            float ceiling=1.-smoothstep(.018,.059,abs(fract(local_pos.y*.843+.146*bounce.y)-.855));
            float stories=undulation(horizon*vec2(.074,.138));
            float hallway=.7+.28*stories+.15*undulation(horizon*.751);
            float back=smoothstep(.495,.63,abs(bounce.y));
            vec3 tall=mix(vec3(.055,.126,.191),vec3(.262,.471,.657),smoothstep(-.44,.34,bounce.y));
            vec3 glazing=mix(reflection,tall,.47+back*.367)*hallway;
            col=mix(col*vec3(.663,.658,.764),glazing,.19+fresnel*.471);
            EMISSION=glazing*(.216+.178*sky)*(1.-dark)+vec3(.64,.787,.879)*ceiling*(.044+.297*dark)
                     +vec3(.169,.141,.09)*dark*step(.371,hash(vec2(pane,variant)));
        }else{
            col=mix(col*.59,reflection*vec3(.596,.796,.955),min(.98,.18+fresnel));
        }
        gloss=.61;
    }
    if(id==17. || (realism && (id==0. || id==6.) && win<.5 && abs(norm.y)<.2)){
        vec2 q=vec2(dot(local_pos.xz,vec2(norm.z,-norm.x)),local_pos.y);
        float mineral=undulation(q*vec2(2.42,1.83)+variant);
        float stains=undulation(q*vec2(5.1,.37)+4.7+mineral*.13);
        float slope=1.-smoothstep(.0,1.4,local_pos.y+mineral*.28);
        float fiber=undulation(q*63.+stains*.06);
        col*=.955+.072*mineral+.037*(stains-.5)+.082*(fiber-.5)*(1.-smoothstep(.009,.078,length(fwidth(q))));
        col*=1.-.18*slope;
        col*=mix(vec3(.976,.968,.924),vec3(1.014,1.015,1.023),stains);
        gloss=.07;
    }
    if(id==21.){
        // Recessed, bronze-framed green blinds seen in H's 21 s view.
        float amount=hash(floor(COLOR.rg*1830.)+floor(local_pos.xz*.37));
        float depth=clamp(abs(dot(NORMAL,VIEW)),.0,1.);
        vec3 reflected=reflect(normalize(pos-CAMERA_POSITION_WORLD),normalize(norm));
        float glow=smoothstep(-.16,.21,reflected.y);
        float sight=UV.y+reflected.y*.09;
        float curtain=smoothstep(1.319-amount*1.454,1.36-amount*1.454,sight);
        float seam=1.-smoothstep(.009,.024,abs(UV.x-.5));
        vec3 glass=mix(vec3(.004,.012,.016),vec3(.045,.091,.113),glow)*(.452+.684*amount);
        vec3 fabric=vec3(.051,.205,.139)*(.498+.471*amount+.065*sin(UV.x*88.));
        col=mix(glass,fabric,curtain*.839)+vec3(.045,.088,.095)*pow(1.-depth,3.);
        col*=1.-.15*seam;
        col*=.43+.57*smoothstep(.01,.149,min(UV.x,min(1.-UV.y,1.-UV.x)));
        vec3 light=mix(vec3(.332,1.083,.796),vec3(1.81,1.427,.626),step(.63,amount));
        EMISSION=dark*light*(.496+.486*(1.-curtain))*(.018+.96*step(.46,amount));
        gloss=.498;
    }
    if(id==22.){
        EMISSION=dark*vec3(2.31,1.43,.596);
        gloss=.21;
    }
    if(id==28.){
        vec2 metric=local_pos.xz;
        float line=abs(fract(metric.x*3.88+.237*metric.y)-.5);
        float fade=1.-smoothstep(.017,.218,length(fwidth(metric)));
        col*=.97+.062*undulation(metric*3.)-.214*(1.-smoothstep(.03,.116,line))*fade;
        gloss=.212;
    }
    if(id==35.){
        vec2 grain=local_pos.xz*vec2(1.416,1.083)+local_pos.y*vec2(-.67,1.39);
        float distant=1.-smoothstep(.036,.149,length(fwidth(grain)));
        float depth=undulation(grain*1.824);
        float vein=sin(local_pos.y*9.471+local_pos.z*2.06+depth*4.3+undulation(grain*4.913)*1.006);
        float fleck=undulation(grain*54.316);
        vec3 mineral=mix(vec3(.089,.094,.098),vec3(.307,.293,.264),depth);
        mineral*=.835+.127*vein+.115*undulation(grain*8.021);
        mineral+=vec3(.077,.075,.057)*smoothstep(.778,.91,vein)*depth;
        mineral*=1.+distant*.421*(fleck-.5);
        mineral+=distant*.166*smoothstep(.813,.917,fleck);
        col=mix(mineral*vec3(.569,.682,.534),mineral,smoothstep(.415,1.206,local_pos.y+.354*depth));
    }
    if(id==34.){
        METALLIC=.396;
        gloss=.501;
        EMISSION+=col*(.273+.774*dark);
    }
    if(id==30. || id==31. || id==32. || id==33.){
        vec3 N=normalize(norm);
        vec3 V=normalize(CAMERA_POSITION_WORLD-pos);
        vec3 r=reflect(-V,N);
        float view=clamp(abs(dot(N,V)),0.,1.);
        float grazing=pow(1.-view,3.);
        vec3 band=vec3(.5,.66,.79)*(.31+.66*(1.-smoothstep(-.05,.75,r.y)));
        float crown=undulation(r.xz*vec2(21.,17.)+pos.zx*.034);
        float skylight=smoothstep(.04+.35*crown,.117+.39*crown,r.y);
        vec3 groundColor=mix(vec3(.123,.132,.133),vec3(.078,.121,.061)*(.47+.9*crown),smoothstep(-.25,.084,r.y));
        vec3 shine=mix(groundColor,band,skylight)*(1.-dark*.903);
        if(id==30.) {
            float clear=.062+.386*grazing;
            col=mix(col*(.68+.27*smoothstep(.2,.91,local_pos.y)),shine,clear);
            gloss=.603;
            METALLIC=.29;
            CLEARCOAT=.67;
            CLEARCOAT_ROUGHNESS=.22;
        }else if(id==31.) {
            col=mix(col*.624,shine*vec3(.68,.82,.92),.289+.427*grazing);
            gloss=.748;
            METALLIC=.195;
        }else if(id==32.) {
            col=col*.596+shine*.526;
            METALLIC=.707;
            gloss=.665;
        }else{
            col=mix(col,shine,.115+.174*grazing);
            gloss=.532;
        }
    }
    if(id==20.){
        float aggregate=undulation(pos.xz*37.8);
        float age=undulation(pos.xz*1.588);
        col*=.82+.116*age+.14*aggregate;
        gloss=.04;
    }
    if(id==12.) {
        // Cut stone, without the full-height facade seams.
        vec2 q=pos.xz+pos.y*vec2(.53,.11);
        float fine=1.-smoothstep(.018,.097,length(fwidth(q)));
        col*=.953+.069*undulation(q*.78)+.038*undulation(q*4.4);
        col*=1.+fine*(hash(floor(q*134.))-.5)*.144;
    }
    if(id==2.) EMISSION=col*(.42+dark*3.5);
    if(id==3.||id==5.){
        if(season<.5) col=id==5.?mix(vec3(.55,.21,.29),vec3(1.,.72,.75),smoothstep(.035,.27,col.g)):col*vec3(1.,1.48,.82);
        if(season>1.5) col=mix(vec3(.85,.16,.026),vec3(1.,.58,.045),variant)*(.39+1.86*col.g);
        col*=.69+.43*variant;
        col*=.85+.21*smoothstep(1.2,7.2,local_pos.y);
    }
    if(id==8.) {
        if(season<.5)col=mix(col,vec3(.287,.42,.096),.87);
        if(season>2.5)col=vec3(.37,.24,.1);
        col*=.87+.27*variant;
    }
    if(id==4.) {
        col=clipped_leaves(pos,col,norm)*(.809+.255*variant);
        col*=season<.5?vec3(.917,1.2,.938):season>1.5?vec3(1.088,.845,.804):vec3(1.);
        BACKLIGHT=col*.12;
    }
    if(id==3.||id==5.){
        vec2 uv_leaf=local_pos.xz*vec2(8.9,11.)+local_pos.y*vec2(-7.,4.2);
        float fade=1.-smoothstep(.44,1.61,length(fwidth(uv_leaf)));
        col*=mix(1.,.78+.42*hash(floor(uv_leaf)),fade);
        float canopy=undulation(pos.xz*1.2+pos.y*vec2(.44,1.07));
        col*=.754+.431*canopy;
    }
    if(id==3.||id==5.){
        vec2 leaf=local_pos.xz*9.8+local_pos.y*vec2(-7.,4.2);
        float fading=1.-smoothstep(.45,1.25,length(fwidth(leaf)));
        col*=mix(1.,.814+.356*hash(floor(leaf)),fading);
    }
    float snow=smoothstep(.22,.79,norm.y+hash(floor(pos.xz*3.))*.15)*frost;
    if(id==38.){
        vec3 refl=reflect(normalize(pos-CAMERA_POSITION_WORLD),normalize(norm));
        float a=smoothstep(.0,.82,refl.y);
        vec3 daylight=mix(vec3(.053,.226,.372),vec3(.146,.461,.701),a);
        col=mix(col,daylight,.734);
        EMISSION=daylight*(.118+.196*a)*(1.-dark);
        gloss=.604;
    }
    if(id==36.){
        // Library step wear and the uneven, partly cleared snow visible
        // in photo 44. The centre and the tread edge wear independently.
        vec2 q=local_pos.zx+vec2(.0,local_pos.y*.817);
        float weather=undulation(q*vec2(.781,1.698));
        float fleck=undulation(q*vec2(5.1,11.3));
        float fine=1.-smoothstep(.026,.149,length(fwidth(q)));
        col*=.79+.216*weather+.168*fleck+.088*fine*(hash(floor(q*99.))-.5);
        float traffic=1.-smoothstep(.469,2.76,abs(abs(local_pos.z)-5.412)+.67*weather);
        col*=1.-traffic*.135;
        float cover=smoothstep(.312,.701,.705*weather+.33*fleck+.031-traffic*.206);
        snow=mix(snow*(.306+.677*cover),.71*cover,smoothstep(.0,.566,1.-abs(norm.y)))*frost;
        gloss=.096;
    }
    col=mix(col,vec3(.86,.92,.98),snow*.97);
    if(id==24.||id==25.){
        if(season<.5)col*=vec3(1.06,1.31,1.067);
        if(season>1.5)col*=vec3(1.26,.81,.55);
        col*=.94+.14*undulation(pos.xz*13.);
        vec3 n=normalize(norm);
        if(n.y<0.)n=-n;
        NORMAL=normalize(mat3(VIEW_MATRIX)*n);
        gloss=.168;
    }
    if(gate_lighting){
        vec3 q=abs(local_pos);
        float radius=min(abs(q.x-6.70),abs(q.x-13.28));
        float uplight=exp(-radius*radius/(.55+.062*q.y));
        float hood=1.-smoothstep(4.3,6.3,q.z);
        float wash=exp(-abs(q.y-10.96)*.61)*.32+uplight*.48;
        float v=min(abs(q.x-9.959),abs(q.x-3.031));
        float patch=exp(-v*v*.34-pow(min(q.z,abs(q.z-3.4)),2.)*.66);
        float rooflight=hood*patch*(.16+.56*abs(norm.y));
        col*=1.-.17*hood*(1.-smoothstep(5.1,8.2,q.y));
        if(id==0.||id==12.){
            EMISSION+=dark*col*vec3(1.21,.736,.394)*(rooflight+wash+.033);
        }
    }
    if(facade_wash){
        // Warm architectural uplights on H (358853967 at 05:18), with
        // separately controlled bands on the two upper setbacks.
        vec3 q=local_pos;
        float height=q.y;
        float wall=1.-smoothstep(.24,.65,abs(norm.y));
        if((id==0.||id==17.) && wall>.01){
            float band=abs(fract((q.x+.125*q.z)/7.163)-.5);
            float falloff=1.-smoothstep(.107,.235+.226*smoothstep(0.,22.,height),band);
            float floor_rim=1.-smoothstep(.076,2.46,min(abs(height-31.66),min(abs(height-39.66),min(abs(height-51.55),abs(height-64.23)))));
            float lights=.233+falloff*.19+.237*(1.-smoothstep(.0,12.,height))+.758*floor_rim;
            lights+=.14*smoothstep(28.,41.,height);
            float shade=smoothstep(.051,.63,col.r)*(.32+.68*wall);
            EMISSION+=dark*vec3(1.514,.781,.172)*lights*shade;
            col*=.76+.24*smoothstep(.0,2.21,height);
        }
        if(q.y>71.9&&q.y<86.6)EMISSION+=dark*vec3(.48,1.189,1.285)*(.38+.62*step(.5,fract(q.y*2.751)));
        if(id==19.&&height<8.3)EMISSION+=dark*vec3(.11,.069,.019);
    }
    ALBEDO=col;
    ROUGHNESS=.9-gloss;
    SPECULAR=.22+gloss*.52;
}
