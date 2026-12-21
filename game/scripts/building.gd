extends Node3D
## Metric construction kit. Structural solids block the body and the ray (1).
## Small inspection volumes only stop the ray (2).

const UI_THEME = preload("res://assets/ui_theme.tres")
const MODEL_PATH := "res://assets/models/%s.glb"
const WARM := Color("ffb458")
const COLD := Color("91dbff")
var models: Dictionary = {}
var mats: Dictionary = {}
var environment: Environment
var mains: Array[OmniLight3D] = []
var bulbs: Array[MeshInstance3D] = []
var targets: Dictionary = {}

func setup(install_environment := true) -> void:
	environment = Environment.new()
	if install_environment:
		var world := WorldEnvironment.new()
		world.environment = environment
		add_child(world)
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("29485b")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("94bbce")
	environment.ambient_light_energy = 0.269
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_exposure = 1.05
	environment.volumetric_fog_enabled = true
	environment.volumetric_fog_density = .018
	environment.volumetric_fog_albedo = Color("6896a0")
	environment.volumetric_fog_length = 22.
	environment.volumetric_fog_anisotropy = .48
	environment.glow_enabled = true
	environment.glow_intensity = 0.83
	environment.glow_bloom = 0.085
	environment.glow_hdr_threshold = 1.15
	environment.fog_enabled = true
	environment.fog_light_color = Color("416372")
	environment.fog_density = 0.019
	environment.ssao_enabled = true
	environment.ssao_radius = 0.52
	environment.ssao_intensity = 2.0
	environment.ssr_enabled = true
	environment.ssr_depth_tolerance = 0.26
	for key in ["PeelingPlaster", "DampBrick", "Terrazzo", "OldWoodFloor"]:
		var m := StandardMaterial3D.new()
		var path := "res://assets/textures/TEX_%s_" % key
		m.albedo_texture = load(path+"BaseColor.png")
		m.normal_enabled = true
		m.normal_texture = load(path+"Normal.png")
		m.normal_scale = 0.6
		m.roughness_texture = load(path+"Roughness.png")
		m.roughness = 0.51 if key=="Terrazzo" else 0.89
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3.ONE * (0.40 if key=="Terrazzo" else 0.42)
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		mats[key] = m
	tint("plaster","PeelingPlaster","e2d8bc")
	tint("jade","PeelingPlaster","57978b")
	tint("brick","DampBrick","888984")
	tint("floor","Terrazzo","afb2a5")
	tint("wood","OldWoodFloor","995638")
	tint("lacquer","OldWoodFloor","c33724")
	tint("timber","OldWoodFloor","553e2e")
	tint("slate","PeelingPlaster","646966")
	paint("ink","172122")
	paint("green","143730")
	paint("rust","493b32",0.56,0.46)
	paint("brass","cb954b",0.43,0.66)
	paint("iron","384544",0.46,0.55)
	paint("enamel","16464b",0.28)
	paint("red","992317")
	paint("thread","f32616",0.6,0,0.22)
	paint("paper","ebd2a3")
	paint("glass","75b7d1",0.14,0.25,0.28)
	paint("lit","ffc376",0.46,0,3.2)
	tint("scroll","OldWoodFloor","ea4935")

func tint(key: String, source: String, color: String) -> void:
	var m: StandardMaterial3D = mats[source].duplicate()
	m.albedo_color = Color(color)
	mats[key] = m

func paint(key: String, color: String, rough := 0.8, metal := 0., glow := 0.) -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(color)
	m.roughness = rough
	m.metallic = metal
	if glow > 0:
		m.emission_enabled = true
		m.emission = m.albedo_color
		m.emission_energy_multiplier = glow
	mats[key] = m

func group(id: String, at: Vector3, yaw := 0., parent: Node3D = self) -> Node3D:
	var node := Node3D.new()
	node.name = id
	parent.add_child(node)
	node.position = at
	node.rotation_degrees.y = yaw
	return node

func model(id: String, at: Vector3, yaw := 0., parent: Node3D = self) -> Node3D:
	if not models.has(id):
		models[id] = load(MODEL_PATH % id)
	var scene: PackedScene = models[id]
	var item: Node3D = scene.instantiate()
	item.name = id
	parent.add_child(item)
	item.position = at
	item.rotation_degrees.y = yaw
	return item

func part(item: Node3D, suffix: String) -> Node3D:
	return item.find_child("*_"+suffix,true,false)

func mesh(shape: PrimitiveMesh, at: Vector3, mat: String, parent: Node3D = self) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.mesh = shape
	obj.material_override = mats[mat]
	parent.add_child(obj)
	obj.position = at
	return obj

func box(at: Vector3, size: Vector3, mat: String, parent: Node3D = self) -> MeshInstance3D:
	var shape := BoxMesh.new()
	shape.size = size
	return mesh(shape, at, mat, parent)

func tube(a: Vector3, b: Vector3, radius: float, mat: String, parent: Node3D = self) -> MeshInstance3D:
	var shape := CylinderMesh.new()
	shape.height = a.distance_to(b)
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.radial_segments = 16
	var obj := mesh(shape, (a+b)/2., mat, parent)
	obj.quaternion = Quaternion(Vector3.UP, (b-a).normalized())
	return obj

func solid(at: Vector3, size: Vector3, id := "", parent: Node3D = self, layer := 1) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	parent.add_child(body)
	body.position = at
	var shape := BoxShape3D.new()
	shape.size = size
	var col := CollisionShape3D.new()
	col.shape = shape
	body.add_child(col)
	if not id.is_empty():
		body.set_meta("action", id)
		targets[id] = body
	return body

func block(at: Vector3, size: Vector3, mat: String, id := "", parent: Node3D = self) -> StaticBody3D:
	box(at,size,mat,parent)
	return solid(at,size,id,parent)

func lettering(words: String, at: Vector3, height: float, yaw := 0., color := "efddb3", parent: Node3D = self) -> Label3D:
	var label := Label3D.new()
	label.font = UI_THEME.default_font
	label.font_size = 56
	label.pixel_size = height/56.0
	label.outline_size = 0
	label.text = words
	label.modulate = Color(color)
	label.shaded = true
	label.double_sided = false
	label.line_spacing = 4.
	parent.add_child(label)
	label.position = at
	label.rotation_degrees.y = yaw
	return label

func lamp(at: Vector3, color: Color, energy: float, radius: float, shadows := false) -> OmniLight3D:
	var l := OmniLight3D.new()
	add_child(l)
	l.position = at
	l.light_color = color
	l.light_energy = energy
	l.omni_range = radius
	l.omni_attenuation = 1.45
	l.shadow_enabled = shadows
	l.shadow_bias = 0.045
	return l

func pendant(at: Vector3, energy: float) -> OmniLight3D:
	var item := model("corridor_lamp",at)
	part(item,"Tungsten").material_override = mats.lit
	bulbs.append(part(item,"Tungsten"))
	var bulb := lamp(at-Vector3(0,.61,0),WARM,energy,4.6,true)
	bulb.set_meta("base",energy)
	mains.append(bulb)
	return bulb

# Walls parallel to X, or to Z if along_z. Doorways are genuine gaps.
func wall(along_z: bool, plane: float, a: float, b: float, top: float, bottom := 0., mat := "plaster") -> void:
	var center := Vector3((a+b)/2.,0,plane)
	if along_z:
		center = Vector3(plane,0,(a+b)/2.)
	var wall_node := group("Wall",center,90 if along_z else 0)
	var w := b-a
	solid(Vector3(0,(bottom+top)/2.,0),Vector3(w,top-bottom,.08),"",wall_node)
	if mat == "plaster" and bottom < 1.08 and top >= 1.1:
		box(Vector3(0,(bottom+1.08)/2.,0),Vector3(w,1.08-bottom,.08),"jade",wall_node)
		box(Vector3(0,1.064,0),Vector3(w,.027,.085),"green",wall_node)
		box(Vector3(0,1.026,0),Vector3(w,.009,.085),"green",wall_node)
		if bottom == 0:
			box(Vector3(0,.065,0),Vector3(w,.13,.107),"slate",wall_node)
		bottom = 1.08
	box(Vector3(0,(bottom+top)/2.,0),Vector3(w,top-bottom,.08),mat,wall_node)

func slab(x1: float,x2: float,z1: float,z2: float,h: float,mat := "floor") -> void:
	var c := Vector3((x1+x2)/2.,0,(z1+z2)/2.)
	var d := Vector3(x2-x1,.14,z2-z1)
	block(c-Vector3(0,.07,0),d,mat)
	if h > 0:
		block(c+Vector3(0,h+.07,0),d,"plaster")
	if mat=="floor":
		for s in [-1,1]:
			box(c+Vector3(0,.0004,s*(d.z/2.-.16)),Vector3(d.x-.28,.001,.048),"green")
			box(c+Vector3(s*(d.x/2.-.16),.0004,0),Vector3(.048,.001,d.z-.28),"green")

func window_grid(at: Vector3, width: float, height: float, yaw: float, bars := false) -> void:
	var frame := group("Grille", at, yaw)
	var n := roundi(width / (.19 if bars else .37))
	for i in n+1:
		var x := width*(float(i)/n-.5)
		if bars:
			tube(Vector3(x,-height/2.,0),Vector3(x,height/2.,0),.014,"rust",frame)
		else:
			box(Vector3(x,0,0),Vector3(.052,height,.08),"timber",frame)
	for s in [-1,1]:
		box(Vector3(0,s*height/2.,0),Vector3(width+.08,.085,.22),"slate",frame)
		box(Vector3(0,s*height*.24,0),Vector3(width,.038,.06),"iron" if bars else "timber",frame)

func rain(at: Vector3, half_width: float, half_depth: float, amount: int) -> void:
	var streak := BoxMesh.new()
	streak.size = Vector3(.003,.116,.002)
	var shader := ShaderMaterial.new()
	shader.shader = preload("res://assets/rain.gdshader")
	streak.material = shader
	var drops := MultiMesh.new()
	drops.transform_format = MultiMesh.TRANSFORM_3D
	drops.use_custom_data = true
	drops.mesh = streak
	drops.instance_count = amount
	var rng := RandomNumberGenerator.new()
	rng.seed = amount
	for i in amount:
		var offset := Vector3(rng.randf_range(-half_width,half_width),0,rng.randf_range(-half_depth,half_depth))
		var basis := Basis(Vector3.BACK,-.035).scaled(Vector3(1,rng.randf_range(.51,1.33),1))
		drops.set_instance_transform(i,Transform3D(basis,offset))
		drops.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf_range(.41,.91)))
	var veil := MultiMeshInstance3D.new()
	veil.multimesh = drops
	veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	veil.custom_aabb = AABB(Vector3(-8,-10,-8),Vector3(16,11,16))
	add_child(veil)
	veil.position = at

func facade(at: Vector3, yaw: float) -> void:
	var outside := group("AcrossTheLane",at,yaw)
	box(Vector3.ZERO,Vector3(17,22,.4),"brick",outside)
	for row in range(-2,4):
		var y := 3.1*row
		box(Vector3(0,y-.91,.54),Vector3(17,.19,1.25),"slate",outside)
		for i in range(-3,4):
			var x := 2.4*i
			box(Vector3(x,y+.43,.24),Vector3(1.24,1.51,.12),"timber",outside)
			for side in [-1,1]:
				var lit := posmod(i*11+row*3,9) == 1
				box(Vector3(x+.29*side,y+.43,.314),Vector3(.53,1.35,.021),"lit" if lit else "glass",outside)
			box(Vector3(x,y+.78,.35),Vector3(1.22,.055,.1),"iron",outside)
			tube(Vector3(x+1,y-1.6,.4),Vector3(x+1,y+1.6,.4),.056,"iron",outside)

