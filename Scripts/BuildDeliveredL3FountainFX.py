"""Build the delivered L3 fountain's visual meshes in place or in a review folder."""
import json
import math
import shutil
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.project_dir()).resolve()
PACK = ROOT / "SourceArt/L3/DeliveredPack20261106"
DESTINATION = "/Game/Art/L3/DeliveredPack20261106/FX"
PREVIEW = "/Game/Art/L3/DeliveredPack20261106/FXReview"
MAP = "/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze"
COMPONENTS = ("Jets", "UpperFall", "LowerFall", "Splash")


def unit(vector):
    return vector / max(.000001, math.sqrt(vector.x ** 2 + vector.y ** 2 + vector.z ** 2))


def write_tubes(path, streams, sides, steps):
    vertices, uvs, faces = [], [], []
    for center, thickness in streams:
        first = len(vertices)
        stride = sides + 1
        for row in range(steps + 1):
            t = row / steps
            p = u.Vector(*center(t))
            tangent = u.Vector(*center(min(1, t + .001))) - u.Vector(*center(max(0, t - .001)))
            normal = unit(u.MathLibrary.cross_vector_vector(tangent, u.Vector(0, 1, 0)))
            binormal = unit(u.MathLibrary.cross_vector_vector(tangent, normal))
            for column in range(stride):
                angle = math.tau * column / sides
                radius = thickness(t)
                vertex = p + normal * (math.cos(angle) * radius) + binormal * (math.sin(angle) * radius)
                vertices.append((vertex.x, -vertex.y, vertex.z))
                uvs.append((column / sides, 1 - t))
        for row in range(steps):
            for column in range(sides):
                a = first + row * stride + column
                b = a + 1
                c = b + stride
                d = a + stride
                faces.extend(((a, b, c), (a, c, d)))
    path.write_text("\n".join(
        ["o " + path.stem]
        + ["v %.6f %.6f %.6f" % vertex for vertex in vertices]
        + ["vt %.6f %.6f" % uv for uv in uvs]
        + ["f " + " ".join(f"{i + 1}/{i + 1}" for i in face) for face in faces]
    ) + "\n", encoding="ascii")
    return len(faces)


def import_tubes(path, folder):
    task = u.AssetImportTask()
    task.filename = str(path)
    task.destination_path = folder
    task.destination_name = path.stem
    task.automated = True
    task.replace_existing = True
    task.save = True
    options = u.FbxImportUI()
    options.import_mesh = True
    options.import_materials = False
    options.import_textures = False
    options.static_mesh_import_data.combine_meshes = True
    options.static_mesh_import_data.auto_generate_collision = False
    task.options = options
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assert len(task.imported_object_paths) == 1, path
    mesh = u.load_asset(task.imported_object_paths[0])
    assert isinstance(mesh, u.StaticMesh), path
    return mesh


def fountain_components():
    subsystem = u.get_editor_subsystem(u.EditorActorSubsystem)
    fountain, = [actor for actor in subsystem.get_all_level_actors()
                 if isinstance(actor, u.WML3FountainVisual)]
    return {c.get_name(): c for c in fountain.get_components_by_class(u.StaticMeshComponent)}


def build_fountain_flow(preview, parts=COMPONENTS):
    layout_path = PACK / "fx-layout.json"
    layout = json.loads(layout_path.read_text(encoding="utf8"))
    cx, cy = layout["tier_center"]
    upper, middle = layout["upper_water_z"], layout["middle_water_z"]
    surface = layout["base_water_low_z"]
    streams = {key: [] for key in COMPONENTS}

    def stream_radius(radius, phase):
        return lambda t: radius * (.83 + .17 * math.sin(math.pi * t)) * (
            1 + .06 * math.sin(math.tau * t * 1.5 + phase))

    def outlet_radius(radius, phase):
        thickness = stream_radius(radius, phase)
        return lambda t: thickness(t) * (.28 + .72 * min(t / .12, 1))

    def overflow_height(t, start, end, lift, rim_lift=0):
        # Hide the open tube inside the source water and clear the raised stone rim.
        submerged_start = start - 2.5
        rim_clearance = rim_lift * t * (1 - t) ** 6
        return submerged_start + lift * t * (1 - t) + (end - submerged_start) * t ** 3 + rim_clearance

    for i in range(4):
        a = i * math.pi / 2
        streams["Jets"].append((
            lambda t, a=a: (cx + math.cos(a) * 40 * t, cy + math.sin(a) * 40 * t,
                            497 + 350 * t * (1 - t) - (499 - upper) * t),
            outlet_radius(4.9, a),
        ))
    for i in range(8):
        a = i * math.pi / 4
        dx, dy = math.cos(a), math.sin(a)
        streams["UpperFall"].append((
            lambda t, dx=dx, dy=dy: (cx + dx * (34 + 66 * t), cy + dy * (34 + 66 * t),
                                     overflow_height(t, upper, middle - 2, 105)),
            outlet_radius(6.6, a),
        ))
        streams["LowerFall"].append((
            lambda t, dx=dx, dy=dy: (cx * (1 - t) + dx * (103 + 162 * t),
                                     cy * (1 - t) + dy * (103 + 162 * t),
                                     overflow_height(t, middle, surface - 3, 138, rim_lift=105)),
            outlet_radius(8.8, a),
        ))
        for j, (spread, reach, height) in enumerate(((-.58, 13, 6), (.06, 19, 9), (.61, 10, 4))):
            angle = a + spread + .15 * math.sin(i * 2.4 + j)
            vx, vy = math.cos(angle), math.sin(angle)
            reach *= 1 + .16 * math.sin(i * 2.4 + j * 1.3)
            height *= 1 + .20 * math.cos(i * 1.7 + j)
            streams["Splash"].append((
                lambda t, dx=dx, dy=dy, vx=vx, vy=vy, reach=reach, height=height:
                    (dx * 265 + vx * reach * t, dy * 265 + vy * reach * t,
                     surface - .5 + 4 * height * t * (1 - t)),
                lambda t: .12 + 1.38 * (1 - t) ** 1.3,
            ))

    output = ROOT / "Saved/L3FountainPaleReview" if preview else PACK / "FXSources"
    output.mkdir(parents=True, exist_ok=True)
    folder = PREVIEW if preview else DESTINATION
    if not preview:
        components = fountain_components()
        for key in parts:
            c = components[key]
            assert c.static_mesh.get_path_name() == layout["meshes"][key], key
            assert c.get_collision_enabled() == u.CollisionEnabled.NO_COLLISION and not c.cast_shadow, key
        backup = ROOT / "Saved/Backups/L3FountainPaleBefore"
        backup.mkdir(parents=True, exist_ok=True)
        for key in parts:
            name = "SM_DeliveredFountain" + key
            for path in (output / (name + ".obj"),
                         ROOT / "Content/Art/L3/DeliveredPack20261106/FX" / (name + ".uasset")):
                if not (backup / path.name).exists():
                    shutil.copy2(path, backup / path.name)

    meshes = {}
    for key in parts:
        paths = streams[key]
        path = output / ("SM_DeliveredFountain" + key + ".obj")
        triangles = write_tubes(path, paths, 4 if key == "Splash" else 6, 8 if key == "Splash" else 20)
        mesh = import_tubes(path, folder)
        if not preview:
            assert mesh.get_path_name() == layout["meshes"][key], key
        meshes[key] = mesh
        u.log(f"L3_FOUNTAIN_FLOW_MESH {key} {triangles} {mesh.get_path_name()}")
    return meshes


if __name__ == "__main__":
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(MAP)
    build_fountain_flow(preview=False)
    u.log("DELIVERED_FOUNTAIN_FX_READY")
