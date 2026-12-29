"""Distinguish a playable area from actual structures at the gates.

The university polygon is a land-use boundary, not a fence survey. The
player and the invisible physics bounds share 'walkable'. Only add a
visible fence from an observed run, never by tracing the campus polygon.
Local gate wings, sporting enclosures and handrails own their own geometry.
"""
from shapely.geometry import Point, box

from geo import boundary


def build(info, records, gate_sites):
    area = boundary.union(box(-15, 380, 15, 431))
    assert area.is_valid and area.geom_type == 'Polygon' and not area.interiors
    info['walkable'] = list(area.exterior.coords)
    # Mirror only the physical, documented fence runs. Never draw
    # map.walkable as a fence, not even where the two happen to meet.
    info['perimeter'] = [r['rail_path'] for r in records if r.get('rail_path')]
    # Use the actual portal centre for both the atlas and the navigation pin.
    # The mapped way node can be well into the adjoining street.
    portals = [('gate', '南校门')] + [(site[0], site[1]) for site in gate_sites]
    by_id = {rec['id']: rec for rec in records}
    info['gates'] = []
    for uid, label in portals:
        x, _, z = by_id[uid]['pos']
        assert area.contains(Point(x, z)), uid
        info['gates'].append([label, x, z])
