# Geneva 3D

![The ground-floor hall](images/hero_hall.jpg)

I'm rebuilding a contemporary art museum in Geneva in 3D, along with the block around it. Everything is done
in Blender, straight from the architect's DXF plans, and the same geometry feeds an EnergyPlus thermal model
of the building.

The one rule I stick to: nothing gets invented. Every wall, slab, window, stair and floor level comes from a
line, a hatch or a dimension on the plans. If the plans don't say, I leave the model alone and write the
question down for the architect. The only things I allow myself to choose freely are the looks (materials,
grass, lighting).

The plans, the .blend files and the build scripts stay private. This repo is just a window into the project:
renders, how I work, and two small tools.

## Some numbers

| | |
|---|---|
| Python scripts in the pipeline | 219 (about 33,000 lines) |
| Control renders to check the model against plans and photos | about 590 |
| Photos I took around the building | 1,013 |
| Neighbouring buildings modelled, facade by facade | 14 |

## How it evolved

### The building

![Building evolution](images/evo_building.jpg)

First I read the floor outlines from the DXF plans and extruded a first volume.

Then came the real window frames, slab levels, stairs and doors, all taken from the plan layers, plus the green roof.

After that: facade bands, pillars and plaster, checked against the elevations and my site photos.

### The ground-floor hall

![Hall: first render and tuned render](images/evo_hall.jpg)

I put the camera where the architect's own perspective was taken from and tried to get the same
feeling. The geometry didn't move at all. I only worked on the light, the exposure, the floor and the
furniture materials, one step at a time. I first tried a terrazzo floor, then went back to the plan: the room
stamp says "chape nouvelle, chauffante" (new heated screed), so it's now a waxed cement screed.

### The street

The hall has big windows onto the street, so what you see through them had to be right as well. I rebuilt
each neighbouring facade from my photos and the city's open data, and kept correcting it until it matched.
This one took 32 versions:

![One neighbouring facade, versions 3, 24 and 32](images/evo_neighbour_A.jpg)

#### Photo vs 3D

Here's how close it gets. On the left, a photo I took in the street. On the right, the 3D model rendered from
the same spot, with the camera matched to the photo.

![Photo vs 3D, building C](images/compare_5509.jpg)
![Photo vs 3D, building G](images/compare_5759.jpg)
![Photo vs 3D, building n. 41](images/compare_5635.jpg)
![Photo vs 3D, building n. 43](images/compare_5637.jpg)

<details>
<summary>Six more</summary>

![Photo vs 3D, building A](images/compare_5626.jpg)
![Photo vs 3D, the old gym hall](images/compare_5600.jpg)
![Photo vs 3D, building H](images/compare_5601.jpg)
![Photo vs 3D, building n. 39](images/compare_5632.jpg)
![Photo vs 3D, the Café des Bains](images/compare_5506.jpg)
![Photo vs 3D, the corner building](images/compare_5487.jpg)

</details>

A few more of the neighbours, from other angles:

![Neighbouring buildings](images/neighbours_1.jpg)
![Neighbouring buildings](images/neighbours_2.jpg)

And here is why it was worth it, the street seen from inside the museum:

![The street seen from the hall](images/view_from_hall.jpg)

### The roofs

You can't photograph roofs from the street, so I used two other sources: the canton's 4 cm per pixel aerial
photos (2024), and its 2025 laser survey of every surface (one height every 20 cm). The official 3D buildings only
have flat roof planes. I subtract those planes from the laser heights, and everything that sticks out shows up
in colour: chimneys, dormers, glass roofs, little rooftop rooms. Each blob gets measured (footprint, height above
the roof) and rebuilt as real geometry. The map then tells me what it's made of (zinc, glass, tiles) and its exact
shape.

![Roof method: aerial map, laser survey, what sticks out](images/roof_method.jpg)

The first roof I did this way was the row of buildings around the Café des Bains, and it set the standard for
all the others:

![Roof of row B: before, first pass, now](images/roof_evolution.jpg)

![Roof of row B today](images/roof_row_B.jpg)

A few details from the other roofs of the block:

![Roofs of the block](images/roofs.jpg)

## What's next

This is still going. The ground floor and the street are well advanced, the next big step is the upper
floors: the ribbed ceilings, the beams that widen towards the columns and the end-grain wood block floors,
all from the plans and sections, like the rest. On the energy side, the thermal model still has to be
compared with the building's real HVAC data before its results mean anything.

## Gallery

| | |
|---|---|
| ![](images/ext_aerial.jpg) | ![](images/ext_museum_street.jpg) |
| The museum from above: green roof and solar panels | The museum from the street |
| ![](images/ext_courtyard.jpg) | ![](images/courtyard_gate.jpg) |
| The courtyard and its glass roof | Courtyard gate and passage |
| ![](images/int_hall_to_entrance.jpg) | ![](images/int_hall_mine.jpg) |
| Hall, looking to the entrance | Hall, my own camera |
| ![](images/int_upper_floor.jpg) | |
| An exhibition floor (next on the list) | |

The light in the renders is my choice: for each view I move the sun so the facade is lit and its relief shows.

## How it works

```mermaid
flowchart LR
    A[DWG plans<br/>floor plans, sections,<br/>elevations] --> B[DXF conversion]
    B --> C[Python extraction<br/>walls, slabs, windows,<br/>doors, stairs, levels]
    C --> D[geometry.json<br/>single source of truth]
    D --> E[Blender scripts<br/>one script per element]
    D --> F[OpenStudio / EnergyPlus<br/>thermal model]
    P[1,013 site photos<br/>+ city open data] --> E
    E --> G[Control renders]
    G -->|mismatch?<br/>back to the plans| C
```

First I read the plans. I wrote a small DXF reader with no dependencies ([`tools/dxf_reader.py`](tools/dxf_reader.py))
that pulls lines, polylines, arcs, texts, blocks and hatches out of each plan, layer by layer.

Then each family of elements (walls, windows, doors, stairs, beams, slabs, roof...) has its own extraction script,
which keeps the plan coordinates and the levels read from the sections. Blender scripts rebuild everything from
that, and the whole thing can be replayed from zero.

After every change I make control renders and compare them with the plans, the sections and my photos. When
something looks off, the fix has to come from the plans too, not from what "looks right".

The same geometry goes into a 12-zone hourly EnergyPlus model (through OpenStudio and Honeybee) with Geneva
weather data, set up against the building's official energy calculation.

### Working with Claude Code

I built the pipeline with Claude Code, driving Blender live through MCP. The project rules live in a `CLAUDE.md`
that the agent reads every session, and the first one is: read the plans before doing anything, quote the
document and the values you used, never invent a dimension.

When I send a screenshot and say "look here", [`tools/blender_where_am_i_looking.py`](tools/blender_where_am_i_looking.py)
gives the exact plan coordinates of what I'm looking at, so the right part of the plans gets checked.

## What's in this repo

| Path | What it is |
|---|---|
| `images/` | Renders and evolution strips |
| [`tools/dxf_reader.py`](tools/dxf_reader.py) | DXF reader with no dependencies: entities by layer, hatches, areas |
| [`tools/blender_where_am_i_looking.py`](tools/blender_where_am_i_looking.py) | Prints where each Blender 3D view is looking, in plan coordinates |

Left out on purpose: the plans, the Blender files, the build and extraction scripts, the energy model and its results.

## En français

Je reconstruis en 3D un musée d'art contemporain de Genève et son quartier, dans Blender, uniquement à partir
des plans DXF de l'architecte, avec un modèle thermique EnergyPlus du même bâtiment. Ma règle : rien d'inventé.
Chaque cote vient des plans ; seule l'apparence (matériaux, végétation, lumière) est un choix libre.
Les plans et les fichiers de travail restent privés, ce dépôt est une vitrine.

---

Data used for the roofs and the city around the museum: orthophotos 2024, LiDAR 2025 and 3D buildings from the
SITG (Système d'information du territoire à Genève), open data, © SITG.

© 2026 sokiGit10. All rights reserved. Please don't reuse, copy or redistribute the images or the code without
asking me first. The building and its plans are the work of their architects, and none of the plans are published here.
