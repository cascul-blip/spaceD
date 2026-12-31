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
const CORVETTES = [
    preload("res://assets/kagero/corvette_0.glb"),
    preload("res://assets/kagero/corvette_1.glb"),
    preload("res://assets/kagero/corvette_2.glb"),
    preload("res://assets/kagero/corvette_3.glb")
]
const INAZUMA_CORVETTES = [
    preload("res://assets/inazuma/corvette_0.glb"),
    preload("res://assets/inazuma/corvette_1.glb"),
    preload("res://assets/inazuma/corvette_2.glb"),
    preload("res://assets/inazuma/corvette_3.glb")
]
enum ShipKind { HOTARU, TSUBAME, KAGERO, INAZUMA }
var current_ship := ShipKind.HOTARU
var player: AnimationPlayer
var paused := false
var camera := Camera3D.new()
var caption := Label.new()
var ship: Node3D
var yaw := -0.86
var pitch := 0.56
var spin := true


func _default_camera_size() -> float:
    match current_ship:
        ShipKind.HOTARU:
            return 57.0
        ShipKind.KAGERO:
            return 68.0
        ShipKind.INAZUMA:
            return 78.0
        _:
            return 19.0


func _ready() -> void:
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("101a2c")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("bacce6")
    env.ambient_light_energy = 0.48
    camera.environment = env
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = _default_camera_size()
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
    controls.text = "H  Hotaru     T  Tsubame     K  Kagerō     I  Inazuma     /     Drag  Orbit     Wheel  Zoom     /     Space  Spin     A  Harvest     1–4  Detail     R  Reset"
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


func show_model(level: int, restart := false) -> void:
    var time := 0.0
    if restart:
        paused = false
    elif is_instance_valid(player):
        time = player.current_animation_position
    player = null
    if ship:
        ship.free()
    var roster: Array
    var title: String
    match current_ship:
        ShipKind.HOTARU:
            roster = HARVESTERS
            title = "HAR-01    /    HOTARU"
        ShipKind.KAGERO:
            roster = CORVETTES
            title = "CV-01    /    KAGERŌ"
        ShipKind.INAZUMA:
            roster = INAZUMA_CORVETTES
            title = "CV-02    /    INAZUMA"
        _:
            roster = MODELS
            title = "FTR-01    /    TSUBAME"
    ship = roster[level].instantiate()
    add_child(ship)
    if current_ship == ShipKind.HOTARU:
        player = ship.find_child("AnimationPlayer") as AnimationPlayer
        if not player or not player.has_animation("Scene"):
            push_error("Missing Hotaru harvesting animation")
            get_tree().quit(1)
            return
        player.get_animation("Scene").loop_mode = Animation.LOOP_LINEAR
        player.play("Scene")
        player.seek(time, true)
        player.speed_scale = 0.0 if paused else 1.0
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
            camera.size = minf(140, camera.size * 1.1)
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_A:
                if player:
                    paused = not paused
                    player.speed_scale = 0.0 if paused else 1.0
            KEY_SPACE:
                spin = not spin
            KEY_1, KEY_2, KEY_3, KEY_4:
                show_model(event.keycode - KEY_1)
            KEY_H, KEY_T, KEY_K, KEY_I, KEY_R:
                if event.keycode == KEY_H:
                    current_ship = ShipKind.HOTARU
                elif event.keycode == KEY_T:
                    current_ship = ShipKind.TSUBAME
                elif event.keycode == KEY_K:
                    current_ship = ShipKind.KAGERO
                elif event.keycode == KEY_I:
                    current_ship = ShipKind.INAZUMA
                yaw = -0.86
                pitch = 0.56
                camera.size = _default_camera_size()
                show_model(0, true)


func verify_models() -> void:
    current_ship = ShipKind.TSUBAME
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
    current_ship = ShipKind.HOTARU
    if not verify_harvesters():
        push_error("Hotaru geometry or detail check failed")
        get_tree().quit(1)
        return
    print("Verified four Hotaru models and harvesting cycles")
    current_ship = ShipKind.KAGERO
    if not verify_corvettes():
        push_error("Kagero geometry or detail check failed")
        get_tree().quit(1)
        return
    print("Verified four Kagero models and all attachment points")
    current_ship = ShipKind.INAZUMA
    if not verify_inazuma():
        push_error("Inazuma geometry or detail check failed")
        get_tree().quit(1)
        return
    print("Verified four Inazuma models and all attachment points")
    get_tree().quit()


func verify_corvettes() -> bool:
    var previous := 40001
    for level in CORVETTES.size():
        show_model(level)
        var body := ship.find_child("Kagero") as MeshInstance3D
        if not body or not body.mesh:
            return false
        var count := body.mesh.get_faces().size() / 3
        var bounds := body.get_aabb()
        print("Kagero LOD ", level, " triangles ", count, " size ", bounds.size)
        if count < 1 or count >= previous:
            return false
        if absf(bounds.size.z - 75.0) > 0.6 or absf(bounds.size.x - 30.7) > 0.6:
            return false
        previous = count
        for prefix in ["Gun", "Engine"]:
            for side in ["Port", "Starboard"]:
                for tier in ["Upper", "Lower"]:
                    if not ship.find_child(prefix + "_" + side + "_" + tier):
                        return false
    return true


func verify_inazuma() -> bool:
    var previous := 40001
    for level in INAZUMA_CORVETTES.size():
        show_model(level)
        var body := ship.find_child("Inazuma") as MeshInstance3D
        if not body or not body.mesh:
            return false
        var count := body.mesh.get_faces().size() / 3
        var bounds := body.get_aabb()
        print("Inazuma LOD ", level, " triangles ", count, " size ", bounds.size)
        if count < 1 or count >= previous:
            return false
        if absf(bounds.size.z - 85.2) > 0.6 or absf(bounds.size.x - 40.0) > 0.6:
            return false
        previous = count
        for empty_name in ["Missile_Port", "Missile_Starboard", "Engine_Central", "Engine_Port", "Engine_Starboard"]:
            if not ship.find_child(empty_name):
                return false
    return true


func verify_harvesters() -> bool:
    var previous := 65001
    for level in HARVESTERS.size():
        show_model(level)
        var body := ship.find_child("Hotaru") as MeshInstance3D
        if not body or not body.mesh:
            return false
        if not player or absf(player.current_animation_length - 8.0) > 0.01:
            return false
        var count := 0
        for part in ship.find_children("*", "MeshInstance3D"):
            count += part.mesh.get_faces().size() / 3
        if level > 0 and (absf(player.current_animation_position - 3.6) > 0.01 or player.speed_scale != 0.0):
            return false
        # Extended arms with the jaws opening, before the sweep.
        player.seek(2.125, true)
        var bounds := body.get_aabb()
        for part in ship.find_children("*", "MeshInstance3D"):
            if not part.name.begins_with("Ore_") and not part.name.begins_with("Cutter_"):
                bounds = bounds.merge(part.global_transform * part.get_aabb())
        print("Hotaru LOD ", level, " triangles ", count, " size ", bounds.size)
        if count <= 0 or count >= previous:
            return false
        if absf(bounds.size.z - 65.0) > 0.6 or absf(bounds.size.x - 28.6) > 1.0:
            return false
        if level == 0 and absf(body.get_aabb().size.y - 22.0) > 0.1:
            return false
        previous = count
        if not verify_cycle():
            return false
        # Simulate changing detail in the middle of a paused cut.
        player.seek(3.6, true)
        paused = true
        player.speed_scale = 0.0
    return true


func verify_cycle() -> bool:
    var gate := ship.find_child("Ore_grille") as Node3D
    var ore := ship.find_child("Ore_00") as Node3D
    var door := ship.find_child("Ore_grille_mesh") as MeshInstance3D
    if not gate or not ore or not door:
        return false
    player.seek(0.0, true)
    var closed := gate.to_global(Vector3.DOWN * 5.5)
    player.seek(3.6, true)
    var travel := gate.to_global(Vector3.DOWN * 5.5) - closed
    if travel.y < 4.9 or travel.z < 5.4 or ore.scale.x < 0.9:
        return false
    for side in ["Port", "Starboard"]:
        var harness := ship.find_child("Harness_" + side + "_mesh") as MeshInstance3D
        if not harness:
            return false
        for frame in range(193):
            player.seek(frame / 24.0, true)
            var hoses := harness.global_transform * harness.get_aabb()
            var intake := door.global_transform * door.get_aabb()
            if hoses.end.x >= intake.position.x and hoses.position.x <= intake.end.x:
                push_error("%s hoses enter intake at frame %d" % [side, frame + 1])
                return false
        var wrist := ship.find_child("Wrist_" + side) as Node3D
        var beam := ship.find_child("Cutter_" + side) as Node3D
        var hook := ship.find_child("Upper_" + side) as Node3D
        var tooth := ship.find_child("Lower_" + side) as Node3D
        if not wrist or not beam or not hook or not tooth:
            return false
        player.seek(0.0, true)
        var folded := wrist.global_position
        player.seek(2.64, true)
        if (beam.scale.z > 0.5) != (side == "Port"):
            return false
        player.seek(3.5, true)
        if wrist.global_position.distance_to(folded) < 6 or beam.scale.z < 0.6:
            return false
        if absf(rad_to_deg(hook.rotation.x) - 26) > 0.2 or absf(rad_to_deg(tooth.rotation.x) + 18) > 0.2:
            return false
        player.seek(7.9, true)
        if wrist.global_position.distance_to(folded) > 0.02 or beam.scale.z > 0.01:
            return false
    return gate.to_global(Vector3.DOWN * 5.5).distance_to(closed) < 0.02 and ore.scale.x < 0.01
