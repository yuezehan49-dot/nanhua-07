extends CharacterBody3D

signal step
var camera := Camera3D.new()
var ray := RayCast3D.new()
var flashlight := SpotLight3D.new()
var torch: Node3D
var charge := 100.
var stamina := 100.
var crouching := false
var running := false
var exhausted := false
var hidden_in: Node3D
var outside: Transform3D
var eye := 1.55
var noise := 0.
var shock := 0.
var locked := false
var stride := 0.
var step_distance := 0.
var sway := 0.
var swing := Vector2.ZERO
var walk_amount := 0.

func _ready() -> void:
	position = Vector3(-1.47,.03,2.62)
	rotation.y = -1.33
	floor_snap_length = .26
	floor_max_angle = .76
	floor_constant_speed = true
	collision_layer = 4
	collision_mask = 1
	var collision := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = .218
	capsule.height = 1.72
	collision.position.y = .86
	collision.shape = capsule
	add_child(collision)
	add_child(camera)
	camera.current = true
	camera.position.y = eye
	camera.rotation.x = -.159
	camera.near = .031
	camera.fov = 71
	camera.add_child(ray)
	ray.target_position = Vector3(0,0,-2.35)
	ray.collision_mask = 3
	ray.hit_from_inside = true
	ray.enabled = true
	torch = preload("res://assets/models/flashlight.glb").instantiate()
	camera.add_child(torch)
	# Scale the near-camera model and its offset together. Its silhouette
	# stays constant and the lens stays inside the player capsule.
	torch.scale = Vector3.ONE*.35
	torch.rotation_degrees = Vector3(-80,4,0)
	for piece in torch.find_children("*","MeshInstance3D",true,false):
		piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		piece.layers = 2
	camera.add_child(flashlight)
	flashlight.light_color = Color("ffdfab")
	flashlight.position = Vector3(.074,-.046,0)
	flashlight.light_energy = 2.25
	flashlight.light_volumetric_fog_energy = 2.1
	flashlight.spot_range = 8.5
	flashlight.spot_angle = 28
	flashlight.spot_angle_attenuation = 1.73
	flashlight.spot_attenuation = .83
	flashlight.shadow_enabled = true
	flashlight.light_cull_mask = 1
	flashlight.visible = false
	var rim := OmniLight3D.new()
	rim.position = Vector3(.024,.032,-.092)
	rim.light_color = Color("acdfec")
	rim.light_energy = .036
	rim.light_cull_mask = 2
	camera.add_child(rim)
	pose(0.)

func mouse_look(movement: Vector2) -> void:
	if hidden_in:
		camera.rotation.y = clampf(camera.rotation.y-movement.x*.0015,-.48,.48)
		camera.rotation.x = clampf(camera.rotation.x-movement.y*.0015,-.34,.32)
		return
	rotate_y(-movement.x*.0023)
	camera.rotation.x = clampf(camera.rotation.x-movement.y*.0023,-1.448,1.417)
	swing = (swing+movement*.00029).limit_length(.05)

func target() -> String:
	ray.force_raycast_update()
	if ray.is_colliding():
		return ray.get_collider().get_meta("action","")
	return ""

func _physics_process(delta: float) -> void:
	if locked or hidden_in:
		return
	var axis := Input.get_vector("left","right","forward","back")
	crouching = Input.is_action_pressed("crouch")
	if stamina>24: exhausted = false
	running = not crouching and not exhausted and Input.is_action_pressed("run") and axis.length()>.1
	stamina = clampf(stamina+delta*(-21 if running else 12),0,100)
	if stamina<=0: exhausted = true
	var speed := 1.04 if crouching else (4.2 if running else 2.3)
	var desired := transform.basis*Vector3(axis.x,0,axis.y)*speed
	if flashlight.visible:
		charge = maxf(0., charge-delta*100./240.)
		flashlight.visible = charge>0.
		flashlight.light_energy = 2.25*(.21 if charge<15 and sin(sway*37.)>.65 and cos(sway*9.)>0. else 1.)
	velocity.x = move_toward(velocity.x,desired.x,delta*13.)
	velocity.z = move_toward(velocity.z,desired.z,delta*13.)
	velocity.y = -0.25 if is_on_floor() else velocity.y-15.*delta
	move_and_slide()
	var length_moved := get_position_delta().length() if is_on_floor() else 0.
	walk_amount = lerpf(walk_amount,minf(length_moved/(2.09*delta),1.),minf(delta*12.,1.))
	noise = (11. if running else (.35 if crouching else (5. if position.y < -7 else 2.4))) if length_moved>.003 else 0.
	step_distance += length_moved
	stride += length_moved*4.64
	if step_distance>.675:
		step_distance -= .675
		step.emit()
	pose(delta)

func pose(delta: float) -> void:
	eye = move_toward(eye,1.02 if crouching else 1.55,delta*2.65)
	sway += delta
	swing = swing.lerp(Vector2.ZERO,minf(delta*7.,1.))
	camera.position.y = eye + .018*sin(stride*2.)*walk_amount + .002*sin(sway*2.)
	var offset := Vector3(.281,-.206,-.145)
	offset.x += sin(stride)*.015*walk_amount+swing.x*.24
	offset.y += .006*sin(sway*2.)+.013*walk_amount*cos(stride*2.)-swing.y*.25
	torch.position = offset*.35
	flashlight.rotation = Vector3(.012*sin(sway*1.8)+.016*walk_amount*cos(stride*2.)+swing.y,.027+.014*sin(sway)+swing.x,0)


func hide_inside(cabinet: Node3D) -> void:
	hidden_in = cabinet
	outside = global_transform
	velocity = Vector3.ZERO
	noise = 0.
	flashlight.visible = false
	torch.hide()
	# The louvres have a clear sightline through x=.27, y=1.35.
	global_position = cabinet.to_global(Vector3(.27,0,.18))
	rotation.y = cabinet.rotation.y+PI
	camera.rotation = Vector3.ZERO
	camera.position.y = 1.35
	set_doors(false)

func leave() -> void:
	set_doors(true)
	global_transform = outside
	hidden_in = null
	torch.show()
	camera.rotation = Vector3.ZERO
	pose(0.)

func set_doors(open: bool) -> void:
	for side in [-1,1]:
		var d := hidden_in.find_child("Door_L" if side<0 else "Door_R",true,false)
		create_tween().tween_property(d,"rotation:y",side*.38 if open else 0.,.46)

func face(point: Vector3) -> void:
	var dir := (point-camera.global_position).normalized()
	rotation.y = atan2(-dir.x,-dir.z)
	camera.rotation = Vector3(asin(dir.y),0,0)
