# Geneva 3D — a museum rebuilt from its architectural plans

![The ground-floor hall](images/hero_hall.jpg)

A 3D digital twin of a contemporary art museum building in Geneva (Switzerland) and the city block around it,
built in **Blender** from the architect's **DXF plans**, with an **EnergyPlus** thermal model of the same building.

The rule of the project: **nothing is invented.** Every wall, slab, window, stair and level comes from a
line, a hatch or a dimension on the plans. When the plans don't settle something, the model is left unchanged
and the question goes on a list for the architect. Only the look (materials, grass, lighting) is a free artistic choice.

> The plans, the model files and the build scripts stay private. This repository is a showcase: renders,
> the method and two small generic tools.

---

## In numbers

| | |
|---|---|
| Python scripts written for the pipeline | **219** (≈ 33 000 lines) |
| Control renders made to check the model against plans and photos | **≈ 590** |
| Site photos taken around the building, used to check the model | **1 013** |
| Neighbouring buildings modelled, facade by facade | **14** |
| Time from the first volume to the detailed hall and street | **one week** (27.11 → 03.12.2026) |

---

## Evolution

### The building: from a box to the real facades

![Building evolution](images/evo_building.jpg)

- **27.11** — floor outlines read from the DXF plans, extruded into a first volume.
- **28.11** — real window frames, slab levels, stairs and doors, all read from the plan layers; green roof.
- **01.12** — facade bands, pillars and plaster, checked against elevations and site photos.

### The ground-floor hall: matching the architect's own perspective

![Hall: first render and tuned render](images/evo_hall.jpg)

On 01.12 the camera was set to the architect's published viewpoint. The geometry stayed exactly as on the plans:
only lighting, exposure, the terrazzo floor and the furniture materials were tuned, one step at a time.

![Terrazzo detail](images/detail_terrazzo.jpg)

### The street: every neighbour, one facade at a time

The windows of the hall look onto the street, so the facades seen from inside had to be right too.
Each one was rebuilt from site photos and official city data, then corrected version after version.

![One neighbouring facade, versions 3, 24 and 32](images/evo_neighbour_A.jpg)

![Neighbouring buildings](images/neighbours_1.jpg)
![Neighbouring buildings](images/neighbours_2.jpg)

The payoff, seen from inside the museum:

![The street seen from the hall](images/view_from_hall.jpg)

### The roofs (03.12)

![Roofs of the block](images/roofs.jpg)

---

## Gallery

| | |
|---|---|
| ![](images/ext_street_corner_SW.jpg) | ![](images/ext_courtyard_east.jpg) |
| Street corner, south-west | Courtyard facade, east |
| ![](images/ext_glass_roof_east.jpg) | ![](images/courtyard_gate.jpg) |
| Courtyard glass roof | Courtyard gate and passage |
| ![](images/int_double_height_hall.jpg) | ![](images/int_floor_R2.jpg) |
| Double-height hall | Exhibition floor, level 2 |
| ![](images/int_hall_to_entrance.jpg) | ![](images/int_hall_mine.jpg) |
| Hall, looking to the entrance | Hall, my own camera |
| ![](images/int_cutaway_R2.jpg) | ![](images/check_roofs.jpg) |
| Cutaway at level 2 | Roofs and solar panels |

---

## How it works

```mermaid
flowchart LR
    A[DWG plans<br/>floor plans, sections,<br/>elevations] --> B[DXF conversion]
    B --> C[Python extraction<br/>walls, slabs, windows,<br/>doors, stairs, levels]
    C --> D[geometry.json<br/>single source of truth]
    D --> E[Blender scripts<br/>one script per element]
    D --> F[OpenStudio / EnergyPlus<br/>thermal model]
    P[1 013 site photos<br/>+ city open data] --> E
    E --> G[Control renders]
    G -->|mismatch?<br/>back to the plans| C
```

1. **Read the plans.** A small dependency-free DXF reader ([`tools/dxf_reader.py`](tools/dxf_reader.py)) pulls lines,
   polylines, arcs, texts, blocks and hatches out of each plan, by layer.
2. **Extract.** One script per family of elements (walls, windows, doors, stairs, beams, slabs, roof...) writes clean
   geometry with the plan coordinates and the levels read from the sections.
3. **Build.** Blender scripts rebuild each element from that geometry. Every script can be replayed from zero, in order.
4. **Check.** Every change ends with control renders compared with the plans, the sections and the site photos. When
   something looks wrong, the fix has to come from the plans too, never from "what looks right".
5. **Simulate.** The same geometry feeds a 12-zone hourly EnergyPlus model (via OpenStudio / Honeybee) with Geneva
   weather data, set up against the building's official energy calculation.

### Working with an AI coding partner

The whole pipeline was built with **Claude Code**, with Blender driven live through MCP. The project
rules live in a `CLAUDE.md` file that the agent reads at every session. Rule n°1: *read the plans before any
action, quote the document and the values used, and never invent a dimension.* There is also a small tool
([`tools/blender_where_am_i_looking.py`](tools/blender_where_am_i_looking.py)) that turns "look at this
screenshot" into exact plan coordinates, so the agent always checks the right place on the plans.

---

## In this repository

| Path | What it is |
|---|---|
| `images/` | Renders and evolution strips |
| [`tools/dxf_reader.py`](tools/dxf_reader.py) | Dependency-free DXF reader: entities by layer, hatches, areas |
| [`tools/blender_where_am_i_looking.py`](tools/blender_where_am_i_looking.py) | Prints where each Blender 3D view is looking, in plan coordinates |

Not included, on purpose: the architectural plans, the Blender files, the build and extraction scripts,
the energy model and its results.

---

## En français

Copie 3D d'un musée d'art contemporain de Genève et de son quartier, construite dans Blender uniquement
à partir des plans DXF de l'architecte, avec un modèle thermique EnergyPlus du même bâtiment. La règle :
rien d'inventé. Chaque cote vient des plans, et seule l'apparence (matériaux, végétation, lumière) est un choix libre.
Les plans et les fichiers de travail restent privés. Ce dépôt est une vitrine.

---

© 2026 sokiGit10. All rights reserved. The images and code in this repository may not be reused,
copied or redistributed without permission. The building and its plans are the work of their architects;
no plan is published here.
