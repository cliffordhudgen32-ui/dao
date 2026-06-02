"""
Blender VFX 特效脚本 - 火焰漩涡效果
使用 MantaFlow 流体模拟 + 烟火
"""
import bpy
import math

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for mesh in bpy.data.meshes:
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in bpy.data.materials:
        if mat.users == 0:
            bpy.data.materials.remove(mat)

def setup_world():
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.01, 0.005, 0.005, 1.0)
    bg.inputs['Strength'].default_value = 0.2

def create_vortex_mesh():
    """创建漩涡形状的网格作为火焰发射器"""
    # 创建螺旋曲线
    curve_data = bpy.data.curves.new('Vortex_Curve', type='CURVE')
    curve_data.dimensions = '3D'
    spline = curve_data.splines.new('NURBS')

    # 生成螺旋点
    turns = 5
    steps = 200
    radius = 1.0
    height = 3.0
    spline.points.add(steps - 1)
    for i in range(steps):
        t = i / steps
        angle = t * turns * 2 * math.pi
        x = math.cos(angle) * radius * (1 - t * 0.3)
        y = math.sin(angle) * radius * (1 - t * 0.3)
        z = t * height
        spline.points[i].co = (x, y, z, 1.0)

    spline.use_endpoint_u = True
    spline.order_u = 3

    vortex = bpy.data.objects.new('Vortex_Path', curve_data)
    bpy.context.collection.objects.link(vortex)
    bpy.context.view_layer.objects.active = vortex
    vortex.select_set(True)

    # 曲线转网格
    bpy.ops.object.convert(target='MESH')

    # 给漩涡加实体化修改器让它可见
    solidify = vortex.modifiers.new("Solidify", 'SOLIDIFY')
    solidify.thickness = 0.08

    # 发光材质
    mat = bpy.data.materials.new(name="Vortex_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (1.0, 0.3, 0.05, 1.0)
    emission.inputs['Strength'].default_value = 8.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])
    vortex.data.materials.append(mat)

    return vortex

def create_fire_domain():
    """创建火焰域"""
    bpy.ops.mesh.primitive_cube_add(size=4, location=(0, 0, 1.5))
    domain = bpy.context.active_object
    domain.name = "Fire_Domain"
    domain.scale = (1.5, 1.5, 2.0)

    # 添加烟雾修改器
    bpy.ops.object.modifier_add(type='FLUID')
    fluid_mod = [m for m in domain.modifiers if m.type == 'FLUID'][0]
    fluid_mod.fluid_type = 'DOMAIN'
    fluid_mod.domain_settings.domain_type = 'GAS'
    fluid_mod.domain_settings.resolution_max = 64
    fluid_mod.domain_settings.use_noise = True
    fluid_mod.domain_settings.noise_scale = 2

    # 透明材质（用于体积渲染）
    mat = bpy.data.materials.new(name="Fire_Domain_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # 体积着色器
    principled = nodes.new('ShaderNodeVolumePrincipled')
    principled.inputs['Color'].default_value = (1.0, 0.4, 0.1, 1.0)
    principled.inputs['Emission Color'].default_value = (1.0, 0.3, 0.05, 1.0)
    principled.inputs['Emission Strength'].default_value = 5.0
    principled.inputs['Density'].default_value = 3.0
    principled.inputs['Blackbody Intensity'].default_value = 2.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(principled.outputs['Volume'], output.inputs['Volume'])

    domain.data.materials.append(mat)
    return domain

def create_fire_emitter():
    """创建火焰发射器"""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.3, segments=16, ring_count=8,
        location=(0, 0, 0)
    )
    emitter = bpy.context.active_object
    emitter.name = "Fire_Emitter"
    emitter.scale = (1.0, 1.0, 0.3)

    # 添加流体修改器
    bpy.ops.object.modifier_add(type='FLUID')
    fluid_mod = [m for m in emitter.modifiers if m.type == 'FLUID'][0]
    fluid_mod.fluid_type = 'FLOW'
    fluid_mod.flow_settings.flow_type = 'BOTH'
    fluid_mod.flow_settings.fuel_amount = 2.0
    fluid_mod.flow_settings.temperature = 2.0

    # 使发射器不可见
    emitter.display_type = 'WIRE'

    return emitter

def create_force_fields():
    """创建漩涡力场"""
    # 漩涡力场
    bpy.ops.object.effector_add(type='VORTEX', location=(0, 0, 1.5))
    vortex = bpy.context.active_object
    vortex.name = "Vortex_Force"
    vortex.field.strength = 8.0
    vortex.field.flow = 1.0

    # 向上的风
    bpy.ops.object.effector_add(type='WIND', location=(0, 0, 0))
    wind = bpy.context.active_object
    wind.name = "Upward_Wind"
    wind.field.strength = 3.0
    wind.rotation_euler = (0, 0, 0)  # 向上

    return vortex, wind

def create_ground_plane():
    """创建地面"""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.5))
    ground = bpy.context.active_object
    ground.name = "Ground"

    mat = bpy.data.materials.new(name="Ground_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1.0)
    principled.inputs['Roughness'].default_value = 0.8
    principled.inputs['Metallic'].default_value = 0.2

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    ground.data.materials.append(mat)

    return ground

def setup_camera():
    bpy.ops.object.camera_add(location=(5, -5, 3))
    cam = bpy.context.active_object
    cam.name = "VFX_Camera"
    cam.rotation_euler = (math.radians(65), 0, math.radians(45))
    bpy.context.scene.camera = cam

    # 环绕动画
    cam.keyframe_insert(data_path="rotation_euler", frame=1)
    cam.rotation_euler = (math.radians(65), 0, math.radians(405))
    cam.keyframe_insert(data_path="rotation_euler", frame=300)

def setup_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 128
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 30
    scene.frame_end = 300
    scene.render.use_motion_blur = True

    # 合成器 - 辉光 + 色彩校正
    scene.use_nodes = True
    # Blender 5.1 使用 compositing_node_group
    if hasattr(scene, 'compositing_node_group') and scene.compositing_node_group:
        tree = scene.compositing_node_group
        nodes = tree.nodes
        links = tree.links

        render_layers = None
        composite = None
        for n in nodes:
            if n.type == 'R_LAYERS': render_layers = n
            if n.type == 'COMPOSITE': composite = n

        if render_layers and composite:
            glare = nodes.new('CompositorNodeGlare')
            glare.glare_type = 'BLOOM'
            glare.quality = 'HIGH'
            glare.threshold = 0.3
            glare.size = 6

            # 色彩校正
            color_corr = nodes.new('CompositorNodeColorCorrection')
            color_corr.master_saturation = 1.3
            color_corr.master_contrast = 1.1

            links.new(render_layers.outputs['Image'], glare.inputs['Image'])
            links.new(glare.outputs['Image'], color_corr.inputs['Image'])
            links.new(color_corr.outputs['Image'], composite.inputs['Image'])

def animate_emitter(emitter, frames=300):
    """发射器移动动画 - 螺旋上升"""
    for f in range(1, frames + 1, 5):
        t = f / frames
        x = math.cos(t * math.pi * 6) * (1.0 - t * 0.5)
        y = math.sin(t * math.pi * 6) * (1.0 - t * 0.5)
        z = t * 3.0

        emitter.location = (x, y, z)
        emitter.keyframe_insert(data_path="location", frame=f)

# ===== 主程序 =====
def main():
    print("=== 创建火焰漩涡特效 ===")

    clear_scene()
    setup_world()
    create_ground_plane()

    emitter = create_fire_emitter()
    create_fire_domain()
    create_force_fields()

    # 发射器螺旋动画
    animate_emitter(emitter, frames=300)

    # 装饰性漩涡线
    vortex = create_vortex_mesh()

    setup_camera()

    # 灯光
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 3))
    light = bpy.context.active_object
    light.name = "Fire_Light"
    light.data.energy = 2000
    light.data.color = (1.0, 0.5, 0.2)

    setup_render()

    print("=== 火焰漩涡创建完成！===")
    print("提示：")
    print("1. 先按空格键预览动画")
    print("2. 烟雾/火焰需要烘焙才能正确渲染")
    print("3. 在域物体的物理属性中点击 'Bake All' 进行烘焙")
    print("4. 烘焙完成后再按 Ctrl+F12 渲染动画")

main()
