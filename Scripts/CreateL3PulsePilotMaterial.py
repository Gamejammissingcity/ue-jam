"""Create the texture-free emissive material for the opt-in L3 pulse pilot."""
import unreal as u

folder = "/Game/Art/L3/PulsePilot"
path = folder + "/M_L3PulsePilot"
assets = u.get_editor_subsystem(u.EditorAssetSubsystem)
graph = u.MaterialEditingLibrary
material = assets.load_asset(path) if assets.does_asset_exist(path) else (
    u.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_L3PulsePilot", folder, u.Material, u.MaterialFactoryNew()
    )
)
graph.delete_all_material_expressions(material)
material.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
material.set_editor_property("blend_mode", u.BlendMode.BLEND_ADDITIVE)
material.set_editor_property("two_sided", True)

def node(cls, x, y):
    return graph.create_material_expression(material, cls, x, y)

uv = node(u.MaterialExpressionTextureCoordinate, -680, 0)
tint = node(u.MaterialExpressionVectorParameter, -680, 100)
tint.set_editor_property("parameter_name", "Tint")
tint.set_editor_property("default_value", u.LinearColor(.60, .42, .77, 1))
inputs = {"UV": uv, "Tint": tint}
for i, name in enumerate(("Progress", "Ring")):
    param = node(u.MaterialExpressionScalarParameter, -680, 230 + 110 * i)
    param.set_editor_property("parameter_name", name)
    param.set_editor_property("default_value", 0.)
    inputs[name] = param

shape = node(u.MaterialExpressionCustom, -340, 0)
shape.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT3)
shape.set_editor_property("code", """
float distanceFromCenter = length(UV - .5);
if (Ring > 1.5)
{
    float radius = lerp(4.0/40, 17.0/40, Progress);
    float edge = abs(distanceFromCenter - radius);
    float spread = max(lerp(.013, .021, Progress), fwidth(distanceFromCenter));
    float profile = edge / spread;
    float band = exp2(-3.0 * profile * profile);
    return float3(.96, .70, .31) * band * .36 * (1 - smoothstep(0, 1, Progress));
}
if (Ring > .5)
{
    // The beam reaches the contact point at 0.12 seconds.
    float time = Progress * .54 - .12;
    float angle = atan2(UV.y - .5, UV.x - .5 + 1e-5);
    float3 ripple = 0;
    const float3 warmGold = float3(.98, .65, .22);
    const float3 paleGold = float3(.98, .82, .48);
    [unroll] for (int index = 0; index < 3; ++index)
    {
        float age = time - .060 * index;
        float phase = saturate(age / (.42 - .060 * index));
        float radius = lerp(9.0, 52.0 - index * 11.0, phase) / 114.0;
        float shape = .023*sin(3*angle + .65*index - 1.8*phase)
                    + .011*sin(5*angle - .4*index + phase);
        radius *= 1 + shape;
        float edge = abs(distanceFromCenter - radius);
        float spread = max(lerp(.010, .015, phase), clamp(fwidth(distanceFromCenter), .0015, .012));
        float profile = edge / spread;
        float band = exp2(-3.0 * profile * profile);
        float light = smoothstep(0, .032, age) * (1 - smoothstep(.06, 1, phase));
        float3 color = lerp(warmGold, paleGold, saturate(.20 * index + .80 * phase));
        float sector = .5 + .5*sin(3*angle - .8*index + .6*phase);
        float breakup = lerp(1, smoothstep(.16,.78,sector),
                             .83*smoothstep(.24,.87,phase));
        ripple += color * band * light * breakup * (0.74 - .15 * index);
    }
    return ripple;
}
// The surface UV along the strip is measured from launch to impact.
float along = UV.x;
float head = Progress * 1.25;
float distanceBehindHead = head - along;
float trail = smoothstep(-.045, .025, distanceBehindHead)
            * (1 - smoothstep(.045, .34, distanceBehindHead));
float crestProfile = (distanceBehindHead - .02)/.065;
float crest = exp2(-3 * crestProfile * crestProfile);
float center = .5 + .025*sin(along*25 - Progress*8);
float width = 1 + .14*sin(along*21 - Progress*8);
float crosswise = abs(UV.y - center) * 2 / width;
float core = exp2(-4 * pow(crosswise/.30, 2));
float halo = exp2(-3 * crosswise * crosswise);
float fade = smoothstep(0,.07,Progress)*(1-smoothstep(.83,1,Progress));
float3 tailColor = lerp(float3(.98,.65,.29),Tint.rgb,.22);
float3 crestColor = float3(1,.88,.57);
return (crestColor*core*crest*1.02 + tailColor*halo*trail*.56)*fade;

""")
pins = []
for name in inputs:
    pin = u.CustomInput()
    pin.set_editor_property("input_name", name)
    pins.append(pin)
shape.set_editor_property("inputs", pins)
for name, source in inputs.items():
    assert graph.connect_material_expressions(source, "", shape, name), name
eye = node(u.MaterialExpressionEyeAdaptation, -310, 360)
floor = node(u.MaterialExpressionMax, -100, 360)
floor.set_editor_property("const_b", .00001)
divide = node(u.MaterialExpressionDivide, 130, 0)
assert graph.connect_material_expressions(eye, "", floor, "A")
assert graph.connect_material_expressions(shape, "", divide, "A")
assert graph.connect_material_expressions(floor, "", divide, "B")
assert graph.connect_material_property(divide, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
graph.recompile_material(material)
assert assets.save_loaded_asset(material)
u.log("L3_PULSE_PILOT_MATERIAL_SAVED")
