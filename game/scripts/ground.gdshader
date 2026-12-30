shader_type spatial;
render_mode diffuse_lambert_wrap;
#include "res://scripts/campus_color.gdshaderinc"
uniform sampler2D pavement_map : filter_linear, repeat_disable;
uniform sampler2D edge_map : filter_nearest, repeat_disable;
uniform sampler2D land : filter_nearest, repeat_disable;
uniform float season=1.;
uniform float dark=0.;
uniform bool realism=true;
uniform sampler2D shade_map : filter_linear_mipmap, repeat_disable;
uniform sampler2D exterior : filter_linear_mipmap, repeat_disable;
uniform bool town=true;
// Local Sentinel-2 priors: September vigor, November persistence, brightness.
// Read as data (linear RGB), never as a photographic color texture.
uniform sampler2D meadow_map : filter_linear, repeat_disable;
varying vec3 wp;
varying vec3 slope;
float hash(vec2 p) {vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise(vec2 p){
 vec2 a=floor(p),t=smoothstep(vec2(0.),vec2(1.),fract(p));
 return mix(mix(hash(a),hash(a+vec2(1.,0.)),t.x),mix(hash(a+vec2(0.,1.)),hash(a+1.),t.x),t.y);
}
void vertex(){wp=VERTEX;slope=NORMAL;}
// Decode a local metric boundary with a 6-bit normal, fitted to the actual
// polygons. No interpolation of material IDs. Z is neighbour weight.
vec3 surface(vec2 uv, vec2 ddx, vec2 ddy){
    vec2 grid=uv*vec2(4800.,6400.);
    ivec2 idx=clamp(ivec2(floor(grid)),ivec2(0),ivec2(4799,6399));
    float base=round(texelFetch(land,idx,0).r*255.);
    vec2 code=round(texelFetch(edge_map,idx,0).rg*255.);
    float adjacent=mod(code.x,32.)-1.;
    if(adjacent<0.) return vec3(base,base,0.);
    float ang=(floor(code.x/32.)+mod(code.y,8.)*8.)*.09817477042;
    vec2 dir=vec2(cos(ang),sin(ang));
    float offset=floor(code.y/8.)*.005702474;
    float d=dot((fract(grid)-.5)*.25,dir)-offset;
    float aa=.010+.53*min(.25,abs(dot(ddx,dir))+abs(dot(ddy,dir)));
    return vec3(base,adjacent,smoothstep(-aa,aa,d));
}

// Distort the metre-scale patch boundaries without shifting roads or buildings.
// Uncorrelated rotations prevent the lower-resolution guide from imprinting
// a rectangular grid. Off the mapped area transition to a procedural hillside.
vec3 turf(vec2 p,float footprint,float n,float d){
 vec2 a=mat2(vec2(.8,.6),vec2(-.6,.8))*p;
 vec2 b=mat2(vec2(.28,-.96),vec2(.96,.28))*p;
 vec2 warp=vec2(noise(a*.041+b*.016),noise(b*.055+36.73))-.5;
 vec2 uv=(p+vec2(800.,1100.)+warp*7.)/vec2(1200.,1600.);
 vec2 boundary=min(uv,1.-uv)*vec2(1200.,1600.);
 float mapped=smoothstep(.0,42.,min(boundary.x,boundary.y));
 vec3 guide=mix(vec3(.47,.39,.4),texture(meadow_map,uv).rgb,mapped);
 float swale=noise(b*.019+warp*.94);
 float drift=noise(a*.085+b*.041+warp*1.8);
 float grain=noise(a*.83+swale*2.+warp);
 float scatter=noise(b*.32+drift*.91+warp+grain*.42);
 float clusters=mix(.5,noise((a+b)*1.47+scatter*1.1),1.-smoothstep(.18,.78,footprint));
 float patchiness=.29*(swale-.5)+.25*(drift-.5)+.245*(scatter-.5)+.14*(clusters-.5);
 float exposure=clamp(.5+dot(slope.xz,vec2(.8,1.7)),.0,1.);
 float vigor=clamp(.53+.53*(guide.r-.36)+.21*(guide.g-.38)-.24*(guide.b-.4)
            +patchiness-.14*(exposure-.5),0.,1.);
 float evergreen=smoothstep(.27,.87,guide.g+.26*patchiness);
 float dry=1.-smoothstep(.14,.51,vigor);
 float damp=smoothstep(.45,.87,vigor+.07*evergreen);
 // Mixed, warm field grasses, cool dense turf and undergrowth. The seasonal
 // response differs between open ground and persistent vegetation patches.
 vec3 healthy=vec3(.157,.295,.081);
 vec3 straw=vec3(.289,.327,.083);
 vec3 moist=vec3(.045,.158,.066);
 if(season<.5){
    healthy=vec3(.179,.358,.085);
    straw=vec3(.324,.343,.109);
    moist=vec3(.056,.207,.077);
 }
 if(season>1.5){
    healthy=vec3(.328,.279,.076);
    straw=vec3(.505,.326,.114);
    moist=mix(vec3(.181,.219,.055),vec3(.052,.143,.033),evergreen);
 }
 vec3 lawn=mix(mix(healthy,straw,dry),moist,damp);
 lawn*=1.+.28*(guide.b-.4)+.29*(n-.5)+.19*(scatter-.5)+.22*(clusters-.5)+.26*(grain-.5);
 // Low-amplitude sun-dried wisps break up open patches where a dense tree
 // cover would be implausible. Maintain the original contrast of nearby blades.
 float wisps=smoothstep(.54,.8,scatter*.64+clusters*.36);
 lawn=mix(lawn,straw,wisps*(.04+.24*dry)*(1.-evergreen));
 // Near-field occlusion from the overlapping blades; fade with their geometry.
 lawn*=mix(.71,1.,smoothstep(3.,15.,d));
 float fine=1.-smoothstep(.012,.095,footprint);
 if(fine>.001){
    float blade=noise(a*vec2(32.,8.)+clusters*2.)*.53+noise(b*vec2(18.,41.)+scatter)*.47;
    lawn*=1.+fine*(blade-.5)*.61;
 }
 return lawn;
}


// A 4.8 m period exactly fits full courses. Wrap the metric differences,
// never the shader input; bilinear filtering raw modulo values creates a
// stripe wherever a continuous route crosses the wrap point.
vec2 short_delta(vec2 diff) {
    return 4.8*(fract(diff/4.8+.5)-.5);
}
vec2 paver_coord(ivec2 xy) {
    return texelFetch(pavement_map,xy,0).gb*(4.8*255./256.);
}

// One material palette for both edge filtering and distant colour integration.
vec3 base_tint(float k){
    if(k==2.) return vec3(.176,.183,.193);
    if(k==3.) return vec3(.483,.451,.408);
    if(k==5.) return vec3(.948,.642,.13);
    if(k==6.) return vec3(.836,.839,.785);
    if(k==7.) return vec3(.066,.277,.063);
    if(k==8.) return vec3(.471,.099,.057);
    if(k==9.) return vec3(.242,.209,.175);
    if(k==10.)return vec3(.072,.25,.431);
    if(k==11.)return vec3(.392,.397,.383);
    if(k==12.)return vec3(.451,.134,.082);
    if(k==13.)return vec3(.106,.078,.043);
    if(k==14.)return vec3(.346,.329,.314);
    if(k==15.)return vec3(.482,.488,.465);
    if(k==16.)return vec3(.381,.195,.126);
    if(k==17.)return vec3(.456,.428,.379);
    return vec3(.156,.305,.067);
}
bool is_paved(float k){
    return k==3.||k==9.||k==11.||k==12.||k==15.||k==16.||k==17.;
}
// Distance-field joint profile with a very narrow sunlit bevel and a gently
// worn, darker recess. The fixed physical sizes disappear under minification.
float joint_luma(vec2 xy,vec2 size,float AA,float width,float chamfer){
    vec2 edge=size*.5-abs(xy);
    float d=min(edge.x,edge.y);
    float joint=1.-smoothstep(width-AA,width+AA,d);
    float bevel=1.-smoothstep(width,width+chamfer+AA,d);
    float light=step(0.,edge.y<edge.x ? xy.y : xy.x);
    return 1.-(.42*joint+(.12-.25*light)*bevel)*min(1.,width/AA+.14);
}
vec3 paving(vec2 uv, vec2 p, float k, float fp, float aggregate, float fleck, float edge) {
    vec3 stone=base_tint(k);
    float mineral=noise(p*.85+aggregate*.69);
    float close=1.-smoothstep(.06,.38,fp);
    bool border=k==12.||k==16.;
    vec3 patina=mix(vec3(.903,.93,.961),vec3(1.091,1.053,1.02),mineral);
    float dust=(fleck-.5)*.12;
    if(fp<.043){
        float speckle=noise(mat2(vec2(.8,.6),vec2(-.6,.8))*p*103.+fleck*.47);
        dust+=(smoothstep(.66,.95,speckle)-smoothstep(.70,.95,1.-speckle))
             *(.25*(1.-smoothstep(.006,.043,fp)));
    }
    stone*=patina*(.926+aggregate*.144+dust);
    if(close<.001)return stone;
    vec2 grid=uv*vec2(2400.,3200.)-.5;
    ivec2 cell=clamp(ivec2(floor(grid)),ivec2(0),ivec2(2398,3198));
    vec2 uv00=paver_coord(cell);
    vec2 du=short_delta(paver_coord(cell+ivec2(1,0))-uv00);
    vec2 dv=short_delta(paver_coord(cell+ivec2(0,1))-uv00);
    vec2 d2=short_delta(paver_coord(cell+ivec2(1,1))-uv00);
    vec2 xy=fract(grid);
    vec2 local=uv00+mix(du*xy.x,mix(dv,d2,xy.x),xy.y);
    float skew=length(du+dv-d2)+abs(length(du)-.5)+abs(length(dv)-.5)+abs(dot(du,dv));
    float confidence=1.-smoothstep(.22,.74,skew);
    float aa=clamp(fp*.45,.001,.128);
    // Names are materials, not evidence of measured module sizes.
    bool granite=k==15.;
    bool promenade=k==11.;
    bool garden=k==12.;
    bool clay=k==16.;
    bool cast=k==17.;
    bool band=k==9.;
    vec2 module=vec2(.80,.40);
    float relief=.013;
    float grout=.0045;
    bool axial=p.y>120.&&p.y<278.&&abs(p.x-2.2)<27.;
    if(granite || (axial&&k==3.)) module=vec2(.6,.6);
    if(promenade) module=vec2(.48,.48);
    if(garden) module=vec2(.32,.16);
    if(clay) module=vec2(.24,.12);
    if(cast) module=vec2(2.4,4.8);
    if(band) module=vec2(.4,.2);
    vec2 runs=local/module;
    float half_lap=step(.5,fract(floor(runs.y)*.5))*.5;
    if(garden || band || (k==3.&&!axial))runs.x+=half_lap;
    if(clay){
        // Alternate orthogonal pairs of 24×12 cm clay blocks. Each pair
        // occupies a single square in the path's own tangent frame.
        vec2 grid2=local/.24;
        bool turn=mod(floor(grid2.x)+floor(grid2.y),2.)>.5;
        if(turn) runs=local.yx/module;
        grout=.004;
        relief=.008;
    }
    vec2 tile=(fract(runs)-.5)*module;
    if(clay && mod(floor(local.x/.24)+floor(local.y/.24),2.)>.5)tile=tile.yx;
    vec2 center=p-2.*vec2(dot(du,tile),dot(dv,tile));
    float seed=noise(center*(cast?.41:4.94));
    float shade=joint_luma((fract(runs)-.5)*module,module,aa,grout,relief);
    vec3 color=stone;
    if(cast){
        // Washed aggregate has expansion cuts, not a tiled skin.
        float chips=noise(p*52.2+mineral);
        color*=vec3(1.,.996,.984)*(.961+.083*chips);
        shade=1.-.315*(1.-smoothstep(.006-aa,.006+aa,min(fract(runs.x),1.-fract(runs.x))*2.4));
    }else if(granite || promenade || (axial&&k==3.)){
        // Axial apron and the promenade in campus photos 10 and 26 have
        // intermixed silvery, dark grey and warm stone units.
        float course=mod(floor(runs.y)+floor(runs.x),2.);
        vec3 pale=mix(vec3(.923,.958,.996),vec3(1.086,1.048,.969),seed);
        float gain=granite?.31:.235;
        if(axial)gain=.36;
        color*=pale*(1.+gain*(seed-.5));
        if(axial) color*=mix(1.,.82,course);
        if(promenade){
            float trim=abs(abs(local.y-2.4)-1.2);
            color*=1.-.104*(1.-smoothstep(.11-aa,.11+aa,trim));
        }
    }else if(clay || garden){
        vec3 fired=mix(vec3(.69,.72,.75),vec3(1.24,1.22,1.14),seed);
        color*=fired;
    }else{
        color*=.842+.308*seed;
    }
    float reveal=confidence*(1.-smoothstep(module.y*.125,module.y*.72,fp));
    vec3 finish=mix(stone,color*shade,reveal);
    // Follow the verge, independent of the underlying bond chart. Retain
    // this continuous edge at walkway junctions where the bond changes.
    if(border){
        float stripe=1.-smoothstep(.025-aa,.038+aa,abs(edge-.24));
        float mortar=1.-smoothstep(.003,.012+aa,abs(edge-.289));
        finish=mix(finish,vec3(.616,.525,.386),stripe*.79);
        finish*=1.-mortar*.22;
    }
    return finish;
}

vec3 asphalt_at(vec2 p,float footprint,float n,float fleck,float edge){
    float rolled=noise(p*.124+n*.49);
    float granules=mix(.5,noise(p*71.),1.-smoothstep(.005,.033,footprint));
    float grade=.79+.19*n+.17*(rolled-.5)+.17*fleck+.32*(granules-.5);
    // Temperature shift on the drainage side of the granite shoulder.
    float gutter=1.-smoothstep(.05,.88,abs(edge));
    // Patchy binder and a slightly more abraded strip along the drain.
    float weather=mix(.5,noise(p*vec2(.71,.24)+.36*rolled),1.-smoothstep(.21,.62,footprint));
    vec3 aggregate=mix(vec3(.154,.164,.176),vec3(.196,.202,.206),weather);
    return mix(aggregate,vec3(.133,.15,.159),gutter*(.74-.2*rolled))*grade;
}
// Metric paint shapes matching tools/streets.py. Curbs, crossing stripes and
// bicycle warnings remain sharp even on shallow diagonals in the land mask.
const float MARKS[5] = { -485.,-301.,-189.,-90.,10. };
const float ZEBRA[10] = { -516.,-437.,-422.,-399.5,-371.,-357.8,-275.,-218.,-78.,39. };
float warning(float x, float z){
    float dist=9.;
    float dx=abs(abs(x)-1.8);
    for (int i=0;i<5;i++){
        float along=z-MARKS[i];
        float h=along*sign(x);
        float shaft=max(dx-.14,abs(h-.31)-1.79);
        float head=max(h+1.22,dx-(h+2.5)*.453125);
        float diamond=abs(dx*.862+.508*abs(along+9.)-.508)-.071;
        dist=min(dist,min(min(head,shaft),diamond));
    }
    return dist;
}
float crosswalk(float x,float z){
    float dist=99.;
    for (int i=0;i<10;i++) dist=min(dist,abs(z-ZEBRA[i]));
    float pitch=z< -341. && z> -411. ? 1.059 : .85;
    return max(max(abs(mod(x+.5*pitch,pitch)-.5*pitch)-.224,dist-1.54),abs(x)-4.15);
}

// Integrate distant footprints over the classified ground. A rotated
// lattice reduces shimmer at shallow angles; use only the local base tint
// for a changed label and retain the full shading on uniform surfaces.
vec3 far_sample(vec2 p,float k,vec3 here,vec3 grass){
    float other=round(texture(land,(p+vec2(800.,1100.))/vec2(1200.,1600.)).r*255.);
    if(other==k||other==4.)return here;
    return other==0.?grass:base_tint(other);
}

void fragment(){
 vec2 p=wp.xz;
 vec2 uv=(p+vec2(800.,1100.))/vec2(1200.,1600.);
 vec2 dxp=dFdx(p),dyp=dFdy(p);
 vec3 sx=dFdx(wp),sy=dFdy(wp);
 float footprint=max(length(dxp),length(dyp));
 vec3 mat=vec3(0.);
 if(all(greaterThan(uv,vec2(.0)))&&all(lessThan(uv,vec2(1.)))) mat=surface(uv,dxp,dyp);
 float k=mat.z>.5 ? mat.y : mat.x;
 float alt=mat.z>.5 ? mat.x : mat.y;
 float blend=min(mat.z,1.-mat.z);

 vec2 seam=texture(pavement_map,uv).ra;
 // The file stores a feathered signed field. Positive points toward paving
 // (or asphalt for the second component). The central metre is near-linear.
 float verge=(seam.x-.5)*1.36;
 float road=(seam.y-.5)*2.;
 // Academic promenade: smooth subpixel rules and kerbs following OSM 110496025.
 float lane=0.;
 float wear=0.;
 if(p.x> -340.&&p.x< -303.&&p.y> -519.&&p.y<37.){
    float centre=-327.63;
    centre=mix(centre,-322.35,clamp((44.26-p.y)/128.58,0.,1.));
    centre=mix(centre,-320.44,clamp((-84.32-p.y)/142.29,0.,1.));
    centre=mix(centre,-320.03,clamp((-226.61-p.y)/41.57,0.,1.));
    centre=mix(centre,-318.43,clamp((-268.18-p.y)/96.12,0.,1.));
    centre=mix(centre,-317.50,clamp((-364.30-p.y)/60.38,0.,1.));
    centre=mix(centre,-316.91,clamp((-424.68-p.y)/92.10,0.,1.));
    float dx=abs(p.x-centre);
    if(dx<4.5) {
       blend=0.;
       k=2.;
       float aa=clamp(footprint*.65,.002,.31);
       float cross_d=crosswalk(p.x-centre,p.y);
       float edge=min(abs(dx-3.6)-.067,min(warning(p.x-centre,p.y),cross_d));
       // The long-axis pixel footprint can be metres on a receding
       // road. Filter each stroke across its width, not along the lane.
       float across=clamp(.58*fwidth(p.x-centre),.002,.17);
       float yellow=1.-smoothstep(.087-across,.087+across,dx);
       if(p.y< -350. && p.y> -374.){
          yellow*=1.-smoothstep(.752-aa,.752+aa,abs(mod(p.y+364.32+1.51,3.02)-1.51));
       }
       float ink=clamp(.58*fwidth(edge),.002,.17);
       float white=1.-smoothstep(-ink,ink,edge);
       lane=white>yellow?white:-yellow;
       // Twin faint wear bands on each side of the street centre.
       float track=abs(abs(dx-1.96)-.776+.067*sin(.17*p.y));
       wear=1.-smoothstep(.05,.4,track);
    }
 }
 float n=noise(p*.37)*.5+noise(mat2(vec2(.8,.6),vec2(-.6,.8))*p*.063)*.5;
 float a=mix(.5,noise(p*22.),1.-smoothstep(.025,.17,footprint));
 float snow=step(2.5,season)*smoothstep(.035,.365,n+a*.075);
 if(season>2.5 && k==0.){
    // A light wind-scoured crust on exposed slopes, while the turf on the
    // sheltered lawns remains almost entirely snow-covered.
    float ridge=smoothstep(.03,.28,dot(slope.xz,vec2(-.69,.72)));
    float melt=smoothstep(.33,.76,noise(p*.078+n)+.18*(a-.5));
    snow*=1.-(.067+.14*ridge)*melt;
 }
 float field_snow=snow;
 vec3 col=vec3(0.);
 if(k==2.||k==14.){
    col=asphalt_at(p,footprint,n,a,road);
    if(k==14.){
       float repair=noise(p*.19+n*.51);
       float cast=1.-smoothstep(.005,.032,abs(fract(p.y*.125)-.5));
       col=mix(col,vec3(.37,.345,.33),.88)*(.90+.19*repair-.045*cast);
    }
    // Lighter grey binder in footage 04:12. Keep the same painted lines.
    if(realism && p.x> -337. && p.x< -294. && p.y<45. && p.y> -532. && k==2.){
        // Pale fine aggregate and transverse panel joints in the 04:12 and 04:18 views.
        float reach=smoothstep(.0,1.92,min(45.-p.y,p.y+532.));
        float joint=abs(mod(p.y+364.+.46,4.427)-2.2135);
        float cut=(1.-smoothstep(.006,.018+min(.19,footprint),joint))*(1.-smoothstep(.028,.148,footprint));
        float panel=hash(vec2(floor((p.y+364.+.46)/4.427),sign(p.x+318.5)));
        col=mix(col,mix(col*vec3(1.75,1.61,1.46),vec3(.509,.476,.448)*(.923+.099*a+.087*n),.829),reach);
        col*=1.+.067*(noise(p*vec2(.96,.27)+a*.23)-.5)+.028*(panel-.5)-cut*.366;
    }
    col*=1.-wear*(.049+.073*n);
    float paint=abs(lane)*(.949+.051*smoothstep(.14,.51,n+.34*a));
    col=mix(col,(lane<0.?vec3(.94,.65,.12):vec3(.89,.89,.83))*(.94+.119*a),paint);
    if(season>2.5)snow*=1.-.69*wear;
    snow*=smoothstep(.4,.76,n)*.74;
 }
 if(is_paved(k)){
    col=paving(uv,p,k,footprint,n,a,verge);
    // The landing strips and ring around the rotunda are light stone in
    // aerial 23, contrasting with the terracotta axes on either side.
    if(k==11. && p.x> -165. && p.x< -101. && abs(p.y+481.)<58.){
        col=mix(col,vec3(.854,.809,.707)*(.85+.284*col.r+.067*n),.823);
    }
    if(k==12. && p.x> -304. && p.x< -266. && abs(p.y+714.)<12.) {
        col=mix(col,vec3(.519,.411,.328)*(.924+.13*n+.041*a),.57);
    }
    snow*=k==3. ? .38+.58*n : .6+.4*n;
 }
 if(k==13.) col=vec3(.116,.087,.045)*(.63+.41*n+.25*a);

 ROUGHNESS=.93;
 if(k==5.) col=vec3(.95,.64,.14);
 if(k==6.) col=vec3(.89,.865,.75);
 if(k==7.) {
    float roll=smoothstep(-.16,.16,sin(p.y*.62832));
    col=mix(vec3(.052,.246,.056),vec3(.086,.316,.073),roll);
    col*=.83+.23*n+.11*a;
 }
 if(k==8.) col=mix(vec3(.424,.081,.052),vec3(.585,.145,.072),n)*(.86+.28*a);

 if(k==10.) col=vec3(.073,.25,.436)*(.79+.22*n+.20*a);

 // Granite kerbs and compacted earth along traversable edges.
 // Cold-day snow softens the contrast. No kerb is superimposed on water
 // retaining walls, sports markings, tree grates or pedestrian crossings.
 float aa=clamp(.58*fwidth(road),.003,.18);
 float verge_aa=clamp(.55*fwidth(verge),.003,.171);
 bool stone=is_paved(k);
 if(k==2. && abs(road)<.5 && verge>.29 && !(abs(p.x)<24. && p.y>278. && p.y<455.)){
    // Shoulder distances come from the centreline, never from white paint.
    float groove=1.-smoothstep(.14-aa,.16+aa,abs(road-.13));
    vec3 asphalt=asphalt_at(p,footprint,n,a,road)*(1.-.175*groove);
    if(realism && p.x> -337. && p.x< -294. && p.y<45. && p.y> -532.)asphalt=mix(asphalt*vec3(1.75,1.61,1.46),vec3(.509,.476,.448)*(.923+.099*a+.087*n),.829);
    vec3 kerb=mix(vec3(.307,.29,.259),vec3(.463,.439,.391),n*.6+a*.4);
    float reveal=1.-smoothstep(.086-aa,.11+aa,abs(road+.095));
    vec3 rim=mix(col,kerb,reveal);
    float join=1.-smoothstep(.34,.5,abs(road));
    col=mix(col,mix(rim,asphalt,smoothstep(-aa,.01+aa,road)),join);
 }
 if(k==0. || ((stone || k==2.)&&verge<.48)){
    // Deliberately uneven, desaturated strip of soil under the grass tips.
    vec3 green=turf(p,footprint,n,length(VERTEX));
    float silt=mix(.5,noise(p*4.36),1.-smoothstep(.08,.32,footprint));
    float erosion=verge+(silt-.5)*.11+(n-.5)*.15+(a-.5)*.052;
    float shoulder=smoothstep(-.52,-.055,erosion);
    vec3 dirt=mix(vec3(.156,.102,.051),vec3(.325,.241,.122),silt)*(.78+.42*a);
    vec3 rooted=mix(green,dirt,shoulder*(.59+.29*n));
    rooted*=1.-.16*smoothstep(-.14,.0,erosion);
    if(k==0. && verge<-.128){col=rooted;}
    else{
       // Low edge course on the paved side. Its narrow seam and contrasting
       // bevel never project a raised obstruction across a public walkway.
       float d=verge+.008*(a-.5);
       float lip=1.-smoothstep(.097-verge_aa,.106+verge_aa,abs(d-.061));
       float joint=1.-smoothstep(.008,.02+verge_aa,abs(d-.186));
       vec3 granite=mix(vec3(.27,.258,.231),vec3(.523,.506,.455),.39+.26*n+.31*a);
       float bevel=1.-smoothstep(.02,.059+verge_aa,abs(d-.041));
       vec3 border=mix(k==0.?granite:col,granite*(.92+.18*bevel),lip)*(1.-.24*joint);
       float weight=smoothstep(-.052-verge_aa,-.016+verge_aa,d);
       if(k==0.||verge<.13) blend=0.;
       col=mix(rooted,border,weight);
       snow=mix(field_snow,snow,weight);
    }
 }
 // For rare multiway corners only the dominant neighbour contributes.
 // Subpixel edges retain their true IDs without blending numeric labels.
 if(blend>.001 && alt!=4.){
    vec3 other=base_tint(alt);
    if(alt==0.) other=mix(other,vec3(.236,.182,.085),.71);
    col=mix(col,other,blend);
    if(stone && is_paved(alt))col*=1.-.26*blend;
 }
 if(footprint>.087 && (k!=0.||verge>-.61)){
    vec2 left=dxp*.35+dyp*.146;
    vec2 down=dyp*.35-dxp*.146;
    vec3 green=mix(vec3(.154,.294,.067),vec3(.304,.253,.086),step(1.5,season));
    vec3 integrated=far_sample(p+left,k,col,green)+far_sample(p-left,k,col,green)
                    +far_sample(p+down,k,col,green)+far_sample(p-down,k,col,green);
    float amount=smoothstep(.087,.379,footprint);
    col=mix(col,integrated*.25,amount*.8);
 }
 // Graded lake floor under the partially transparent surface. Resist
 // seasonal whiteout on submerged soil; the ice is a layer above it.
 if(k==4.){
    float gravel=noise(p*17.+a*.25);
    col=mix(vec3(.094,.086,.038),vec3(.217,.205,.124),n*.63+gravel*.37);
    col*=.76+.24*a;
    snow=.0;
 }
 // PLAZA_COMPASS: apply the inlaid star to col before tree shade and snow.
 // Image 11: dark stone centre, pale inner annulus, paired courses and 24 rays.
 // In 11 and 12 the inlay centre lies south of the curvature
 // centre of the colonnade, just clear of its inner line of pillars.
 vec2 centreline=(p-vec2(5.32,115.90))*1.234;
 float radius=length(centreline);
 if(radius<26. && k==15.) {
    float aa=clamp(footprint*.71,.007,.49);
    float lightness=dot(col,vec3(.29,.56,.15));
    vec3 mineral=col/max(.06,lightness);
    vec3 compass=vec3(.57,.546,.50);
    if(radius<6.) compass=mix(vec3(.214,.216,.21),compass,smoothstep(4.91-aa,4.91+aa,radius));
    if(radius>14.) {
       // Edge distance of one triangular wedge in the repeating sector.
       float t=mod(atan(centreline.y,centreline.x)+.1308997,.2617994)-.1308997;
       float side=radius*(cos(t)+4.033*abs(sin(t)));
       vec3 ray=mix(vec3(.239,.247,.255),vec3(.515,.29,.238),smoothstep(22.32-aa,22.32+aa,side));
       compass=mix(compass,ray,smoothstep(15.-aa,15.+aa,radius));
       compass=mix(compass,vec3(.603,.533,.46),smoothstep(22.3-aa,22.3+aa,radius));
       float course=min(min(abs(radius-22.58),abs(radius-23.03)),abs(radius-25.13));
       compass=mix(compass,vec3(.121,.141,.15),1.-smoothstep(.108-aa,.108+aa,course));
    }
    col=mix(compass*mineral*(.2+1.94*lightness),col,smoothstep(25.33-aa,25.33+aa,radius));
 }
 float contact=texture(shade_map,uv).r;
 // Relief in metres, limited to close dry stone, concrete and asphalt.
 // The tangent basis is projected from the actual sloped ground, so changing
 // cameras or rotating a UV chart cannot invert the light on a bevel.
 float contrast=dot(col,vec3(.25,.61,.14));
 float bump=(stone?.0029:.0009)*clamp(contrast*2.-.79,-.29,.21);
 vec2 grad=vec2(dFdx(bump),dFdy(bump));
 float relief=(1.-snow)*(1.-smoothstep(.014,.064,footprint));
 if((stone || k==2. || k==14.) && relief>.001){
    vec3 q=normalize(slope);
    vec3 bu=cross(sy,q),bv=cross(q,sx);
    float det=dot(sx,bu);
    vec3 delta=(bu*grad.x+bv*grad.y)*sign(det)/max(.00000032,abs(det));
    vec3 perturbed=normalize(q-relief*clamp(delta,vec3(-.142),vec3(.142)));
    NORMAL=normalize(mat3(VIEW_MATRIX)*perturbed);
    ROUGHNESS=clamp((stone?.758:.872)+.088*n+.084*(a-.5)-.066*wear,.62,.98);
 }
 float freckles=.0;
 if(contact>.035 && footprint<.28 && k!=4.){
    float leaves=noise(p*3.67+noise(p*1.39)*2.5);
    freckles=(leaves-.5)*.37*(1.-smoothstep(.078,.28,footprint))*(1.-dark);
 }
 col*=1.-(mix(.375,.485,smoothstep(80.0,190.0,length(VERTEX)))+freckles)*contact;
 // No photographic terrain texture. Read the campus exclusion, season
 // response, coastal distance and road silhouettes from aligned masks.
 vec4 context=texture(exterior,(p+vec2(2350.,2900.))/5120.);
 if(context.a>.001){
    vec3 outside=col;
    float shade=clamp(context.g/.073,.29,1.);
    if(town) {
        vec3 block=mix(vec3(.233,.233,.219),vec3(.372,.359,.307),n)*shade;
        float density=smoothstep(.127,.596,context.r);
        vec3 forest=mix(vec3(.143,.242,.085),vec3(.023,.099,.044),context.r);
        if(season>.5 && season<1.5)forest*=vec3(.907,1.018,.865);
        if(season>1.5)forest=mix(forest,vec3(.224,.156,.083),.64);
        forest*=.72+.34*n+.15*a;
        outside=mix(block,forest,density);
        float road0=smoothstep(.384,.533,context.g);
        vec3 city_road=mix(vec3(.366,.353,.344),vec3(.145,.16,.171),road0);
        outside=mix(outside,city_road*(.86+.224*n),smoothstep(.155,.396,context.g));
        snow*=1.-.73*road0;
        if(p.y>422. && p.y<689. && abs(p.x)<23.) {
            float t=smoothstep(434.,503.,p.y);
            float dx=abs(p.x+clamp((p.y-434.)*.0137,0.,3.99));
            float edge_aa=.08+min(.42,footprint);
            float curb=mix(10.,7.15,t);
            vec3 paving=mix(vec3(.253,.264,.272),vec3(.16,.18,.2),t)*(.911+.154*a);
            float yellow=1.-smoothstep(.045,edge_aa,abs(dx-.156));
            float shoulder=1.-smoothstep(.054,edge_aa,abs(dx-mix(7.35,6.67,t)));
            float dash=abs(mod(p.y,5.55)-2.775);
            float white=max(shoulder,(1.-smoothstep(.058,edge_aa,abs(dx-3.54)))*(1.-smoothstep(1.17,1.29+aa,dash)));
            paving=mix(paving,vec3(.949,.644,.114),yellow);
            paving=mix(paving,vec3(.873,.865,.824),white);
            outside=mix(outside,paving,1.-smoothstep(curb-.14,curb+.21+aa,dx));
        }
    }
    if(context.b<.621){
        float water=1.-smoothstep(.405,.443,context.b);
        vec3 sand=mix(vec3(.48,.382,.234),vec3(.737,.62,.411),.32+.68*n);
        outside=mix(sand,outside,smoothstep(.533,.621,context.b));
        vec3 gulf=mix(vec3(.022,.168,.278),vec3(.054,.392,.409),smoothstep(.034,.493,context.b));
        float shoal=noise(p*.033+n*.358);
        gulf*=.799+.32*shoal+.212*a;
        float breaker=smoothstep(.267,.424,context.b);
        float curl=sin(context.b*68.+noise(p*.072)*4.4-TIME*1.22);
        gulf=mix(gulf,vec3(.682,.793,.76),breaker*smoothstep(.34,.995,curl)*.543);
        outside=mix(outside,gulf,water);
        snow*=1.-water;
        EMISSION+=gulf*.137*water*context.a*(1.-dark);
    }
    col=mix(col,outside,context.a);
 }
 if(dark>.5 && abs(p.x-9.)<85. && p.y<75. && p.y>10.){
    vec2 lobby=(p-vec2(9.,29.3))/vec2(17.,13.);
    float glow=exp(-dot(lobby,lobby)*1.88);
    vec2 wing=vec2((abs(p.x-9.)-68.)/12.,(p.y-37.5)/10.);
    glow+=.51*exp(-dot(wing,wing));
    EMISSION=col*vec3(1.568,.868,.237)*glow;
 }
 EMISSION=campus_output(EMISSION);
 ALBEDO=campus_output(mix(col*(.954+a*.086),vec3(.666,.777,.876)*(.83+.194*n)*(1.-.24*contact),snow));
}
