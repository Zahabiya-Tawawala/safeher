"""Draw Folium maps with road-following routes from OSRM / OpenStreetMap."""

from functools import lru_cache

import folium
import requests

from routing import COLOURS, rating

DELHI_CENTRE = [28.6139, 77.2090]
OSRM_URL = "https://router.project-osrm.org/route/v1/driving/"


@lru_cache(maxsize=512)
def road_geometry(points):
    """Return a detailed road-following line for an ordered sequence of (lat, lon).

    The route's existing graph waypoints are passed to OSRM in order, so the
    displayed line follows roads while retaining the selected SafeHer path.
    Returns None if the routing service is unavailable or cannot route the leg.
    """
    if len(points) < 2:
        return list(points)

    # OSRM expects longitude,latitude (not latitude,longitude).
    coordinates = ";".join("{},{}".format(lon, lat) for lat, lon in points)
    try:
        response = requests.get(
            OSRM_URL + coordinates,
            params={"overview": "full", "geometries": "geojson", "steps": "false"},
            timeout=12,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("code") != "Ok" or not data.get("routes"):
            return None

        # GeoJSON coordinates are [longitude, latitude]; Folium needs [latitude, longitude].
        return [[lat, lon] for lon, lat in data["routes"][0]["geometry"]["coordinates"]]
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
        return None


def draw_map(locations, routes, chosen, start, goal, here=None):
    """Return a Folium map with road-following route lines.

    routes  - list from routing.find_routes (may be empty)
    chosen  - index of the highlighted route (drawn thick and last, so it sits on top)
    here    - place name of the user's current position during a trip, or None
    """
    def point(name):
        return [locations[name]["lat"], locations[name]["lon"]]

    the_map = folium.Map(location=DELHI_CENTRE, zoom_start=11)
    all_points = []
    routing_failed = False

    # Draw every route in the colour of its safety rating; the chosen one last and thicker.
    draw_order = sorted(range(len(routes)), key=lambda i: i == chosen)
    for i in draw_order:
        route = routes[i]
        waypoints = tuple(tuple(point(name)) for name in route["path"])
        road_points = road_geometry(waypoints)

        if road_points is None:
            # Clearly mark the fallback so a straight line is not mistaken for navigation.
            road_points = list(waypoints)
            routing_failed = True
            line_dash = "8, 10"
            tooltip = "Route {}: road directions unavailable; straight-line preview only".format(i + 1)
        else:
            line_dash = None
            tooltip = "Route {}: {:.1f} km, safety {:.0f}".format(
                i + 1, route["km"], route["safety"]
            )

        all_points.extend(waypoints)
        folium.PolyLine(
            road_points,
            color=COLOURS[rating(route["safety"])],
            weight=9 if i == chosen else 5,
            opacity=1 if i == chosen else 0.55,
            dash_array=line_dash,
            tooltip=tooltip,
        ).add_to(the_map)

    for name, colour in ((start, "blue"), (goal, "black")):
        if name:
            folium.Marker(point(name), tooltip=name, icon=folium.Icon(color=colour)).add_to(the_map)
            all_points.append(point(name))

    if here:
        folium.Marker(
            point(here),
            tooltip="You are here: " + here,
            icon=folium.Icon(color="green", icon="user", prefix="fa"),
        ).add_to(the_map)

    if len(all_points) > 1:
        the_map.fit_bounds(all_points)

    if routing_failed:
        warning = (
            '<div style="position: fixed; bottom: 18px; left: 18px; z-index: 9999; '
            'background: white; padding: 8px 12px; border: 1px solid #d99; '
            'border-radius: 6px; font-size: 12px;">'
            'Road directions could not be loaded. Dashed lines are approximate previews.</div>'
        )
        the_map.get_root().html.add_child(folium.Element(warning))

    return the_map
