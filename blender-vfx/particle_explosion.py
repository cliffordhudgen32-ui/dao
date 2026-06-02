"""
Blender VFX 特效脚本 - 粒子爆炸效果
在 Blender 中打开后，切换到 Scripting 工作区，粘贴运行即可
"""
import bpy
import math
import random

def clear_scene():
    """清空场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    # 清除所有粒子系统
    for mesh in bpy.data.meshes:
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in bpy.data.materials:
        if mat.users == 0:
            bpy.data.materials.remove(mat)

def create_emitter():
    """创建发射器球体"""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.5, segments=32, ring_count=16,
        location=(0, 0, 0)
    )
    emitter = bpy.context.active_object
    emitter.name = "Emitter"

    # 添加发光材质
    mat = bpy.data.materials.new(name="Emitter_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (0.2, 0.5, 1.0, 1.0)
    emission.inputs['Strength'].default_value = 5.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    emitter.data.materials.append(mat)
    return emitter

def create_particle_explosion(emitter, count=5000):
    """创建粒子爆炸系统"""
    ps = emitter.modifiers.new("Explosion", 'PARTICLE_SYSTEM')
    psystem = ps.particle_system
    settings = psystem.settings

    settings.count = count
    settings.lifetime = 120
    settings.frame_start = 1
    settings.frame_end = 5
    settings.emit_from = 'FACE'
    settings.physics_type = 'NEWTON'
    settings.normal_factor = 2.0
    settings.tangent_factor = 1.5
    settings.object_factor = 0
    settings.factor_random = 3.0

    # 渲染为物体（小球）
    settings.render_type = 'OBJECT'
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03, location=(0, 0, 0))
    particle_obj = bpy.context.active_object
    particle_obj.name = "Particle"

    # 粒子发光材质
    mat = bpy.data.materials.new(name="Particle_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (1.0, 0.3, 0.1, 1.0)
    emission.inputs['Strength'].default_value = 10.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])
    particle_obj.data.materials.append(mat)

    settings.instance_object = particle_obj
    particle_obj.hide_render = True
    particle_obj.hide_viewport = True

    return psystem

def setup_camera():
    """设置相机"""
    bpy.ops.object.camera_add(location=(5, -5, 3))
    cam = bpy.context.active_object
    cam.name = "VFX_Camera"
    cam.rotation_euler = (math.radians(65), 0, math.radians(45))
    bpy.context.scene.camera = cam
    return cam

def setup_lighting():
    """设置灯光"""
    # 主光
    bpy.ops.object.light_add(type='AREA', location=(3, -2, 4))
    light = bpy.context.active_object
    light.name = "Key_Light"
    light.data.energy = 500
    light.data.size = 2
    light.data.color = (1.0, 0.9, 0.8)

    # 补光
    bpy.ops.object.light_add(type='AREA', location=(-3, 2, 2))
    fill = bpy.context.active_object
    fill.name = "Fill_Light"
    fill.data.energy = 200
    fill.data.color = (0.5, 0.7, 1.0)

def setup_world():
    """设置世界背景"""
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.01, 0.01, 0.02, 1.0)
    bg.inputs['Strength'].default_value = 0.5

def setup_render():
    """设置渲染参数"""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 128
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 30
    scene.frame_end = 150

    # 开启运动模糊
    scene.render.use_motion_blur = True

    # 开启辉光（合成器）
    scene.use_nodes = True
    tree = scene.node_tree
    nodes = tree.nodes
    links = tree.links

    # 找到渲染层和合成节点
    render_layers = None
    composite = None
    for n in nodes:
        if n.type == 'R_LAYERS': render_layers = n
        if n.type == 'COMPOSITE': composite = n

    if render_layers and composite:
        # 添加辉光节点
        glare = nodes.new('CompositorNodeGlare')
        glare.glare_type = 'BLOOM'
        glare.quality = 'HIGH'
        glare.threshold = 0.8
        glare.size = 7

        links.new(render_layers.outputs['Image'], glare.inputs['Image'])
        links.new(glare.outputs['Image'], composite.inputs['Image'])

def create_force_fields():
    """创建力场 - 让粒子有扰动效果"""
    # 湍流场
    bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 0))
    turb = bpy.context.active_object
    turb.name = "Turbulence"
    turb.field.strength = 5.0
    turb.field.noise = 3.0
    turb.field.size = 1.5

    # 风场
    bpy.ops.object.effector_add(type='WIND', location=(0, -3, 0))
    wind = bpy.context.active_object
    wind.name = "Wind"
    wind.field.strength = 2.0
    wind.rotation_euler = (math.radians(90), 0, 0)

# ===== 主程序 =====
def main():
    print("=== 开始创建粒子爆炸特效 ===")

    clear_scene()
    setup_world()

    emitter = create_emitter()
    create_particle_explosion(emitter, count=5000)
    create_force_fields()

    setup_camera()
    setup_lighting()
    setup_render()

    print("=== 特效创建完成！===")
    print("按 F12 渲染单帧，或 Ctrl+F12 渲染动画")
    print("建议先按空格键预览动画效果")

main()
