extends RefCounted
## Local navigation raster from the same static solids used by the player.
## The two underground wings and service passage have genuine gaps between them.
const STEP := .32
var grid := AStarGrid2D.new()
var level
var player
var sound
var water: Node3D
var child: Node3D
var wet: AudioStreamPlayer3D
var rustle: AudioStreamPlayer3D
var voice: AudioStreamPlayer3D
var state := "PATROL"
var paper := "LURK"
var timer := 0.
var exposure := 0.
var cooldown := 0.
var waypoint := 1
var sound_at := Vector3.ZERO
var grace := 3.
var clock := 0.
var stride := 0.
var scrape := 0.
var enabled := true
var phase := 0
var panic := 0.
var path := PackedVector2Array()
var recalc := 0.
var chain_time := 0.
var facing := Vector3.LEFT

func setup(l, p, s) -> void:
	level = l
	player = p
	sound = s
	water = level.model("monster_water_ghost",level.waypoints[0])
	child = level.model("monster_paper_child",level.lurks[0])
	wet = sound.positional(water,"ghost_wet_step",-6.)
	voice = sound.positional(water,"ghost_opera",-13.)
	rustle = sound.positional(child,"paper_rustle",-3.)
	if AudioServer.get_driver_name()!="Dummy": voice.play()
	reset()

func reset() -> void:
	water.position = level.waypoints[0]
	child.position = level.lurks[0]
	child.show()
	facing = Vector3.LEFT if level.chapter==2 else Vector3.BACK
	waypoint = 1
	set_state("PATROL")
	exposure = 0.
	cooldown = 0.
	paper = "LURK"
	grace = 4.
	panic = 0.

func bake() -> void:
	grid.region = Rect2i(-19,-26,55,44) if level.chapter==2 else Rect2i(-31,11,44,89)
	grid.cell_size = Vector2.ONE*STEP
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	var q := PhysicsShapeQueryParameters3D.new()
	var shape := SphereShape3D.new()
	shape.radius = .235
	q.shape = shape
	q.collision_mask = 1
	var space: PhysicsDirectSpaceState3D = level.get_world_3d().direct_space_state
	for x in range(grid.region.position.x,grid.region.end.x):
		for z in range(grid.region.position.y,grid.region.end.y):
			var pos := ground(Vector2(x,z)*STEP)
			q.transform = Transform3D(Basis.IDENTITY,pos+Vector3.UP*.77)
			var no_floor := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos+Vector3.UP*.36,pos-Vector3.UP*.37,1)).is_empty()
			grid.set_point_solid(Vector2i(x,z),no_floor or not space.intersect_shape(q,1).is_empty())

func ground(p: Vector2) -> Vector3:
	var v := Vector3(p.x,0,p.y)
	v.y = level.floor_y(v)
	return v

func cell(p: Vector3) -> Vector2i:
	var id := Vector2i(roundi(p.x/STEP),roundi(p.z/STEP))
	for radius in 4:
		for x in range(-radius,radius+1):
			for z in range(-radius,radius+1):
				var c := id+Vector2i(x,z)
				if grid.is_in_boundsv(c) and not grid.is_point_solid(c): return c
	return Vector2i(999,999)

func clear(a: Vector3,b: Vector3) -> bool:
	return level.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1)).is_empty()

func set_state(next: String) -> void:
	state = next
	timer = 0.
	recalc = 0.

func lure(at: Vector3, radius := 18.) -> void:
	if state in ["CHASE","STUNNED"] or water.position.distance_to(at)>radius: return
	sound_at = at
	set_state("SEARCH")

func banish() -> void:
	paper = "BANISHED"
	child.hide()
	exposure = 0.
	cooldown = 11. if phase>0 else 18.
	sound.fx("paper_rustle",-4.,.6)

func repel() -> bool:
	var hit := false
	if water.position.distance_to(player.position)<=4.5:
		set_state("STUNNED")
		hit = true
	if child.visible and child.position.distance_to(player.position)<=5.:
		banish()
		hit = true
	return hit

func lit(point: Vector3) -> bool:
	var eye: Vector3 = player.camera.global_position
	return player.flashlight.visible and eye.distance_to(point)<=8.5 and -player.camera.global_basis.z.dot(eye.direction_to(point))>.97 and clear(eye,point)

func move_water(goal: Vector3, speed: float, delta: float) -> void:
	recalc -= delta
	if recalc<=0:
		recalc = .35
		var start := cell(water.position)
		var end := cell(goal)
		path.clear()
		if grid.is_in_boundsv(start) and grid.is_in_boundsv(end):
			path = grid.get_point_path(start,end,true)
			if path.size()>1: path.remove_at(0)
	if path.is_empty(): return
	var target := ground(path[0])
	if water.position.distance_to(target)<.06:
		path.remove_at(0)
		if path.is_empty(): return
		target = ground(path[0])
	facing = water.position.direction_to(target)
	water.position = water.position.move_toward(target,speed*delta*(1.+.1*phase))
	stride -= speed*delta
	if stride<=0:
		stride = .86
		if AudioServer.get_driver_name()!="Dummy": wet.play()

func water_tick(delta: float, hidden: bool) -> bool:
	var p: Vector3 = player.position
	var dist := water.position.distance_to(p)
	var eye := water.position+Vector3.UP*1.43
	var visible := not hidden and clear(eye,player.camera.global_position)
	var cone := facing.dot(water.position.direction_to(p))>.675
	var seen := visible and (dist<1.55 or ((cone or state=="CHASE") and dist<(10.5 if player.flashlight.visible else 3.5)) or lit(eye))
	chain_time -= delta
	var chain: bool = level.chapter==3 and absf(p.z-12)<.27 and minf(absf(p.x+6.44),absf(p.x-1.06))<.39 and chain_time<=0 and not hidden
	if chain:
		chain_time = 3.
		sound.play(5,-5.,1.31)
	var heard: bool = not hidden and dist<=(11. if chain else player.noise)
	timer += delta
	if hidden and state in ["CHASE","ALERT"]:
		set_state("SEARCH")
		timer = 4.8
	match state:
		"PATROL":
			if seen or heard:
				set_state("ALERT")
				sound_at = p
			else:
				if water.position.distance_to(level.waypoints[waypoint])<.38:
					waypoint = (waypoint+1)%level.waypoints.size()
					recalc = 0.
				move_water(level.waypoints[waypoint],1.35,delta)
		"ALERT":
			if heard or seen: sound_at = p
			facing = water.position.direction_to(sound_at)
			if timer>=1.4: set_state("CHASE" if seen else "SEARCH")
		"CHASE":
			if seen:
				timer = 0.
				sound_at = p
				if dist<1.06: return true
			elif timer>3.5: set_state("SEARCH")
			move_water(sound_at,3.15,delta)
		"SEARCH":
			if seen: set_state("CHASE")
			elif timer>6.5: set_state("PATROL")
			elif water.position.distance_to(sound_at)>.4: move_water(sound_at,1.7,delta)
			else: facing = facing.rotated(Vector3.UP,delta*sin(timer*3.)*2.)
		"STUNNED":
			if timer>=4.5: set_state("PATROL")
	return false

func child_tick(delta: float, hidden: bool) -> bool:
	if paper=="BANISHED":
		cooldown -= delta
		if cooldown<=0:
			var best: Vector3 = level.lurks[0]
			for loc in level.lurks:
				if loc.distance_to(player.position)>best.distance_to(player.position): best = loc
			child.position = best
			child.show()
			paper = "LURK"
		return false
	var dir: Vector3 = player.position-child.position
	var head := child.position+Vector3.UP*.83
	var active := not hidden and dir.length()<10. and clear(head,player.camera.global_position)
	if active: child.rotation.y = atan2(dir.x,dir.z)
	if active and lit(head):
		paper = "STUNNED"
		exposure += delta
		if exposure>=1.2:
			banish()
			sound.fx("talisman_banish",-12.)
		return false
	exposure = maxf(0.,exposure-delta*.6)
	if active and player.global_basis.z.dot(dir.normalized())<-.26:
		paper = "STALK"
		scrape -= delta
		if scrape<=0:
			scrape = .49
			if AudioServer.get_driver_name()!="Dummy": rustle.play()
		if dir.length()<.96: return true
		var next: Vector3 = child.position.move_toward(player.position,delta*(2.65 if dir.length()>6. else 1.95))
		if clear(child.position+Vector3.UP*.41,next+dir.normalized()*.22+Vector3.UP*.41):
			next.y = level.floor_y(next)
			child.position = next
	else: paper = "LURK"
	return false

func animate(delta: float) -> void:
	var w := clock*(9. if state=="CHASE" else 3.3)
	water.rotation.y = lerp_angle(water.rotation.y,atan2(facing.x,facing.z),minf(1.,delta*7.))
	water.find_child("Torso",true,false).position.y = 1.065+.037*sin(w)
	water.find_child("Head",true,false).rotation.z = .09*sin(w)+(.43 if state in ["ALERT","STUNNED"] else -.08)
	water.find_child("Skirt",true,false).rotation.y = .14*cos(w)
	var pose := sin(floor(clock*4.)*2.) if paper=="STALK" else .15
	child.find_child("Head",true,false).rotation.z = .33+(.23*sin(clock*68.) if paper=="STUNNED" else .2*pose)
	for side in ["L","R"]:
		var sign_f := 1. if side=="L" else -1.
		water.find_child("Arm_"+side,true,false).rotation.x = .23*sin(w)*sign_f-(.68 if state=="CHASE" else .1)
		water.find_child("Sleeve_"+side,true,false).rotation.z = .21*cos(w-.7)*sign_f
		child.find_child("Arm_"+side,true,false).rotation.x = sign_f*.44*pose
		child.find_child("Leg_"+side,true,false).rotation.x = -sign_f*.33*pose

func tick(delta: float) -> String:
	if not enabled: return ""
	if grid.is_dirty() or grid.region.size.x<=1: bake()
	clock += delta
	animate(delta)
	grace = maxf(grace-delta,0.)
	var hidden: bool = player.hidden_in!=null or grace>0.
	var distance := water.position.distance_to(player.position)
	if child.visible: distance = minf(distance,child.position.distance_to(player.position)*1.42)
	panic = move_toward(panic,0. if hidden else clampf(1.-distance/14.,0.,1.),delta*1.9)
	if water_tick(delta,hidden): return "water"
	if child_tick(delta,hidden): return "child"
	return ""
