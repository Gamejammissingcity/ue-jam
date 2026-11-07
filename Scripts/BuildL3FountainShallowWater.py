"""Build the UE version of the fountain's depth-tinted stylized water."""
import unreal as u

folder = "/Game/Art/L3/FountainRaindropPilot"
name = "M_L3FountainShallowWater"
path = f"{folder}/{name}"
assets = u.get_editor_subsystem(u.EditorAssetSubsystem)
lib = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()

def build_fountain_water(output_folder=folder, material_name=name):
    path = f"{output_folder}/{material_name}"
    material = assets.load_asset(path) if assets.does_asset_exist(path) else (
        tools.create_asset(material_name, output_folder, u.Material, u.MaterialFactoryNew())
    )
    assert material
    lib.delete_all_material_expressions(material)
    material.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("two_sided", False)

    def node(cls, x, y):
        return lib.create_material_expression(material, cls, x, y)

    def link(source, target, pin, output=""):
        assert lib.connect_material_expressions(source, output, target, pin), pin

    def scalar(parameter_name, value, x, y):
        result = node(u.MaterialExpressionScalarParameter, x, y)
        result.set_editor_property("parameter_name", parameter_name)
        result.set_editor_property("default_value", value)
        return result

    uv = node(u.MaterialExpressionTextureCoordinate, -1100, 0)
    clock = node(u.MaterialExpressionLinearInterpolate, -1050, 300)
    link(node(u.MaterialExpressionTime, -1350, 220), clock, "A")
    link(scalar("FixedTime", 0., -1350, 300), clock, "B")
    link(scalar("UseFixedTime", 0., -1350, 390), clock, "Alpha")

    stream = scalar("StreamShape", 0., -1400, 480)
    stream_clock = node(u.MaterialExpressionLinearInterpolate, -940, 350)
    link(clock, stream_clock, "A")
    faster = node(u.MaterialExpressionMultiply, -1010, 410)
    faster.set_editor_property("const_b", -4.)
    link(clock, faster, "A")
    link(faster, stream_clock, "B")
    link(stream, stream_clock, "Alpha")

    canal = scalar("CanalShape", 0., -1500, 860)
    world = node(u.MaterialExpressionWorldPosition, -1530, 940)
    world_xy = node(u.MaterialExpressionComponentMask, -1330, 940)
    for channel in ("r", "g"):
        world_xy.set_editor_property(channel, True)
    for channel in ("b", "a"):
        world_xy.set_editor_property(channel, False)
    link(world, world_xy, "")

    def ripple(texture, tiling, speed, y):
        coordinates = node(u.MaterialExpressionTextureCoordinate, -1070, y)
        coordinates.set_editor_property("u_tiling", tiling)
        coordinates.set_editor_property("v_tiling", tiling)
        panner = node(u.MaterialExpressionPanner, -830, y)
        panner.set_editor_property("speed_x", speed[0])
        panner.set_editor_property("speed_y", speed[1])
        stretched = node(u.MaterialExpressionMultiply, -1010, y)
        stretch = node(u.MaterialExpressionConstant2Vector, -1180, y + 45)
        stretch.set_editor_property("r", 1.)
        stretch.set_editor_property("g", .36)
        link(coordinates, stretched, "A")
        link(stretch, stretched, "B")
        mapped = node(u.MaterialExpressionLinearInterpolate, -920, y)
        link(coordinates, mapped, "A")
        link(stretched, mapped, "B")
        link(stream, mapped, "Alpha")
        canal_uv = node(u.MaterialExpressionMultiply, -1120, y + 95)
        canal_uv.set_editor_property("const_b", tiling / 420.)
        link(world_xy, canal_uv, "A")
        surface_uv = node(u.MaterialExpressionLinearInterpolate, -930, y + 80)
        link(mapped, surface_uv, "A")
        link(canal_uv, surface_uv, "B")
        link(canal, surface_uv, "Alpha")
        link(surface_uv, panner, "Coordinate")
        link(stream_clock, panner, "Time")
        sample = node(u.MaterialExpressionTextureSample, -610, y)
        sample.set_editor_property("texture", u.load_asset(
            "/Game/Art/L3/WaterMirrorPrototype/Textures/" + texture))
        sample.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        link(panner, sample, "UVs")
        return sample

    broad = ripple("T_RippleBroad", 1.05, (.024, .015), 520)
    fine = ripple("T_RippleFine", 2.0, (-.029, .019), 770)
    shader = node(u.MaterialExpressionCustom, -270, 0)
    shader.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT4)
    shader.set_editor_property("code", """
float2 n = Broad.xy*.81 + Fine.xy*.19;
float depth = max(SceneDistance - SurfaceDistance, 0) * max(abs(ViewDir.z), .09);
float r = length(UV - .5) * 2;
float shore = 1 - smoothstep(.63, .99, r);
float deep = max(smoothstep(4, 92, depth)*.75, shore*.74);
float3 color = lerp(float3(.18,.52,.46), float3(.028,.18,.255), deep);
float glint = smoothstep(.07,.38, dot(n,float2(.62,.78)));
color += float3(.30,.42,.42)*glint*.34;
float foamNoise = .5 + n.x*.64 + n.y*.37;
float rimBand = smoothstep(.932,.99,r);
float rimFoam = rimBand * smoothstep(.42,.72,foamNoise);
float contact = 1 - smoothstep(.7,3.8,depth);
float columnFoam = contact * (1-smoothstep(.23,.34,r)) * smoothstep(.39,.70,foamNoise);
float foam = max(rimFoam,columnFoam);
float3 shaded = lerp(color,float3(.66,.84,.78),foam*.41);
float4 pool = float4(shaded,lerp(.50,.93,deep)+foam*.07);
float canalDepth = smoothstep(3,80,depth);
float3 canalColor = lerp(float3(.14,.42,.40), float3(.035,.20,.27), .38+.62*canalDepth);
canalColor += float3(.16,.27,.27)*glint;
pool = lerp(pool, float4(canalColor,.88+.08*canalDepth), CanalShape);
float facing = saturate(abs(dot(normalize(Normal), ViewDir)));
float sheen = smoothstep(.09,.42, dot(n,float2(.81,.59)));
float edge = pow(1-facing, 2.3);
float3 streamColor = lerp(float3(.19,.46,.48), float3(.51,.76,.75), sheen*.62+edge*.26);
float falling = smoothstep(.44,.74,UV.y) * (1 - smoothstep(.92,1,UV.y));
float streak = smoothstep(.16,.53, Fine.x + Broad.y * .25);
float packets = .5 + .5*sin(36*UV.y - 12*FlowTime + Broad.x*4);
streamColor += falling * streak * (.025 + .09*packets) * float3(.76,.93,1);
float breakup = falling * (1 - streak) * (.04 + .12*(1-packets));
float4 stream = float4(streamColor,.59+.17*sheen+.12*edge-breakup);
return lerp(pool, stream, StreamShape);
""")
    pins = {
        "UV": (uv, ""),
        "StreamShape": (stream, ""),
        "CanalShape": (canal, ""),
        "FlowTime": (clock, ""),
        "Normal": (node(u.MaterialExpressionPixelNormalWS, -650, 90), ""),
        "Broad": (broad, "RGB"),
        "Fine": (fine, "RGB"),
        "SceneDistance": (node(u.MaterialExpressionSceneDepth, -650, -230), ""),
        "SurfaceDistance": (node(u.MaterialExpressionPixelDepth, -650, -150), ""),
        "ViewDir": (node(u.MaterialExpressionCameraVectorWS, -650, -70), ""),
    }
    inputs = []
    for key in pins:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", key)
        inputs.append(pin)
    shader.set_editor_property("inputs", inputs)
    for key, (expression, output) in pins.items():
        link(expression, shader, key, output)

    rgb = node(u.MaterialExpressionComponentMask, 0, 0)
    rgb.set_editor_property("r", True)
    rgb.set_editor_property("g", True)
    rgb.set_editor_property("b", True)
    link(shader, rgb, "")
    alpha = node(u.MaterialExpressionComponentMask, 0, 180)
    for channel in ("r", "g", "b"):
        alpha.set_editor_property(channel, False)
    alpha.set_editor_property("a", True)
    link(shader, alpha, "")
    eye = node(u.MaterialExpressionEyeAdaptation, 0, 325)
    safe = node(u.MaterialExpressionMax, 190, 325)
    safe.set_editor_property("const_b", .00001)
    link(eye, safe, "A")
    emissive = node(u.MaterialExpressionDivide, 380, 0)
    link(rgb, emissive, "A")
    link(safe, emissive, "B")
    assert lib.connect_material_property(emissive, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert lib.connect_material_property(alpha, "", u.MaterialProperty.MP_OPACITY)
    offset = node(u.MaterialExpressionCustom, -250, -390)
    offset.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT3)
    offset.set_editor_property("code", """
float t = saturate(UV.y);
return float3(0,0,t*t*WaterRiseCm);
""")
    offset_pins = {
        "UV": uv,
        "WaterRiseCm": scalar("WaterRiseCm", 0., -670, -490),
    }
    offset_inputs = []
    for key in offset_pins:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", key)
        offset_inputs.append(pin)
    offset.set_editor_property("inputs", offset_inputs)
    for key, expression in offset_pins.items():
        link(expression, offset, key)
    assert lib.connect_material_property(offset, "", u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    lib.recompile_material(material)
    assert assets.save_loaded_asset(material)
    u.log("L3_FOUNTAIN_SHALLOW_WATER_SAVED")
    return material


def build_water_instance(parent, output_folder, instance_name, parameter):
    instance_path = f"{output_folder}/{instance_name}"
    instance = assets.load_asset(instance_path) if assets.does_asset_exist(instance_path) else (
        tools.create_asset(instance_name, output_folder, u.MaterialInstanceConstant,
                           u.MaterialInstanceConstantFactoryNew())
    )
    assert instance
    lib.set_material_instance_parent(instance, parent)
    lib.update_material_instance(instance)
    lib.set_material_instance_scalar_parameter_value(instance, parameter, 1.)
    lib.update_material_instance(instance)
    assert lib.get_material_instance_scalar_parameter_value(instance, parameter) == 1.
    assert assets.save_loaded_asset(instance)
    return instance

def build_stream_material(parent, output_folder, instance_name="MI_L3FountainShallowFlow"):
    return build_water_instance(parent, output_folder, instance_name, "StreamShape")


def build_canal_material(parent, output_folder):
    return build_water_instance(parent, output_folder, "MI_L3FountainShallowCanal", "CanalShape")


if __name__ == "__main__":
    build_fountain_water()
