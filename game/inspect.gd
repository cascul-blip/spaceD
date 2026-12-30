extends Node3D

const MODELS = [
    preload("res://assets/tsubame/fighter_0.glb"),
    preload("res://assets/tsubame/fighter_1.glb"),
    preload("res://assets/tsubame/fighter_2.glb"),
    preload("res://assets/tsubame/fighter_3.glb")
]
const HARVESTERS = [
    preload("res://assets/hotaru/harvester_0.glb"),
    preload("res://assets/hotaru/harvester_1.glb"),
    preload("res://assets/hotaru/harvester_2.glb"),
    preload("res://assets/hotaru/harvester_3.glb")
]
var hotaru := true
var camera := Camera3D.new()
var caption := Label.new()
var ship: Node3D
var yaw := -0.86
var pitch := 0.56
var spin := true


func _ready() -> void:
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("101a2c")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("bacce6")
    env.ambient_light_energy = 0.48
    camera.environment = env
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = 57 if hotaru else 19
    add_child(camera)
    add_sun(Vector3(-48, -40, 0), Color("fff3dd"), 1.45)
    add_sun(Vector3(-20, 145, 0), Color("91cfff"), 1.1)
    add_sun(Vector3(55, 20, 0), Color("aec6ed"), 0.6)
    add_child(caption)
    caption.position = Vector2(32, 26)
    caption.add_theme_font_size_override("font_size", 22)
    var controls := Label.new()
    add_child(controls)
    controls.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
    controls.position = Vector2(32, 750)
    controls.text = "H  Hotaru     T  Tsubame     /     Drag  Orbit     Wheel  Zoom     /     Space  Spin     1–4  Detail     R  Reset"
    controls.modulate = Color("96cddd")
    show_model(0)
    if "--verify" in OS.get_cmdline_user_args():
        verify_models()


func add_sun(angles: Vector3, color: Color, power: float) -> void:
    var sun := DirectionalLight3D.new()
    add_child(sun)
    sun.rotation_degrees = angles
    sun.light_color = color
    sun.light_energy = power


func show_model(level: int) -> void:
    if ship:
        ship.free()
    ship = (HARVESTERS if hotaru else MODELS)[level].instantiate()
    add_child(ship)
    var title := "HAR-01    /    HOTARU" if hotaru else "FTR-01    /    TSUBAME"
    caption.text = title + "      •      LOD %d" % level


func _process(delta: float) -> void:
    if spin:
        yaw += delta * 0.32
    camera.position = Vector3(sin(yaw)*cos(pitch), sin(pitch), -cos(yaw)*cos(pitch)) * 105
    camera.look_at(Vector3.ZERO)


func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        spin = false
        yaw += event.relative.x * 0.008
        pitch = clampf(pitch + event.relative.y * 0.008, -1.56, 1.56)
    if event is InputEventMouseButton and event.pressed:
        if event.button_index == MOUSE_BUTTON_WHEEL_UP:
            camera.size = maxf(3, camera.size / 1.1)
        if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
            camera.size = minf(120, camera.size * 1.1)
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_SPACE:
                spin = not spin
            KEY_1, KEY_2, KEY_3, KEY_4:
                show_model(event.keycode - KEY_1)
            KEY_H, KEY_T, KEY_R:
                if event.keycode != KEY_R:
                    hotaru = event.keycode == KEY_H
                yaw = -0.86
                pitch = 0.56
                camera.size = 57 if hotaru else 19
                show_model(0)


func verify_models() -> void:
    hotaru = false
    var previous := 6001
    for level in MODELS.size():
        show_model(level)
        var body := ship.find_child("Tsubame") as MeshInstance3D
        if not body:
            get_tree().quit(1)
            return
        var count := body.mesh.get_faces().size() / 3
        print("LOD ", level, " triangles ", count, " bounds ", body.get_aabb())
        if count < 1 or count >= previous:
            get_tree().quit(1)
            return
        var painted := false
        for i in body.mesh.get_surface_count():
            var mat := body.mesh.surface_get_material(i) as StandardMaterial3D
            if mat and mat.albedo_texture and mat.albedo_texture.get_width() == 2048:
                painted = true
        if not painted or absf(body.get_aabb().size.z - 22.0) > 0.1:
            push_error("Missing armor texture or wrong scale")
            get_tree().quit(1)
            return
        previous = count
        for prefix in ["Engine", "Gun", "Missile"]:
            for side in ["Port", "Starboard"]:
                if not ship.find_child(prefix + "_" + side):
                    get_tree().quit(1)
                    return
    print("Verified four models and all attachment points")
    hotaru = true
    if not verify_harvesters():
        push_error("Hotaru geometry or detail check failed")
        get_tree().quit(1)
        return
    print("Verified four Hotaru models, dimensions and detail levels")
    get_tree().quit()


func verify_harvesters() -> bool:
    var previous := 65001
    for level in HARVESTERS.size():
        show_model(level)
        var body := ship.find_child("Hotaru") as MeshInstance3D
        if not body or not body.mesh:
            return false
        var count := body.mesh.get_faces().size() / 3
        var bounds := body.get_aabb().size
        print("Hotaru LOD ", level, " triangles ", count, " size ", bounds)
        if count <= 0 or count >= previous:
            return false
        if absf(bounds.z - 65.0) > 0.5 or absf(bounds.x - 28.6) > 1.0:
            return false
        if level == 0 and absf(bounds.y - 22.0) > 0.1:
            return false
        previous = count
    return true
