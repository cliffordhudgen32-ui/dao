"""
Blender VFX 特效脚本 - 魔法传送门效果
旋转的能量环 + 粒子流 + 发光核心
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

def create_energy_ring(radius=2.0, segments=128):
    """创建能量环"""
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius, minor_radius=0.05,
        major_segments=segments, minor_segments=16,
        location=(0, 0, 0)
    )
    ring = bpy.context.active_object
    ring.name = "Energy_Ring"

    # 发光材质
    mat = bpy.data.materials.new(name="Energy_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # 使用自发光 + 菲涅尔效果
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (0.1, 0.6, 1.0, 1.0)
    emission.inputs['Strength'].default_value = 15.0

    fresnel = nodes.new('ShaderNodeFresnel')
    fresnel.inputs['IOR'].default_value = 1.5

    mix = nodes.new('ShaderNodeMixShader')
    transparent = nodes.new('ShaderNodeBsdfTransparent')
    transparent.inputs['Color'].default_value = (0.3, 0.7, 1.0, 1.0)

    output = nodes.new('ShaderNodeOutputMaterial')

    links.new(fresnel.outputs['Fac'], mix.inputs['Fac'])
    links.new(transparent.outputs['BSDF'], mix.inputs[1])
    links.new(emission.outputs['Emission'], mix.inputs[2])
    links.new(mix.outputs['Shader'], output.inputs['Surface'])

    ring.data.materials.append(mat)
    return ring

def create_inner_ring(radius=1.5):
    """创建内环 - 反向旋转"""
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius, minor_radius=0.03,
        major_segments=96, minor_segments=12,
        location=(0, 0, 0)
    )
    ring = bpy.context.active_object
    ring.name = "Inner_Ring"

    mat = bpy.data.materials.new(name="Inner_Energy_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (0.8, 0.2, 1.0, 1.0)
    emission.inputs['Strength'].default_value = 20.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    ring.data.materials.append(mat)
    return ring

def create_core_sphere():
    """创建核心能量球"""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.3, segments=32, ring_count=16,
        location=(0, 0, 0)
    )
    core = bpy.context.active_object
    core.name = "Core_Sphere"

    mat = bpy.data.materials.new(name="Core_Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (0.5, 0.8, 1.0, 1.0)
    emission.inputs['Strength'].default_value = 30.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])

    core.data.materials.append(mat)
    return core

def create_portal_particles():
    """创建传送门粒子流"""
    # 创建一个平面作为粒子发射器
    bpy.ops.mesh.primitive_plane_add(size=0.1, location=(0, 0, 0))
    emitter = bpy.context.active_object
    emitter.name = "Portal_Particles"
    emitter.hide_render = True

    ps = emitter.modifiers.new("Particles", 'PARTICLE_SYSTEM')
    settings = ps.particle_system.settings

    settings.count = 3000
    settings.lifetime = 60
    settings.frame_start = 1
    settings.frame_end = 250
    settings.emit_from = 'VERT'
    settings.physics_type = 'NEWTON'

    # 让粒子沿环形运动
    settings.normal_factor = 0
    settings.tangent_factor = 3.0
    settings.object_factor = 0
    settings.factor_random = 0.5

    # 渲染为物体
    settings.render_type = 'OBJECT'
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.015, location=(100, 100, 100))
    p_obj = bpy.context.active_object
    p_obj.name = "Portal_Particle"

    mat = bpy.data.materials.new(name="Particle_Glow")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    emission = nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value = (0.3, 0.8, 1.0, 1.0)
    emission.inputs['Strength'].default_value = 25.0

    output = nodes.new('ShaderNodeOutputMaterial')
    links.new(emission.outputs['Emission'], output.inputs['Surface'])
    p_obj.data.materials.append(mat)

    settings.instance_object = p_obj
    p_obj.hide_render = True
    p_obj.hide_viewport = True

    return ps

def animate_rotation(ring, frames=250, speed=1.0, axis='Z'):
    """为物体添加旋转动画"""
    ring.rotation_euler = (0, 0, 0)
    ring.keyframe_insert(data_path="rotation_euler", frame=1)

    if axis == 'Z':
        ring.rotation_euler = (0, 0, math.radians(360 * speed))
    elif axis == 'X':
        ring.rotation_euler = (math.radians(360 * speed), 0, 0)

    ring.keyframe_insert(data_path="rotation_euler", frame=frames)

    # 设置线性插值
    if ring.animation_data and ring.animation_data.action:
        for fcurve in ring.animation_data.action.fcurves:
            for kp in fcurve.keyframe_points:
                kp.interpolation = 'LINEAR'

def animate_core_pulse(core, frames=250):
    """核心球体脉冲动画"""
    for f in range(1, frames + 1, 15):
        scale = 1.0 + 0.3 * math.sin(f * 0.1)
        core.scale = (scale, scale, scale)
        core.keyframe_insert(data_path="scale", frame=f)

def setup_camera():
    bpy.ops.object.camera_add(location=(4, -4, 2.5))
    cam = bpy.context.active_object
    cam.name = "Portal_Camera"
    cam.rotation_euler = (math.radians(70), 0, math.radians(45))
    bpy.context.scene.camera = cam

    # 相机环绕动画
    cam.rotation_euler = (math.radians(70), 0, math.radians(45))
    cam.keyframe_insert(data_path="rotation_euler", frame=1)
    cam.rotation_euler = (math.radians(70), 0, math.radians(405))
    cam.keyframe_insert(data_path="rotation_euler", frame=250)

    if cam.animation_data and cam.animation_data.action:
        for fcurve in cam.animation_data.action.fcurves:
            for kp in fcurve.keyframe_points:
                kp.interpolation = 'LINEAR'

def setup_world():
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.005, 0.005, 0.02, 1.0)
    bg.inputs['Strength'].default_value = 0.3

def setup_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 128
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 30
    scene.frame_end = 250
    scene.render.use_motion_blur = True

    # 合成器辉光
    scene.use_nodes = True
    tree = scene.node_tree
    nodes = tree.nodes
    links = tree.links

    render_layers = None
    composite = None
    for n in nodes:
        if n.type == 'R_LAYERS': render_layers = n
        if n.type == 'COMPOSITE': composite = n

    if render_layers and composite:
        glare = nodes.new('CompositorNodeGlare')
        glare.glare_type = 'FOG_GLOW'
        glare.quality = 'HIGH'
        glare.threshold = 0.5
        glare.size = 8

        glare2 = nodes.new('CompositorNodeGlare')
        glare2.glare_type = 'BLOOM'
        glare2.quality = 'HIGH'
        glare2.threshold = 1.0
        glare2.size = 5

        links.new(render_layers.outputs['Image'], glare.inputs['Image'])
        links.new(glare.outputs['Image'], glare2.inputs['Image'])
        links.new(glare2.outputs['Image'], composite.inputs['Image'])

# ===== 主程序 =====
def main():
    print("=== 创建魔法传送门特效 ===")

    clear_scene()
    setup_world()

    # 创建能量环
    outer_ring = create_energy_ring(radius=2.0)
    inner_ring = create_inner_ring(radius=1.5)

    # 设置旋转动画（外环顺时针，内环逆时针）
    animate_rotation(outer_ring, frames=250, speed=2.0, axis='Z')
    animate_rotation(inner_ring, frames=250, speed=-3.0, axis='Z')

    # 创建核心球体
    core = create_core_sphere()
    animate_core_pulse(core, frames=250)

    # 创建粒子
    create_portal_particles()

    setup_camera()
    setup_world()

    # 添加点光源
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0))
    light = bpy.context.active_object
    light.name = "Portal_Light"
    light.data.energy = 1000
    light.data.color = (0.3, 0.7, 1.0)

    setup_render()

    print("=== 魔法传送门创建完成！===")
    print("按空格键预览动画")
    print("按 F12 渲染单帧，Ctrl+F12 渲染动画")

main()
