"""Where is the user looking in Blender? (29.11.2026)

Run inside Blender (via MCP): prints, in PLAN coordinates (x, y of the DXF plans, z = level in m), the eye position of
every 3D view, its direction and the first object hit in the middle of the view. Lets Claude know exactly which place a
screenshot shows. Nothing is modified.
"""
import json
import math

import bpy
from mathutils import Matrix, Vector

import os
ROOT = os.environ.get("PROJECT_ROOT", "./")  # folder containing 02_modele/geometrie.json
geo = json.load(open(ROOT + "02_modele/geometrie.json", encoding="utf-8"))
north = geo["repere"]["nord_angle_plan_deg"]
allp = [p for l in geo["niveaux"] if l["nom"] != "R-1" for p in l["polygone"]]
cx = (min(p[0] for p in allp) + max(p[0] for p in allp)) / 2
cy = (min(p[1] for p in allp) + max(p[1] for p in allp)) / 2
M = Matrix.Rotation(math.radians(90.0 - north), 4, "Z") @ Matrix.Translation((-cx, -cy, 0))
Mi = M.inverted()
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
for win in bpy.context.window_manager.windows:
    for area in win.screen.areas:
        if area.type != "VIEW_3D":
            continue
        r3 = area.spaces.active.region_3d
        vi = r3.view_matrix.inverted()
        eye, fwd = vi.translation, -(vi.to_3x3() @ Vector((0, 0, 1)))
        if r3.view_perspective == "CAMERA" and sc.camera:
            eye = sc.camera.matrix_world.translation
            fwd = -(sc.camera.matrix_world.to_3x3() @ Vector((0, 0, 1)))
        q, d = Mi @ eye, (Mi.to_3x3() @ fwd).normalized()
        print(f"vue {r3.view_perspective}: oeil x {q.x:.2f}  y {q.y:.2f}  z {q.z:.2f} ; direction "
              f"({d.x:.2f}, {d.y:.2f}, {d.z:.2f})")
        hit = sc.ray_cast(dg, eye, fwd, distance=500)
        if hit[0]:
            p = Mi @ hit[1]
            print(f"   au centre de la vue : {hit[4].name} en x {p.x:.2f}  y {p.y:.2f}  z {p.z:.2f}")
