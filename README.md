# SafeHer – Women's Safety Route Finder (Delhi)

SafeHer is a prototype route-recommendation web app designed to help users compare route options between places in Delhi using illustrative safety scores. It combines graph-based route algorithms with an interactive map that displays road-following route geometry.

> **Important demo-data disclaimer:** Delhi place names and coordinates are used, but the road network used for SafeHer's route calculations, women-related crime counts, and safety-factor values are simulated. OSRM/OpenStreetMap is used to draw a road-following map line through the selected SafeHer waypoints; it does not turn the simulated safety dataset into verified road or safety information. Do not use this prototype as a real-world safety assessment or navigation service.

The project supports discussion of **UN SDG 5 (Gender Equality), SDG 11 (Sustainable Cities and Communities), and SDG 16 (Peace, Justice and Strong Institutions).**

## Main features

- Search for a starting point and destination using place names, aliases, area names, and typo-tolerant matching.
- Swap the selected start and destination.
- Choose **Day** or **Night** travel mode. The initial selection is suggested from the computer's current local time (Night from 7 PM to before 6 AM).
- Request between **2 and 6** route options.
- Compare routes by distance, estimated travel time, overall safety score, and women-related crime-risk indicator.
- View routes in safest-first order, with green, yellow, and red safety categories.
- View the selected route's road segments and their individual safety details.
- Start a route and move through it stop by stop, with remaining distance and estimated time.
- View emergency contact numbers for India: 112, 1091, and 181.
- View route lines on an interactive Folium map.

## Road-following map display

Earlier, the map connected only the selected place coordinates with straight line segments. The updated `map_view.py` requests detailed route geometry from the public **OSRM routing service**, using the ordered waypoints from the selected SafeHer path. The returned GeoJSON coordinates are converted from `[longitude, latitude]` to `[latitude, longitude]` and drawn with Folium, so the line can follow the mapped road network rather than jumping directly between place markers.

The update affects **map display only**:
- Dijkstra, Yen's algorithm, route ranking, safety scores, and the simulated road-distance calculations remain based on the SafeHer CSV graph.
- OSRM's geometry is a visual road-following line through the selected waypoints. It does not recalculate SafeHer's safety scores, route ranking, distance, or estimated time.
- The public OSRM demo service requires an internet connection and may be unavailable or rate-limited.
- Successful road geometry is cached in memory (`lru_cache`) to avoid repeating the same request during the running process.
- If OSRM cannot return a route, the map displays a **dashed straight-line fallback** and a warning. That fallback is only an approximate visual preview, not turn-by-turn directions.

## Installation and run

Use Python 3.9 or later (a recent Python 3 version is recommended).

```bash
# 1. Open the project folder in the terminal
pip install -r requirements.txt

# 2. Start the Streamlit app
streamlit run app.py
```
if this statement doent work try this
py -3 -m streamlit run app.py
```
Keep an internet connection available for OSRM road geometry. The rest of the prototype's route calculations use the local CSV data.

## How route recommendations are calculated

### 1. Safety score

Each road segment receives an illustrative score from 0 to 100 (higher means safer). Women-related crime in the surrounding area has the highest weight in both modes.

| Safety factor | Day | Night |
|---|---:|---:|
| Women-related crime in the area | 35% | 35% |
| Public activity | 20% | 15% |
| Road accessibility | 15% | 10% |
| Emergency facilities nearby | 15% | 10% |
| Other past incidents | 10% | 5% |
| Street lighting | 5% | 25% |

The crime factor is derived from the `women_crimes` values in `data/locations.csv`. The values are scaled so the place with the highest count receives 15 and the place with the lowest count receives 100. A road uses the average crime score of its two endpoint places. **The current counts are simulated, not official crime statistics.**

### 2. Route cost and algorithms

The graph is weighted and undirected:
- Places are vertices.
- Road connections are edges.
- Each edge stores its distance and safety-related attributes.
- The graph is represented as an adjacency list (a dictionary of dictionaries).

Dijkstra's algorithm finds a low-cost path using a binary-heap priority queue. The edge cost is:

```text
distance × (1 + 2 × (100 − safety score) / 100)
```

This increases the cost of less-safe simulated road segments. Yen's k-shortest-paths algorithm repeatedly uses Dijkstra with banned nodes and edges to generate alternative paths. A route-overlap filter removes alternatives that share more than 70% of their road segments with a better candidate.

The remaining routes are then sorted by their distance-weighted average safety score, with the highest-scoring route shown first. Route colours use the thresholds configured in `routing.py`:
- 🟢 Safe: score ≥ `GREEN_MIN` (currently 78)
- 🟡 Medium: score ≥ `YELLOW_MIN` and below `GREEN_MIN` (currently 71–77)
- 🔴 Unsafe: score below `YELLOW_MIN` (currently below 71)

### 3. Distance and time

Route distance is calculated from the simulated road segments in `data/roads.csv`. Estimated time uses the fixed average speed configured as `SPEED_KMH` in `safety_score.py` (currently 25 km/h). It is not live traffic information.

## Using the app

1. Open **Home / Route Finder** from the sidebar.
2. Search for a starting place and a destination.
3. Optionally swap the places.
4. Select Day or Night and the number of route options.
5. Select **Find routes**.
6. Compare the options and choose a route. Route 1 is the highest safety-score option, not necessarily the shortest.
7. Review the map, route summary, and segment details.
8. Select **Start this route** to step through the stops. Use **Reached next stop** to advance, or **Stop trip** to end the demonstration.

The map's road-following line is provided by OSRM when available. It is separate from the simulated route graph used to score and rank the routes.

## Data structures, algorithms, and Python features

| Concept | Where used | Purpose |
|---|---|---|
| Weighted undirected graph / adjacency list | `graph.py` | Represents places and road connections |
| Binary heap / priority queue (`heapq`) | `dijkstra.py` | Selects the lowest-cost next node |
| Dijkstra's algorithm | `dijkstra.py` | Finds a minimum-cost path |
| Yen's k-shortest-paths algorithm | `dijkstra.py` | Generates alternative paths |
| Sets | `dijkstra.py` | Tracks visited nodes, banned nodes/edges, and route overlap |
| Dictionaries / hash maps | `graph.py`, `dijkstra.py`, `routing.py` | Stores graph, distances, predecessors, and road attributes |
| Lists, tuples, `zip`, slicing | Across the project | Stores paths and iterates over consecutive stops |
| Sorting and `lambda` functions | `search.py`, `routing.py` | Ranks search matches and route options |
| `lru_cache` | `map_view.py` | Caches successful OSRM geometry lookups |
| `requests` | `map_view.py` | Calls the OSRM routing API |
| Pandas | `graph.py`, `app.py` | Reads CSV files and builds segment tables |
| Streamlit | `app.py`, `about.py`, `styles.py` | Builds the interface, navigation, session state, and progress |
| Folium / streamlit-folium | `map_view.py`, `app.py` | Renders the interactive map and route lines |

## Project file guide

| File / folder | Responsibility |
|---|---|
| `app.py` | Main Streamlit interface, place selection, Day/Night mode, route results, trip progression, and navigation |
| `search.py` | Name, alias, area, and typo-tolerant place search |
| `graph.py` | Loads location and road CSV data and builds the weighted graph |
| `safety_score.py` | Day/Night safety weights, edge cost, route safety, and average-speed estimate |
| `dijkstra.py` | Dijkstra, Yen's k-shortest paths, and near-duplicate route filtering |
| `routing.py` | Generates route candidates, calculates summary metrics, ranks routes, and assigns safety categories |
| `map_view.py` | Builds the Folium map, requests OSRM road geometry, caches it, and handles fallback display |
| `about.py` | About Project page and expandable explanation of the scoring and algorithms |
| `styles.py` | Streamlit page styling |
| `requirements.txt` | Python package dependencies, including `requests` for OSRM calls |
| `data/locations.csv` | Place names, areas, aliases, coordinates, and simulated women-related crime counts |
| `data/roads.csv` | Simulated road connections, distances, and safety-factor values |

## Data format

To replace the demonstration data later, preserve the expected CSV column names.

`data/locations.csv`:

```text
location_name,area,aliases,latitude,longitude,women_crimes
```

`data/roads.csv`:

```text
source,destination,distance,lighting,activity,accessibility,emergency,incident
```

Safety-factor columns use values from 0 to 100. Use reliable, appropriately normalized, and documented sources before replacing simulated values with real data.

## Limitations and responsible use

- The road graph, road distances used for scoring, crime counts, and safety attributes are demonstration data.
- The OSRM map geometry is a visual road-following representation through the selected graph waypoints; it does not validate the simulated graph or provide a verified safest real-world route.
- No live traffic, verified street-level incident feed, or live emergency-service availability is integrated.
- Crime information is represented at place/area level rather than individual street level.
- Estimated travel time uses a fixed average speed.
- Safety is contextual. A single score cannot guarantee that a route is safe.
- The public OSRM demo endpoint is an external service and may have availability or usage limits.

## UN Sustainable Development Goals

- **SDG 5 – Gender Equality:** focuses attention on women's mobility and safety.
- **SDG 11 – Sustainable Cities and Communities:** relates to safer and more inclusive public spaces.
- **SDG 16 – Peace, Justice and Strong Institutions:** encourages transparent discussion of safety-related information.

References: [SDG 5](https://sdgs.un.org/goals/goal5) · [SDG 11](https://sdgs.un.org/goals/goal11) · [SDG 16](https://sdgs.un.org/goals/goal16)
