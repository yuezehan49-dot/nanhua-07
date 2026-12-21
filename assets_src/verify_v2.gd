extends SceneTree
## Checks the actual imported PackedScenes. Run from the project root with
## Godot --headless --path game --script "$PWD/assets_src/verify_v2.gd".
const CONTROLS = {
    "npc_lin_apo": "Torso Head Arm_L Arm_R Basket Fan",
    "npc_laoliang": "Torso Head Arm_L Arm_R Cap Keys Radio Torch flashlight_tip",
    "monster_water_ghost": "Torso Head Arm_L Arm_R Sleeve_L Sleeve_R Skirt",
    "monster_paper_child": "Torso Head Arm_L Arm_R Leg_L Leg_R Lantern",
    "fuse_box": "Door Lever slot_fuse_l slot_fuse_r",
    "vintage_radio": "DialNeedle Knob_Tune Knob_Volume Antenna",
    "hiding_wardrobe": "Door_L Door_R",
    "opera_altar_403": "secret_drawer tablet_pivot incense_slot_1 incense_slot_2 incense_slot_3 curtain_white",
    "underground_shrine": "RitualDisk talisman_anchor_01 talisman_anchor_02 talisman_anchor_03 talisman_anchor_04",
    "battery_pickup": "Cell_L Cell_R",
    "talisman_item": "Cord"
}
const LEGACY = {
    "shrine_altar": "SecretSlot LeftWedge Drawer1 Drawer2 Drawer3",
    "security_door": "Leaf",
    "opera_trunk": "Lid CodeDial1 CodeDial2 CodeDial3 CodeDial4",
    "stone_well": "Grate Pail Spool",
    "vanity_mirror": "Swivel",
    "flashlight": "Slider"
}
var failed := 0
var checked := 0

func check(ok: bool, message: String) -> void:
    checked += 1
    if not ok:
        failed += 1
        printerr("FAIL ",message)

func _initialize() -> void:
    run.call_deferred()

func sightline(door: MeshInstance3D, x: float, y: float) -> bool:
    var pts := door.mesh.get_faces()
    var eye := Vector3(x,y,0)
    var xf := door.global_transform
    for j in range(0,pts.size(),3):
        var hit = Geometry3D.ray_intersects_triangle(eye,Vector3.BACK,xf*pts[j],xf*pts[j+1],xf*pts[j+2])
        if hit != null: return false
    return true

func run() -> void:
    var count := 0
    for file in DirAccess.get_files_at("res://assets/models"):
        if not file.ends_with(".glb"): continue
        count += 1
        var key := file.get_basename()
        var packed = load("res://assets/models/"+file)
        check(packed is PackedScene,file)
        if not packed: continue
        var model: Node3D = packed.instantiate()
        root.add_child(model)
        var meshes := model.find_children("*","MeshInstance3D",true,false)
        check(not meshes.is_empty(),file+" geometry")
        var bounds: AABB
        var first := true
        var pbr := 0
        for obj in meshes:
            var m: MeshInstance3D = obj
            for v in m.mesh.get_faces():
                var xyz: Vector3 = m.global_transform*v
                if first:
                    bounds = AABB(xyz,Vector3.ZERO)
                    first = false
                else:
                    bounds = bounds.expand(xyz)
            for idx in m.mesh.get_surface_count():
                var mat := m.get_active_material(idx) as BaseMaterial3D
                check(mat != null,file+" material")
                if mat and mat.albedo_texture and mat.normal_texture and mat.roughness_texture: pbr += 1
        check(pbr>0,file+" PBR")
        if key in CONTROLS:
            var delta := Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
            print(key,"  size ",bounds.size,"  centre error ",delta,"  PBR surfaces ",pbr)
            check(delta.length()<0.001,file+" origin")
            if key in ["vintage_radio","fuse_box","hiding_wardrobe","underground_shrine","opera_altar_403"]:
                check(not model.find_children("*","CollisionShape3D",true,false).is_empty(),key+" collision")
        if key in CONTROLS or key in LEGACY:
            var names: String = CONTROLS.get(key,LEGACY.get(key,""))
            for suffix in names.split(" "):
                var pattern: String = ("*_" if key in LEGACY else "")+suffix
                var node := model.find_child(pattern,true,false) as Node3D
                check(node!=null,key+"/"+suffix)
                if not node: continue
                var orig := node.transform
                node.rotate_y(.16)
                check(not orig.is_equal_approx(node.transform),key+"/"+suffix+" motion")
                node.transform=orig
        if key=="hiding_wardrobe":
            for s in [-1,1]:
                var door := model.find_child("Door_L" if s<0 else "Door_R",true,false) as MeshInstance3D
                if not door: continue
                for height in [1.35,1.62]:
                    check(sightline(door,s*.27,height),"wardrobe opening "+str(height))
                    check(not sightline(door,s*.27,height+.0225),"wardrobe slat "+str(height))
                check(abs(door.global_position.x-.55*s)<.001,"hinge")
                var before: Vector3 = door.global_transform*door.get_aabb().get_center()
                door.rotate_y(s*PI/2)
                var after: Vector3 = door.global_transform*door.get_aabb().get_center()
                check(after.z>before.z+.2,"outward rotation")
        model.free()
    check(count==29,"expected 29 GLB files")
    print("Checked ",count," models, ",checked," assertions, ",failed," failures")
    quit(1 if failed else 0)

