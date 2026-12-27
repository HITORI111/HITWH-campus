"""Small, repeatable checks for the baked garden layout.

This checks the data product rather than the reference images: named garden
records must be present, the 学子园 mask must contain eight sizeable lawn bays,
and its four documented path axes must not fall back to grass.  It is meant to
run after ``tools/bake.py`` and does not modify the scene.
"""
from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy.ndimage import label
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import geo  # noqa: E402


EXPECTED = {
    "seagarden", "flowerbed", "lilac", "crabapple", "swan-rest",
    "moon_steps", "lake_walk", "xuezi-garden", "xuezi-pavilion","seagarden-long-stair","xuezi-formal",
}


def _material_grid():
    raw = zlib.decompress((ROOT / "game/data/land.bin").read_bytes())
    return np.frombuffer(raw, dtype="u1").reshape(6400, 4800)


def _park_components(mat):
    park = Polygon(geo.pts(657768288))
    minx, minz, maxx, maxz = park.bounds
    ix0, ix1 = int((minx + 800) * 4), int((maxx + 800) * 4) + 1
    iz0, iz1 = int((minz + 1100) * 4), int((maxz + 1100) * 4) + 1
    xs = -800 + (np.arange(ix0, ix1) + .5) / 4
    zs = -1100 + (np.arange(iz0, iz1) + .5) / 4
    xx, zz = np.meshgrid(xs, zs)
    inside = contains_xy(park, xx, zz)
    grass = inside & (mat[iz0:iz1, ix0:ix1] == 0)
    components, count = label(grass, structure=np.ones((3, 3), dtype="u1"))
    areas = np.bincount(components.ravel())[1:] / 16.0
    return park, sorted((float(a) for a in areas if a > 20.0), reverse=True)[:12]


def _axis_coverage(mat, line):
    values = []
    for d in np.linspace(0, line.length, 61):
        p = line.interpolate(float(d))
        col = int((p.x + 800) * 4)
        row = int((p.y + 1100) * 4)
        values.append(int(mat[row, col]))
    # The route may end on a lawn cell where OSM and the drawing do not meet;
    # require the centre 90% to be a mapped surface.
    return sum(v == 0 for v in values[3:-3]) <= 2, sorted(set(values))


def _apron_check(mat,records):
    # New pockets are overlay geometry. Every inner and outer ring must
    # still land on original grass, not on the circulation network.
    import streets
    parks=[records[k] for k in ('xuezi-west-garden','xuezi-east-garden','south-gate-garden')]
    promenade=streets.strip(streets.WALK,-9.5,9.5,-360.,-75.)
    drive=streets.strip(streets.DRIVE,-8.7,10.,-360.,-75.)
    samples=0
    for park in parks:
        assert park['count']>90 and park['planting']
        for patch in park['planting']:
            a,b=patch['radii'];x,z=patch['center'];t=patch['angle']
            v=np.linspace(0.,2*np.pi,48,endpoint=False)
            for scale in (0.,.54,.88,1.):
                px=x+scale*(a*np.cos(v)*np.cos(t)-b*np.sin(v)*np.sin(t))
                pz=z+scale*(a*np.cos(v)*np.sin(t)+b*np.sin(v)*np.cos(t))
                assert not contains_xy(promenade,px,pz).any()
                assert not contains_xy(drive,px,pz).any()
                assert (mat[((pz+1100)*4).astype(int),((px+800)*4).astype(int)]==0).all()
                samples+=len(v)
    pavilion=records['1226934978']
    assert pavilion['pavilion_count']==len(pavilion['walk_surfaces'])==3
    for rec,deck in zip(pavilion['pavilions'],pavilion['walk_surfaces']):
        assert np.allclose(rec['center'],deck['center'])
        assert abs(rec['deck']+pavilion['pos'][1]-deck['y'])<.001
        assert np.allclose(deck['span'],rec['side'])
    print('Ground checks',samples,'planted samples on clean grass, three independent pavilion decks')

def main():
    data = json.loads((ROOT / "game/data/world.json").read_text())
    records = {str(item["id"]): item for item in data["nodes"]}
    missing = sorted(EXPECTED - records.keys())
    if missing:
        raise SystemExit("missing garden records: " + ", ".join(missing))
    empty = sorted(k for k in EXPECTED if records[k].get("count", 1) == 0)
    if empty:
        raise SystemExit("empty garden meshes: " + ", ".join(empty))

    mat = _material_grid()
    _apron_check(mat,records)
    park, areas = _park_components(mat)
    if len(areas) < 8:
        raise SystemExit(f"学子园 grass bays {len(areas)} < 8: {areas}")
    for key in ("xuezi-garden", "xuezi-pavilion"):
        x, _, z = records[key]["pos"]
        if not park.contains(Point(x, z)):
            raise SystemExit(f"{key} is outside the park outline")

    assert len(areas)==8 and records['xuezi-formal']['hedge_length']>550
    x,y,z=records['xuezi-pavilion']['pos']
    assert -516<x<-477 and -351<z<-330
    assert (mat[round(4*(z+1100-2.36)):round(4*(z+1100+2.36)),
                round(4*(x+800-2.86)):round(4*(x+800+2.86))]!=0).all()
    from pack_scene import source, DATA
    o=records["seagarden-long-stair"]
    geom=np.memmap(DATA/'geometry.bin','<f4','r')
    steps=source(geom,o)[:,:3].reshape(-1,36,3)+o['pos']
    assert len(steps)==len(o['walk_surfaces'])==38
    assert sum(o['riser_counts'])==32
    end=None
    for stair,s in zip(steps,o['walk_surfaces']):
        p=np.array(s['center'])
        a=s['yaw']
        axes0=np.asarray([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        local=(stair[:,[0,2]]-p)@axes0
        assert np.allclose(np.ptp(local,axis=0),s['span'],atol=.004)
        assert np.allclose(local.mean(axis=0),0.,atol=.004)
        assert abs(stair[:,1].max()-s['y'])<.003
        delta=s['span'][1]*s['slope']/2.
        if end is not None:assert abs(s['y']-delta-end)<.001
        end=s['y']+delta
    print('38 tread and landing meshes match their supports. Pavilion on north side, hard floor checked.')
    axes = {
        "north-south": geo.roads[657768289],
        "east-west": geo.roads[657768290],
        "west-secondary": LineString([(-516, -350), (-516, -273)]),
        "east-secondary": LineString([(-443, -350), (-443, -273)]),
    }
    for name, line in axes.items():
        ok, values = _axis_coverage(mat, line)
        if not ok:
            raise SystemExit(f"{name} contains grass cells: materials={values}")

    print("garden records", len(EXPECTED), "present")
    print("xuezi lawn bays", len(areas), "areas_m2", [round(a, 1) for a in areas[:8]])
    print("xuezi path axes", ", ".join(axes))
    print("garden audit passed")


if __name__ == "__main__":
    main()
