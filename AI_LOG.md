# AI Use Log

I used an LLM as a coach, reviewer, and implementation assistant. I reviewed the suggestions, ran the tests, and made the final decisions about what to keep and change.

## 2026-12-07 — Real-world question to system scope

**What I asked the model to do:** Help me decompose the idea of spontaneous
Chicago exploration into a user, inputs, outputs, data records, relationships,
and processing steps.

**What I kept:** The user provides a starting CTA station and a maximum number
of stops. The system returns reachable stations and nearby attractions.

**What I changed and why:** I changed the first single-line idea into a
multi-line CTA graph because the combined CTA network better represents the
real question and allows shared stations to support transfers.

## 2026-12-07 — Data contract and repository structure

**What I asked the model to do:** Review the proposed station, connection, and
attraction records and help identify the fields needed for coordinates,
station lines, connections, and source identifiers.

**What I kept:** Station latitude and longitude, connection endpoints and line,
attraction coordinates, category, name, and source ID.

**What I changed and why:** I kept unnamed attraction records instead of
discarding them because a valid place can still be useful even when OSM does
not provide a public name. I also preserved raw names where cleaning was
needed so the transformation remained traceable.

## 2026-12-09 — CTA data normalization

**What I asked the model to do:** Help inspect the raw CTA GTFS files and
transform them into normalized station and connection records.

**What I kept:** Parent stations represent physical stations, and stations
served by multiple CTA lines share one graph node.

**What I changed and why:** I generalized the loaders from a Red Line-only
prototype to all CTA rail lines. I also converted internal route codes into
readable line names because the application should not expose raw GTFS
abbreviations to users.

## 2026-12-09 — Graph representation and BFS

**What I asked the model to do:** Help reason through adjacency lists,
duplicate connections, transfer stations, path reconstruction, and the
maximum-stop rule.

**What I kept:** Stations are vertices, consecutive station movements are
edges, and both travel directions are represented. BFS returns reachable
stations, stop counts, and one valid path for each station.

**What I changed and why:** I used sets when building adjacency lists to avoid
duplicate neighbors. I modeled shared physical stations as transfer points
without adding a transfer penalty because that matches the MVP scope.

## 2026-12-09 — Attraction matching

**What I asked the model to do:** Help process the OpenStreetMap attraction
snapshot and connect attractions to reachable stations.

**What I kept:** The Haversine formula and the 1,000-meter straight-line rule.
Attractions are grouped by reachable station, with named places prioritized in
the display.

**What I changed and why:** I clarified that this is not walking-distance or
itinerary optimization. The system recommends station-centered possibilities
rather than claiming an exact walking route.

## 2026-12-11 — Streamlit interface architecture

**What I asked the model to do:** Help translate the product idea into an
interface with a map, Explore controls, station results, attraction markers,
and route feedback.

**What I kept:** The interface separates Explore inputs, the Python planning
pipeline, map layers, and result cards. The user chooses a station and stop
limit instead of selecting a CTA line.

**What I changed and why:** I replaced an unsuccessful Folium embedding path
with native PyDeck layers in Streamlit so the real CTA data could render as
colored lines, station points, and attraction markers.

## 2026-12-11 — UI refinement and interaction review

**What I asked the model to do:** Help debug and refine the visual interaction
after I tested the running interface.

**What I kept:** Separate visual encodings for the starting station,
reachable stations, attractions, and selected routes, plus a legend.

**What I changed and why:** I reduced marker sizes, fixed the SVG icon loading
error, changed result cards so one click highlights the corresponding BFS
route, and added a persistent exploration animation. These changes were made
because the first versions were visually ambiguous or required unnecessary
extra clicks.

## 2026-12-11 — Documentation and final review

**What I asked the model to do:** Compare the repository against the final
project requirements and identify missing documentation or reproducibility
steps.

**What I kept:** The final repository structure, test suite, specification,
README, and product interface.

**What I changed and why:** I updated the README, SPEC, and this log to match
the implemented interface and documented the data setup, UI decomposition,
route selection, and animation limitations.
