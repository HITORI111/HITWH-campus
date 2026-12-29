"""Correct short cuts and transverse humps on the final 1 m street grid.

Distances and slopes are gameplay estimates. Preserve the hill terraces,
water levels, entrance landings and footpaths. Reconcile the measured
in-game wheel profiles with the reported direction of the long climb.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
from shapely import get_coordinates, line_interpolate_point
from geo import roads, boundary

NORTH_STATION=24.5  # Estimated setback from the Tanhai / coastal road junction.

# Station smoothing in metres, nominal half pavement width. Shared
# intersections are fitted in one pass against the unmodified heights.
SECTIONS = {
    110496027:(9.,3.5), 287735331:(19.,7.),         # Tanhai and the coast
    110496025:(7.,4.5), 110496033:(5.,3.5),
    1262432759:(6.,4.), 657768308:(5.,3.5),
    142940667:(5.,3.5), 174449193:(7.,3.),
    135176921:(6.,3.5), 135176929:(6.,3.5),          # eastern returns
    142930332:(6.,3.5), 142930358:(7.,3.5),          # Xueyuan side streets
    142891311:(6.,3.5), 107493657:(5.,3.5),          # south loop
    657768286:(7.,3.5), 1226893277:(6.,3.),          # west residences
    657768327:(6.,3.5), 142940654:(5.,3.5),          # lake and stadium
    681575543:(10.,3.5), 657768310:(7.,3.5),         # east slopes
    657768291:(7.,3.5), 116521891:(6.,3.5),          # Hope / Yuanyao junction
    657768294:(6.,3.5), 1226893276:(5.,3.),
    142930334:(5.,3.5), 657768285:(5.,3.5),
}


def ramp(x):
    s=np.clip(x,0.,1.)
    return s*s*(3.-2.*s)


def finish(h):
    height=np.zeros_like(h)
    total=np.zeros_like(h)
    fade=np.zeros_like(h)
    extent=boundary.buffer(28)
    profiles={}
    for uid,(sigma,half) in SECTIONS.items():
        line=roads[uid].intersection(extent)
        assert line.geom_type=='LineString' and line.length>0,uid
        s=np.linspace(0,line.length,int(np.ceil(line.length/.5))+1)
        pts=get_coordinates(line_interpolate_point(line,s))
        # Centreline height and tangent. Extrapolate the local grade at an
        # endpoint so the approach does not produce a sharp level shelf.
        y=map_coordinates(h,[pts[:,1]+1100,pts[:,0]+800],order=1,mode='nearest')
        profile=gaussian_filter1d(y,sigma/s[1],mode='nearest')
        if uid==110496027:
            # Ease the final approach onto the level apron at the coast.
            profile+=(y[0]-profile[0])*(1-ramp(s/26.))
        profiles[uid]=(pts,s,profile,half)
    coast_pts,_,coast_y,_=profiles[287735331]
    for uid,(pts,s,profile,half) in profiles.items():
        if uid==110496025:
            # Match the junction on the coast without a short dip at the
            # limit of the inset road. Taper back before the uphill fork.
            coast=coast_y[np.argmin(np.linalg.norm(coast_pts-pts[-1],axis=1))]
            profile+=(coast-profile[-1])*(1.-ramp((s[-1]-s)/64.))
        grade=np.gradient(profile,s)
        tangent=np.gradient(pts,axis=0)
        tangent/=np.maximum(.001,np.linalg.norm(tangent,axis=1,keepdims=True))
        radius=half+6.5
        x0,z0=np.maximum([-800,-1100],np.floor(pts.min(axis=0)-radius)).astype(int)
        x1,z1=np.minimum([401,501],np.ceil(pts.max(axis=0)+radius+1)).astype(int)
        region=np.s_[z0+1100:z1+1100,x0+800:x1+800]
        zz,xx=np.mgrid[z0:z1,x0:x1]
        dist,k=cKDTree(pts).query(np.stack([xx,zz],axis=-1),distance_upper_bound=radius)
        valid=dist<radius
        ix=k[valid]
        dxz=np.stack([xx[valid],zz[valid]],axis=-1)-pts[ix]
        along=(dxz*tangent[ix]).sum(axis=1)
        target=profile[ix]+grade[ix]*np.clip(along,-2.,2.)
        # A shallow crown rather than a flat, unbroken asphalt slab.
        d=dist[valid]
        target-=.012*np.minimum(d,half)
        influence=1.-ramp((d-half)/6.5)
        if uid==110496025:
            # Smooth the Tanhai crossing. The north end joins two
            # separate hillside terraces. At the other end preserve the
            # pedestrian promenade, cycle court and canteen ramps.
            here=1.-ramp((abs(zz[valid]+531.)-54.)/24.)
            end=1.-ramp((s[-1]-s[ix]-70.)/27.)
            influence*=np.maximum(here,end)
        if uid==1262432759:
            influence*=1.-ramp((s[ix]-32.)/24.)
        if uid==657768308:
            # Preserve the plateau shared with the apartment connector.
            influence*=ramp((110.-xx[valid])/27.)
        weight=influence/(1.+.11*d*d)
        height[region][valid]+=weight*target
        total[region][valid]+=weight
        fade[region][valid]=np.maximum(fade[region][valid],influence)
    valid=total>0
    mean=height/np.maximum(total,1.e-7)
    filtered=gaussian_filter(mean,1.24)/np.maximum(gaussian_filter(valid.astype('f4'),1.24),1.e-6)
    # Leave the entrance planes untouched. These were registered to
    # exterior landings, and contain stacked walk surfaces at the library.
    z,x=np.ogrid[-1100:501,-800:401]
    for cx,cz,wx,wz in [(-186.,-714.,14.,18.),(151.,400.,31.,6.),
                       (-317.,-382.,42.,54.),(-320.,-163.,25.,35.)]:
        fade*=ramp(np.maximum(abs(x-cx)-wx,abs(z-cz)-wz)/7.)
    h+=fade*(filtered-h)
    # Keep the plinth and the hinge posts on one plane. Spread the
    # climb over the full outside approach, including the old gate site.
    _north_apron(h)
    _xuezi(h)
    _stadium_sag(h)
    import m_court
    m_court.grade(h)
    # Smooth only the three junctions where a short crest or sideways
    # tilt survived the lane fit. Never level the climbs to 13 / 14.
    _crossing(h,26,-172,9,.11,.0)      # Yuanyao / Hope
    _crossing(h,133,-112,7,.0,.0)      # east return
    _crossing(h,-306,-855,8,.16,.19)  # join the rising northern link


def _crossing(h,cx,cz,width,weight,lift):
    radius=width+12
    i,j=cz+1100,cx+800
    area=h[i-radius:i+radius+1,j-radius:j+radius+1]
    z,x=np.ogrid[-radius:radius+1,-radius:radius+1]
    distance=np.hypot(z,x)
    through=gaussian_filter(area,2.)
    centre=gaussian_filter(area,3.84)[radius,radius]
    apron=1.-ramp((distance-2.)/(width+8.))
    target=through+apron*(weight*(centre-through)+lift)
    area+=(1.-ramp((distance-width)/11.))*(target-area)


def _north_apron(h):
    line=roads[110496027]
    centre=line.interpolate(NORTH_STATION)
    tx,tz=line.coords[0]
    dx,dz=(centre.x-tx)/NORTH_STATION,(centre.y-tz)/NORTH_STATION
    assert abs(dx*dx+dz*dz-1.)<1.e-6
    x0,z0=int(centre.x)-47,int(centre.y)-53
    z,x=np.mgrid[z0:z0+100,x0:x0+99]
    area=np.s_[z0+1100:z0+1100+z.shape[0],x0+800:x0+800+x.shape[1]]
    # Positive U is the LEFT hand side when approaching from the coast.
    u=(x-centre.x)*dz-(z-centre.y)*dx
    v=(x-centre.x)*dx+(z-centre.y)*dz
    street=map_coordinates(h,[[tz+1100],[tx+800]],order=1)[0]
    # Ease onto the crossing and leave the leaves on a level threshold.
    # Let the remaining rise continue inside, short of the curb of N.
    gate=street+1.42
    t=np.clip((v+NORTH_STATION-2.)/(NORTH_STATION-9.),0.,1.)
    shoulder=.21
    change=np.where(t<shoulder,.5*t*t/shoulder,
                    np.where(t>1.-shoulder,1.-shoulder-.5*(1.-t)**2/shoulder,t-.5*shoulder))
    profile=street+(gate-street)*change/(1.-shoulder)
    # The inscription and the fence are on the north-west side of the
    # opening. Fit a short stone bed and taper it before the west facade.
    wing=ramp((v+15.5)/9.8)
    width=6.9+12.7*wing
    sides=(1.-ramp((u-width)/7.7))*(1.-ramp((-u-7.)/7.5))
    end=1.-ramp((v-4.8)/25.7)
    # Roll back to the N threshold outside the east pedestrian post.
    # At the name bed the bank rises over the entire depth behind
    # the railing. Avoid carving a second steep trench along the sign.
    flank=ramp((u-6.84)/4.3)
    shoulder=1.-ramp((v-.8+np.clip((u-9)*.191,0.,2.3))/10.9)
    end=end*(1.-flank)+shoulder*flank
    profile+=.32*ramp((u-6.8)/3.26)*wing
    blend=sides*end*ramp((v+NORTH_STATION-1.3)/10.7)
    h[area]+=blend*(profile-h[area])


def _xuezi(h):
    """Uphill from the track to Tanhai. Do not fit a DSM ridge to trees.

    The long view in 252 / 259.53, the N and library approaches in 233.9
    / 156 and the field account constrain direction and relative levels,
    not metre-accurate gradients. Station is -Z along this near axial route.
    Landings, rear streets, the stadium and the 7th dorm steps stay separate.
    """
    from scipy.interpolate import PchipInterpolator
    chain=np.array(roads[110496025].coords)
    # Limit to the long leg: the coastal return bends back to the west.
    chain=chain[:np.flatnonzero(-chain[:,1]>=846.)[0]+1]
    assert len(chain)>12 and np.all(np.diff(chain[:,1])<0.)
    z,x=np.ogrid[-870:61,-353:-260]
    s=-z
    axis=np.interp(s,-chain[:,1],chain[:,0])
    u=x-axis
    # The restaurant faces dorm 9 across the road at z=-382.35.
    # Keep the actual crosswalk tangent. Ease the former flat stretch
    # and distribute the abrupt climb to N over a longer run-up.
    stations=[-60.,-50.,0.,84.,145.,180.,245.,300.,350.,382.35,410.,454.,
              505.,548.,592.5,625.,664.,702.,738.,779.,814.,846.,870.]
    levels=[6.36,6.535,7.56,10.20,11.95,12.414,13.51,14.28,14.693,
            14.918,15.234,16.21,18.025,20.247,22.52,23.99,25.46,
            26.17,26.43,26.56,26.69,26.89,27.1]
    profile=PchipInterpolator(stations,levels)(s)
    # Rounded road crown. The promenade carries
    # the same climb up to the steps, then merges into the forecourt.
    edge=np.minimum(5.,np.sqrt(u*u+.64)-.8)
    target=profile-.010*edge
    front=(1.-ramp((s-314.)/48.))*ramp((s+49.)/19.)
    target+=front*.102*ramp((u-5.)/10.)
    west=5.35+3.2*ramp((s-212.)/27.)*(1.-ramp((s-320.)/36.))
    east=5.3+15.82*front
    east+=3.33*ramp((s-415.)/18.)*(1.-ramp((s-624.)/32.))
    # Leave the three sets of stairs and the custom entry platforms
    # on their reference elevations. In particular, do not pull up
    # dorm 9 or cut a ditch along the foot of the canteen staircase.
    dining=ramp((s-338.)/22.)*(1.-ramp((s-405.)/18.))
    east-=1.87*dining
    skirt=11.2-5.8*dining-4.05*ramp((s-133.)/13.)*(1.-ramp((s-194.)/18.))
    east_fade=14.-12.*dining
    # Carry the difference along the Tanhai and library side roads.
    # A short verge-width blend here would transfer the old steep
    # step from the through road to a perpendicular approach.
    tanhai=1.-ramp((abs(s-526.)-5.)/16.)
    library=1.-ramp((abs(s-649.)-7.)/14.)
    east_fade+=28.*tanhai+15.*library
    skirt+=14.*tanhai
    west_blend=1.-ramp((-u-west)/skirt)
    east_blend=1.-ramp((u-east)/east_fade)
    # The last few metres turn onto the northern link. Blend only
    # beyond the Tanhai entrance, never flatten the last block.
    blend=west_blend*east_blend*ramp((s+60.)/9.)*(1.-ramp((s-830.)/24.))
    band=h[230:1161,447:540]
    band+=blend*(target-band)


def _stadium_sag(h):
    """A shallow trough between M and the north stand, returning to grade
    in both directions. The visual depth is estimated. Keep the track,
    seating ring and the M entrance landing on their own fixed planes.
    """
    z,x=np.ogrid[39:66,-329:-201]
    chain=np.asarray(roads[110496033].coords)
    u=z-np.interp(x,chain[:,0],chain[:,1])
    bowl=1.-ramp((abs(x+259.)-8.)/48.)
    # Match the two original approach streets. The low point is at
    # about 51 m south, with an eased gutter between two shoulders.
    level=6.56+.0024*(x+261.)-.404*bowl
    pavement=level-.011*(np.sqrt(1.+u*u)-1.)
    # The stadium loop at z≈58 is also a road. Rise gently across
    # the two shoulders and end before the outer face of the stand.
    blend=(1.-ramp((abs(x+261.)-46.)/12.))*(1.-ramp((u-2.9)/7.91))
    blend*=ramp((z-43.42)/6.29)
    region=h[1139:1166,471:599]
    region+=blend*(pavement-region)
