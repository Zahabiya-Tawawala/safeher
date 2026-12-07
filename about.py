"""Content for the About Project page and the expandable how-it-works panel."""

import streamlit as st

from routing import GREEN_MIN, YELLOW_MIN

HOW_TEXT = """
### Safety scoring

Each simulated road segment receives a score from 0 to 100 (higher means safer).
The weights change depending on the selected travel mode:

| Factor | Day | Night |
|---|---:|---:|
| **Women-related crime in the area** | **35%** | **35%** |
| Public activity | 20% | 15% |
| Road accessibility | 15% | 10% |
| Emergency facilities nearby | 15% | 10% |
| Other past incidents | 10% | 5% |
| Street lighting | 5% | 25% |

The crime factor comes from the `women_crimes` column in `data/locations.csv`.
Counts are scaled so the place with the highest count receives 15 and the place
with the lowest count receives 100. Each road uses the average of its two endpoint
places. These counts are simulated demonstration values, not official statistics.

### Route calculation

1. The road network is represented as a weighted, undirected graph.
2. Dijkstra's edge cost is `distance × (1 + 2 × (100 − safety) / 100)`.
   Less-safe simulated segments therefore have a higher cost per kilometre.
3. Yen's k-shortest-paths algorithm uses repeated Dijkstra searches with banned
   nodes and edges to find alternative paths.
4. Near-duplicate routes sharing more than 70% of their segments with a better
   candidate are filtered out.
5. The remaining routes are sorted by distance-weighted average safety score.
   The highest-scoring route is displayed first.

### Map route display (OSRM)

The map uses the selected SafeHer path's ordered place coordinates as waypoints.
`map_view.py` sends these waypoints to the public OSRM routing service and requests
full GeoJSON route geometry. The returned coordinates are converted to the
latitude/longitude order expected by Folium and drawn as a road-following line.

This is a **map-display improvement only**. Route selection, safety scores,
simulated road distances, ranking, and estimated time still come from the local
SafeHer graph and CSV data. OSRM geometry does not recalculate or verify those
values. An internet connection is required for OSRM. If the service is unavailable
or cannot route the waypoints, the map shows a dashed straight-line preview and
a warning rather than presenting it as a road-following route.

### Route categories

- 🟢 Safe: score ≥ {GREEN_MIN}
- 🟡 Medium: score ≥ {YELLOW_MIN} and below {GREEN_MIN}
- 🔴 Unsafe: score below {YELLOW_MIN}

### Python and libraries used

`heapq` (priority queue) · dictionaries (adjacency list, distances, predecessors,
road attributes) · `set` (visited and banned nodes/edges, route overlap) · lists
and tuples · `zip` and slicing · `sorted`, `min`, `max`, and `lambda` ·
`lru_cache` (OSRM geometry cache) · `requests` (OSRM API request) ·
Pandas (`read_csv`, `to_dict`, `DataFrame`) · `difflib` and `re` (place search) ·
`datetime` (suggested Day/Night default) · Streamlit (session state, cache,
columns, radio, slider, buttons, progress, expander) · Folium and
`streamlit-folium` (interactive map).
""".format(GREEN_MIN=GREEN_MIN, YELLOW_MIN=YELLOW_MIN)


def show_how_it_works():
    """Show the route-scoring and map-display explanation in a collapsed panel."""
    with st.expander("How routes are scored, calculated, and displayed on the map"):
        st.markdown(HOW_TEXT)


def show_about_page(n_places, n_segments):
    """Render the About Project page."""
    st.subheader("About SafeHer")
    st.write(
        "SafeHer is a prototype women's safety route recommendation system for Delhi. "
        "A user selects a starting point and destination, chooses Day or Night mode, "
        "and receives multiple route options ranked by their calculated safety scores. "
        "Each option includes distance, estimated travel time, a safety score, a "
        "crime-risk indicator, and a colour category. The project demonstrates how "
        "graph algorithms and illustrative safety factors can be combined to compare routes."
    )

    st.subheader("Project objectives")
    st.markdown(
        "- Let users search for Delhi places by name, alias, area, or approximate spelling.\n"
        "- Generate and compare multiple route alternatives.\n"
        "- Demonstrate how Day and Night safety-factor weights affect route costs.\n"
        "- Display route summaries, segment-level details, and an interactive map.\n"
        "- Demonstrate a stop-by-stop trip progression interface."
    )

    st.subheader("Main features")
    st.markdown(
        "- **Place search:** type-ahead matching with aliases and typo tolerance.\n"
        "- **Journey planning:** choose start and destination, swap them, select Day/Night, "
        "and request 2–6 route options.\n"
        "- **Route comparison:** see distance, estimated time, safety score, crime-risk "
        "indicator, and green/yellow/red category.\n"
        "- **Route details:** inspect the safety values of each segment.\n"
        "- **Trip demonstration:** start a route, advance stop by stop, and view remaining "
        "distance and estimated time.\n"
        "- **Emergency information:** display India emergency and women helpline numbers.\n"
        "- **Interactive map:** view the selected and alternative routes with markers."
    )

    st.subheader("How the system works")
    st.write(
        "The local road dataset is converted into a weighted, undirected graph: places "
        "are vertices and road connections are edges. Each edge receives a Day or Night "
        "safety score using six illustrative factors. The score is converted into an "
        "edge cost, which Dijkstra's algorithm minimizes. Yen's k-shortest-paths algorithm "
        "generates alternatives, and a route-overlap filter removes near-duplicates. "
        "The remaining routes are sorted by their distance-weighted average safety score."
    )
    st.markdown(HOW_TEXT)

    st.subheader("Road-following map update")
    st.write(
        "The map previously joined the selected place coordinates with straight lines. "
        "The updated map requests detailed road geometry from OSRM using the ordered "
        "waypoints in each SafeHer route. Folium then draws the returned geometry, which "
        "allows the displayed line to follow roads and bends in OpenStreetMap."
    )
    st.info(
        "OSRM changes the map drawing, not the route-analysis dataset. SafeHer's route "
        "selection, safety scores, route ranking, simulated road distances, and time "
        "estimates still come from the project's local CSV graph. An internet connection "
        "is required for OSRM. If road geometry cannot be fetched, the map uses a dashed "
        "straight-line preview and displays a warning."
    )

    st.subheader("Technology used")
    st.markdown(
        "- **Python 3** – application logic and route algorithms\n"
        "- **Streamlit** – web interface, navigation, session state, and trip progress\n"
        "- **streamlit-searchbox** – type-ahead place search\n"
        "- **Pandas** – reading CSV datasets and preparing route-segment tables\n"
        "- **Folium + streamlit-folium** – interactive map and route rendering\n"
        "- **OSRM / OpenStreetMap** – external road geometry for map display\n"
        "- **Requests** – sends routing requests to OSRM\n"
        "- **CSV files** – local demonstration locations and road attributes"
    )

    st.subheader("Data structures and algorithms")
    st.markdown(
        "- **Weighted graph (adjacency list):** stores places and neighbouring road nodes.\n"
        "- **Priority queue (`heapq`):** selects the next lowest-cost node in Dijkstra.\n"
        "- **Dijkstra's algorithm:** finds a minimum-cost path in the weighted graph.\n"
        "- **Yen's k-shortest-paths:** generates alternative paths using repeated Dijkstra searches.\n"
        "- **Sets:** track visited nodes, banned nodes/edges, and route overlap.\n"
        "- **Dictionaries / hash maps:** store distances, predecessors, graph connections, and edge data.\n"
        "- **Lists and tuples:** store paths and ordered waypoints.\n"
        "- **Sorting:** ranks the final route options by safety score.\n"
        "- **Caching:** `lru_cache` stores previously retrieved OSRM route geometry during the process."
    )

    st.markdown(
        "**Dataset:** {} Delhi places and {} road segments.".format(n_places, n_segments)
    )

    st.subheader("Dataset and safety disclaimer")
    st.warning(
        "Place names and coordinates represent Delhi locations, but the road connections "
        "used for SafeHer's calculations, women-related crime counts, and safety-factor "
        "values are simulated for this prototype. OSRM supplies map geometry only; it "
        "does not validate the simulated safety data. Safety scores are not verified "
        "real-world conditions, and this application must not be relied on for actual "
        "personal-safety decisions or turn-by-turn navigation."
    )

    st.subheader("Limitations")
    st.markdown(
        "- No live traffic or real-time road closure information.\n"
        "- No integration with official live police incident records or emergency-service availability.\n"
        "- Crime information is represented at area/place level, not street level.\n"
        "- Route calculations and safety values depend on simulated CSV data.\n"
        "- Estimated travel time uses a fixed average speed, not live traffic.\n"
        "- OSRM is an external public service; it requires internet access and may be unavailable or rate-limited.\n"
        "- A road-following map line is not a guarantee that a route is safe or suitable."
    )

    st.subheader("UN Sustainable Development Goals")
    st.markdown(
        "**SDG 5 – Gender Equality:** highlights women's mobility and safety concerns.\n\n"
        "**SDG 11 – Sustainable Cities and Communities:** relates to inclusive and safer public spaces.\n\n"
        "**SDG 16 – Peace, Justice and Strong Institutions:** encourages transparent discussion of safety-related information."
    )
    st.markdown(
        "[UN SDG 5](https://sdgs.un.org/goals/goal5)  \n"
        "[UN SDG 11](https://sdgs.un.org/goals/goal11)  \n"
        "[UN SDG 16](https://sdgs.un.org/goals/goal16)"
    )
