extends "res://scripts/level.gd"
## Real sets beyond the playable map, lit by the chapter's existing environment.
var outcome := 0

func _ready() -> void:
	setup(false)
	match outcome:
		0:
			title_shot = true
			corridor()
			courtyard()
			wall(false,0,0,5.4,3.1)
			make_lin(Vector3(-.38,0,.61),-55)
			for streak in find_children("*","MultiMeshInstance3D",true,false): streak.hide()
			lamp(Vector3(-1.5,1.7,1.03),Color("ffdfa2"),1.12,3.2)
			var sun := DirectionalLight3D.new()
			sun.light_color = Color("ffdda6")
			sun.light_energy = 1.85
			sun.shadow_enabled = true
			sun.rotation_degrees = Vector3(-31,-69,0)
			add_child(sun)
		1:
			apartment()
			wall(true,0,0,4.8,3.1)
			var paper := box(Vector3(2.39,.842,2.7),Vector3(.27,.042,.39),"paper")
			paper.rotation.y = .11
			for x in [2.34,2.41]:
				var lens := TorusMesh.new()
				lens.inner_radius = .051
				lens.outer_radius = .057
				mesh(lens,Vector3(x,.869,2.65),"brass")
				tube(Vector3(x,.867,2.64),Vector3(x,.867,2.77),.003,"brass")
			tube(Vector3(2.34,.866,2.65),Vector3(2.41,.866,2.65),.003,"brass")
		2:
			title_shot = true
			corridor()
			courtyard()
			wall(false,0,0,5.4,3.1)
			leaf.rotation.y = .081

func compose(cam: Camera3D) -> void:
	var origin: Vector3 = [Vector3(-1.71,1.42,2.12),Vector3(2.43,1.37,3.35),Vector3(-1.88,1.34,3.8)][outcome]
	var focus: Vector3 = [Vector3(-1.4,1.24,.71),Vector3(.34,1.1,.75),Vector3(-1.24,1.23,1.7)][outcome]
	cam.global_position = to_global(origin)
	cam.fov = [56.,48.,55.][outcome]
	cam.look_at(to_global(focus))
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(cam,"global_position",cam.global_position-cam.global_basis.z*.26,6.2)

func _process(delta: float) -> void:
	clock += delta
	if outcome==1:
		pendulum.rotation.z = .16*sin(PI*clock)
		altar_light.light_energy = .65+.13*sin(clock*7.)
	else:
		fluctuate(delta)
