"""SafeHer - the Streamlit user interface.  Run with:  streamlit run app.py

How the project is organised (read the files in this order):
    search.py        type-ahead place search            graph.py        CSV -> weighted graph
    safety_score.py  safety score and Dijkstra cost     dijkstra.py     Dijkstra + Yen's algorithm
    routing.py       start + goal -> ranked routes      map_view.py     draws the map
    about.py         About page text                    app.py          this file: the screen
"""

from datetime import datetime

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium
from streamlit_searchbox import st_searchbox

from about import show_about_page, show_how_it_works
from graph import load_locations
from map_view import draw_map
from routing import GREEN_MIN, ICONS, YELLOW_MIN, crime_level, find_routes, rating
from safety_score import SPEED_KMH, safety_score
from search import search
from styles import APP_CSS

# ---------------------------------------------------------------- 1. page setup
st.set_page_config(page_title="SafeHer", page_icon="🛡️", layout="wide")
st.markdown(APP_CSS, unsafe_allow_html=True)


@st.cache_data                      # read the CSV once, not on every click
def locations():
    return load_locations()


# ------------------------------------------- 2. remembering choices between clicks
# Streamlit re-runs this whole file on every click, so choices live in st.session_state:
#   start_place / dest_place  the chosen places       found  the route options from the last search
#   sid                       number of the search    trip   progress of "Start this route"

def place_box(role, label, hint):
    """A search box. Remembers the chosen place under st.session_state[role]."""
    version = st.session_state.get(role + "_ver", 0)      # a new version = a fresh empty box
    current = st.session_state.get(role)
    picked = st_searchbox(
        lambda text: search(text, locations()), label=label, key="{}_box_{}".format(role, version),
        placeholder="Selected: {}  (type to change)".format(current) if current else hint)

    seen_key = "{}_seen_{}".format(role, version)
    if picked and picked != st.session_state.get(seen_key):   # the user just picked something new
        st.session_state[seen_key] = picked
        st.session_state[role] = picked
        st.session_state.pop("found", None)                   # old routes no longer match
        st.session_state.pop("trip", None)
    return st.session_state.get(role)


def show_chip(tag, css_class, name):
    """The small card under a search box showing the chosen place."""
    if name:
        text = "{} <span class='sub'>({})</span>".format(name, locations()[name]["area"])
    else:
        text = "<span class='sub'>not chosen yet</span>"
    st.markdown("<div class='place-chip'><span class='tag {}'>{}</span>{}</div>".format(css_class, tag, text),
                unsafe_allow_html=True)


def swap_places():
    state = st.session_state
    state["start_place"], state["dest_place"] = state.get("dest_place"), state.get("start_place")
    for role in ("start_place", "dest_place"):
        state[role + "_ver"] = state.get(role + "_ver", 0) + 1   # reset both boxes
    state.pop("found", None)
    state.pop("trip", None)


def start_trip(search_id, route_index):
    st.session_state["trip"] = {"sid": search_id, "idx": route_index, "step": 0}


def next_step():
    st.session_state["trip"]["step"] += 1


def stop_trip():
    st.session_state.pop("trip", None)


# ------------------------------------------------- 3. the parts of the route page
def planner_panel():
    """Left column: choose places, Day/Night, number of options, press Find routes."""
    st.subheader("Plan your journey")
    start = place_box("start_place", "From – your location", "Search your starting point")
    show_chip("A", "start", start)
    st.button("⇅ Swap start and destination", on_click=swap_places, key="btn_swap")
    goal = place_box("dest_place", "To – destination", "Search your destination")
    show_chip("B", "dest", goal)

    is_night = datetime.now().hour >= 19 or datetime.now().hour < 6     # default mode by time of day
    mode = st.radio("Travel time", ("Day", "Night"), index=int(is_night), horizontal=True)
    how_many = st.slider("Number of route options", 2, 6, 5)

    if st.button("Find routes", key="btn_find"):
        if not start or not goal or start == goal:
            st.error("Choose two different places.")
        else:
            routes = find_routes(start, goal, mode, how_many)
            st.session_state["found"] = (routes, start, goal, mode) if routes else None
            st.session_state["sid"] = st.session_state.get("sid", 0) + 1
            st.session_state.pop("trip", None)
            if not routes:
                st.error("No route found.")

    st.caption("🟢 safe (≥{}) · 🟡 medium ({}–{}) · 🔴 unsafe (<{})".format(
        GREEN_MIN, YELLOW_MIN, GREEN_MIN, YELLOW_MIN))
    return start, goal


def trip_panel(route, goal, search_id, route_index):
    """'Start this route' button, or the step-by-step progress. Returns the current place (or None)."""
    trip = st.session_state.get("trip")
    on_this_route = bool(trip) and trip["sid"] == search_id and trip["idx"] == route_index
    if not on_this_route:
        st.button("▶ Start this route", on_click=start_trip, args=(search_id, route_index), key="btn_trip_start")
        return None

    path, step = route["path"], trip["step"]
    leg_km = [route["edges"][pair]["distance"] for pair in zip(path, path[1:])]
    if step >= len(leg_km):
        st.success("🎉 You have arrived at {}.".format(goal))
        st.button("Finish", on_click=stop_trip, key="btn_trip_finish")
        return None

    remaining = sum(leg_km[step:])
    st.progress(step / len(leg_km))
    st.markdown("📍 **Now at {}** → next **{}** ({:.1f} km, about {:.0f} min).  "
                "Remaining: **{:.1f} km, {:.0f} min**.".format(
                    path[step], path[step + 1], leg_km[step], leg_km[step] / SPEED_KMH * 60,
                    remaining, remaining / SPEED_KMH * 60))
    st.button("✓ Reached next stop", on_click=next_step, key="btn_trip_next")
    st.button("■ Stop trip", on_click=stop_trip, key="btn_trip_stop")
    st.caption("In an emergency call 112 (police) or the women helpline 1091 / 181.")
    return path[step]


def segment_table(route, mode):
    """One row per road segment of the chosen route."""
    rows = []
    for a, b in zip(route["path"], route["path"][1:]):
        road = route["edges"][(a, b)]
        score = safety_score(road, mode)
        rows.append({
            "From": a, "To": b, "km": road["distance"],
            "Women-crimes/yr (area)": round(road["crimes_per_year"]),
            "Crime risk": crime_level(road["crime"]),
            "Safety": round(score, 1), "Rating": ICONS[rating(score)],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def results_panel(found):
    """Right column after a search: route list, summary cards, trip, map, table."""
    routes, start, goal, mode = found
    search_id = st.session_state["sid"]
    shortest = min(range(len(routes)), key=lambda i: routes[i]["km"])

    def option_label(i):
        route = routes[i]
        tags = (" · safest" if i == 0 else "") + (" · shortest" if i == shortest else "")
        return "{} Route {}  |  {:.1f} km  |  {:.0f} min  |  safety {:.0f}/100{}".format(
            ICONS[rating(route["safety"])], i + 1, route["km"], route["min"], route["safety"], tags)

    st.subheader("Recommended routes  ({} mode)".format(mode))
    chosen = st.radio("All route options, safest first – pick one", range(len(routes)),
                      format_func=option_label, key="pick{}".format(search_id))
    route = routes[chosen]
    kind = "the shortest" if chosen == shortest else "the safest" if chosen == 0 else "an alternative"

    st.markdown('<div class="info-box"><strong>{}</strong></div>'.format(" → ".join(route["path"])),
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    col1.metric("Total distance", "{:.1f} km".format(route["km"]))
    col2.metric("Estimated time", "{:.0f} min".format(route["min"]))
    col3, col4 = st.columns(2)
    col3.metric("Safety score", "{:.0f} / 100".format(route["safety"]))
    col4.metric("Women-crime risk", crime_level(route["crime"]).split()[1])
    st.caption("Crime-safety score of this route: {:.0f} / 100 (higher = fewer women-related crimes)."
               .format(route["crime"]))
    st.markdown("Safety level: **{} {}**  ·  {} mode  ·  {} route".format(
        ICONS[rating(route["safety"])], rating(route["safety"]), mode, kind))
    st.caption("Time assumes {:.0f} km/h average speed – an estimate, not live traffic.".format(SPEED_KMH))

    here = trip_panel(route, goal, search_id, chosen)
    st_folium(draw_map(locations(), routes, chosen, start, goal, here),
              height=480, width=800, returned_objects=[])
    st.subheader("Route segment details")
    segment_table(route, mode)


# ------------------------------------------------------------ 4. the whole screen
st.sidebar.title("🛡️ SafeHer")
page = st.sidebar.radio("Navigation", ("Home / Route Finder", "About Project"))
st.sidebar.markdown(
    '<div class="emergency"><b>Emergency numbers (India)</b><br>Police / all emergencies: <b>112</b><br>'
    "Women helpline: <b>1091</b> or <b>181</b><br>Delhi Police: <b>100</b></div>", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>SafeHer – Women\'s Safety Route Finder</h1>'
            "<p>Smarter route recommendations for safer journeys across Delhi.</p></div>", unsafe_allow_html=True)
st.markdown('<div class="demo-banner"><b>Demo data:</b> place names and locations are real, but the road '
            "network, crime counts and safety scores are simulated. Do not use for real navigation.</div>",
            unsafe_allow_html=True)

if page == "Home / Route Finder":
    left, right = st.columns([1, 2], gap="large")
    with left:
        start, goal = planner_panel()
    with right:
        found = st.session_state.get("found")
        if found:
            results_panel(found)
        else:
            st.subheader("Map")
            st.caption("Search for a start and a destination on the left, then press Find routes.")
            st_folium(draw_map(locations(), [], 0, start, goal), height=520, width=800, returned_objects=[])
        show_how_it_works()
else:
    show_about_page(len(locations()), len(pd.read_csv("data/roads.csv")))
