extends "res://scripts/building.gd"

@export var chapter := 1
var powered := true
var flicker := 0.
var neighbor: Node3D
var lin: Node3D
var liang: Node3D
var guard_beam: SpotLight3D
var props := {}
var cabinets := {}
var candles := []
var pickup := {}
var waypoints: Array[Vector3] = []
var lurks: Array[Vector3] = []
var spawn := Vector3(-1.47,.03,2.62)
var facing := Vector3(0,1.31,2.25)
var leaf: Node3D
var altar: Node3D
var plates: Node3D
var jar: Node3D
var mirror: Node3D
var trunk: Node3D
var gate: Node3D
var slider: Node3D
var bell: Node3D
var thread_marker: Node3D
var playbill: Node3D
var table_drawer: Node3D
var hall_light: OmniLight3D
var filament: StandardMaterial3D
var altar_light: OmniLight3D
var chest_light: OmniLight3D
var passage_light: OmniLight3D
var pendulum: Node3D
var clock := 0.
var altar_open := false
var door_open := false
var yard_open := false
var paused := false
var title_shot := false

func _ready() -> void:
	setup()
	corridor()
	if title_shot:
		courtyard()
		drain()
		wall(false,0,0,5.4,3.1)
		return
	make_lin(Vector3(-.38,0,.66),-76)
	liang = model("npc_laoliang",Vector3(-.86,0,6.86),195)
	solid(Vector3(0,.87,0),Vector3(.56,1.74,.43),"liang",liang)
	guard_beam = SpotLight3D.new()
	liang.find_child("flashlight_tip",true,false).add_child(guard_beam)
	guard_beam.rotation.y = PI
	guard_beam.spot_range = 5.
	guard_beam.spot_angle = 19
	guard_beam.light_color = WARM
	guard_beam.light_energy = 1.5
	stairhead()
	apartment()
	study()
	courtyard()
	drain()

func corridor() -> void:
	slab(-2.2,0,-1,7.6,3)
	wall(true,0,-1,1.8,3.1)
	wall(true,0,1.8,2.7,3.1,2.05)
	wall(true,0,2.7,5.2,3.1)
	wall(true,0,5.2,6.1,3,2.05)
	wall(true,0,6.1,7.6,3)
	if title_shot: wall(false,7.6,-2.2,0,3)
	wall(true,-2.2,-1,7.6,1.1)
	wall(true,-2.2,-1,7.6,3,2.4)
	window_grid(Vector3(-2.2,1.75,3.3),8.6,1.3,90,true)
	for z in [-.91,1.1,3.3,5.5,7.51]:
		box(Vector3(-2.2,1.76,z),Vector3(.21,1.48,.18),"slate")
		box(Vector3(-1.1,2.91,z),Vector3(2.2,.17,.18),"slate")
	for z in [2.15,5.9]:
		lamp(Vector3(-1.99,1.86,z),COLD,1.36,3.6)
	# Keep the outer rain curtain beyond the drain roof.
	facade(Vector3(-8,1,3.3),90)
	rain(Vector3(-5.02,5.5,3.4),1.571,4.5,2800)
	for x in [-.12,-.24]:
		tube(Vector3(x,2.79,-.97),Vector3(x,2.79,7.53),.03,"rust")
	for z in [-.45,4.52,7.24]:
		tube(Vector3(-.133,0,z),Vector3(-.133,3,z),.062,"iron")
		for h in [.29,1.85,2.38]:
			tube(Vector3(-.133,h,z),Vector3(-.133,h+.07,z),.079,"rust")
		solid(Vector3(-.115,1.48,z),Vector3(.17,2.96,.14))
	var door := model("security_door",Vector3(0,0,2.25),-90)
	leaf = part(door,"Leaf")
	solid(Vector3(.415,1.015,0),Vector3(.83,2.03,.118),"door",leaf)
	for z in [1.805,2.695]:
		solid(Vector3(0,1.02,z),Vector3(.16,2.04,.06))
	for s in [-1,1]:
		var z: float = 2.25+.62*s
		box(Vector3(-.044,1.21,z),Vector3(.006,1.55,.159),"scroll")
		var words := "平安如意家家乐" if s==1 else "富贵吉祥岁岁春"
		lettering("\n".join(words.split("")),Vector3(-.05,1.21,z),.128,-90,"301811")
	box(Vector3(-.048,2.235,2.25),Vector3(.009,.18,.86),"scroll")
	lettering("出 入 平 安",Vector3(-.056,2.235,2.25),.13,-90,"301811")
	# Separate lockable neighbour, with the clipping under its lower rail.
	neighbor = group("Flat403",Vector3(0,0,5.65),-90)
	block(Vector3(0,1.015,0),Vector3(.9,2.03,.11),"wood","neighbor",neighbor)
	for y in [.5,1.44]:
		box(Vector3(0,y,.058),Vector3(.74,.84,.04),"timber",neighbor)
		box(Vector3(0,y,.086),Vector3(.64,.72,.024),"wood",neighbor)
	box(Vector3(0,1.71,.105),Vector3(.34,.15,.02),"enamel",neighbor)
	lettering("403",Vector3(0,1.71,.118),.113,0,"fff0c9",neighbor)
	tube(Vector3(.33,.93,.07),Vector3(.33,.93,.17),.046,"brass",neighbor)
	box(Vector3(.12,.012,.13),Vector3(.25,.01,.23),"paper",neighbor)
	if title_shot:
		box(Vector3(-1.1,1.75,7.542),Vector3(1.31,.54,.04),"paper")
		box(Vector3(-1.1,1.75,7.512),Vector3(1.28,.51,.04),"enamel")
		lettering("南华里七号",Vector3(-1.1,1.81,7.488),.193,180)
		lettering("榕 城 市   ·   一 九 七 六",Vector3(-1.1,1.622,7.488),.064,180)
	tube(Vector3(-1.85,2.71,.5),Vector3(-1.85,3,.5),.022,"iron")
	hall_light = pendant(Vector3(-1.85,2.75,.5),3.4)
	filament = mats.lit.duplicate()
	part(get_node("corridor_lamp"),"Tungsten").material_override = filament
	pendant(Vector3(-.85,3,6.53),2.3)
	mains.append(lamp(Vector3(-.74,2.06,2.79),WARM,.55,2.45,true))
	# Woven waste basket, bundled newspapers and a rolled-rim tin bin.
	for i in 18:
		var y := .023*i
		tube(Vector3(-1.95,y,3.8),Vector3(-1.95,y+.022,3.8),.168+y*.133,"wood" if i%2 else "timber")
	for i in 9:
		box(Vector3(-1.95,.41+.012*i,3.8),Vector3(.31,.014,.24),"paper").rotation.y = .31*i
	tube(Vector3(-1.94,.01,4.36),Vector3(-1.94,.55,4.36),.207,"iron")
	tube(Vector3(-1.94,.54,4.36),Vector3(-1.94,.575,4.36),.22,"rust")
	tube(Vector3(-1.94,.572,4.36),Vector3(-1.94,.578,4.36),.195,"ink")
	solid(Vector3(-1.95,.285,4.08),Vector3(.45,.57,1.02),"news")
	box(Vector3(-2.006,1.03,.2),Vector3(.26,.47,.74),"wood")
	solid(Vector3(-2.006,1.03,.2),Vector3(.26,.47,.74))
	box(Vector3(-1.854,1.15,.2),Vector3(.012,.36,.268),"paper")
	lettering("门 闩\n—◎—\n留半寸",Vector3(-1.845,1.15,.2),.058,90,"473121")
	solid(Vector3(-1.85,1.15,.2),Vector3(.095,.56,.52),"sketch",self,2)

func apartment() -> void:
	slab(0,5.4,0,4.8,3.1)
	wall(false,0,0,3.6,3.1)
	wall(false,0,3.6,4.5,3.1,2.05)
	wall(false,0,4.5,5.4,3.1)
	wall(false,4.8,0,1.2,3.1)
	wall(false,4.8,1.2,2,3.1,1.1)
	wall(false,4.8,2,5.4,3.1)
	wall(true,5.4,0,1,3.1)
	wall(true,5.4,1,3.62,1.4)
	wall(true,5.4,1,3.62,3.1,2.5)
	wall(true,5.4,3.62,4.8,3.1)
	window_grid(Vector3(5.4,1.95,2.31),2.62,1.1,-90)
	facade(Vector3(10,1,2.3),-90)
	rain(Vector3(7.2,4,2.2),1.32,2.6,1180)
	lamp(Vector3(5.16,2,2.3),COLD,1.78,4.6,true)
	for x in [.65,2.65,4.65]:
		box(Vector3(x,3.01,2.4),Vector3(.156,.185,4.8),"timber")
	pendant(Vector3(2.65,2.92,2.6),.26)
	block(Vector3(1.6,.55,4.8),Vector3(.8,1.1,.12),"wood","panel")
	for y in [.1,.98]:
		box(Vector3(1.6,y,4.725),Vector3(.802,.071,.04),"rust")
	for x in [1.29,1.5,1.71,1.92]:
		box(Vector3(x,.55,4.735),Vector3(.015,1.05,.012),"timber")
	tube(Vector3(1.64,.59,4.736),Vector3(1.64,.59,4.65),.043,"brass")
	altar = model("shrine_altar",Vector3(1.5,0,.4))
	solid(Vector3(1.5,.82,.383),Vector3(1.125,1.64,.64),"shrine")
	plates = model("offering_plates",Vector3(1.5,.82,.456))
	part(plates,"Cakes").position.z = .076
	part(plates,"Water").position.z = .076
	part(plates,"Body").position.z = -.048
	model("incense_burner",Vector3(1.50,.824,.565)).scale = Vector3.ONE*.78
	altar_light = lamp(Vector3(1.51,1.23,.835),Color("ff8331"),.73,2.5)
	jar = model("rice_jar",Vector3(4.85,0,3.55),-90)
	solid(Vector3(4.85,.395,3.55),Vector3(.65,.79,.65),"rice")
	cupboard()
	var table := model("eight_immortal_table",Vector3(2.6,0,2.6))
	table_drawer = part(table,"Drawer")
	solid(Vector3(2.6,.401,2.6),Vector3(1.15,.802,1.15),"table")
	solid(Vector3(2.31,.46,1.855),Vector3(.51,.92,.49))
	model("standing_fan",Vector3(3.65,0,3.36),-122)
	solid(Vector3(3.65,.65,3.36),Vector3(.426,1.3,.425))
	pendulum = part(model("wall_clock",Vector3(2.724,1.795,.05)),"Pendulum")
	solid(Vector3(2.724,1.795,.14),Vector3(.405,.75,.2),"clock",self,2)
	model("crt_tv",Vector3(4.94,0,.54),-49)
	solid(Vector3(4.94,.41,.54),Vector3(.77,.82,.76))
	# The interior door rests against its stop, clear of the 90 cm opening.
	for x in [3.585,4.515]:
		box(Vector3(x,1.035,0),Vector3(.072,2.07,.17),"timber")
	box(Vector3(4.05,2.06,0),Vector3(1,.081,.16),"timber")
	block(Vector3(3.59,1.,.43),Vector3(.072,2.,.87),"wood")
	for y in [.54,1.5]:
		box(Vector3(3.59,y,.434),Vector3(.094,.78,.65),"timber")
		box(Vector3(3.59,y,.434),Vector3(.109,.68,.55),"wood")
	tube(Vector3(3.45,.92,.78),Vector3(3.72,.92,.78),.036,"brass")

func cupboard() -> void:
	block(Vector3(4.31,1.,4.48),Vector3(1.52,2.,.52),"timber")
	for i in 3:
		var x := 3.82+.49*i
		box(Vector3(x,.52,4.20),Vector3(.47,.94,.06),"wood")
		box(Vector3(x,1.52,4.20),Vector3(.47,.87,.06),"wood")
		box(Vector3(x,1.52,4.16),Vector3(.385,.765,.023),"green")
		for y in [1.36,1.64]:
			box(Vector3(x,y,4.136),Vector3(.4,.029,.02),"timber")
		tube(Vector3(x-.17,.84,4.16),Vector3(x-.17,.84,4.11),.019,"brass")
	box(Vector3(4.31,2.01,4.47),Vector3(1.62,.055,.61),"wood")

func study() -> void:
	slab(1.8,5.4,-3.4,0,3)
	wall(true,1.8,-3.4,-2.55,3)
	wall(true,1.8,-2.55,-.74,1.8)
	wall(true,1.8,-2.55,-.74,3,2.5)
	wall(true,1.8,-.74,0,3)
	for i in 8:
		box(Vector3(1.8,1.84+.09*i,-1.645),Vector3(.092,.048,1.81),"wood").rotation.z = -.53
	wall(true,5.4,-3.4,0,3)
	wall(false,-3.4,1.8,2.38,3)
	wall(false,-3.4,2.38,4.34,1.35)
	wall(false,-3.4,2.38,4.34,3,2.53)
	wall(false,-3.4,4.34,5.4,3)
	window_grid(Vector3(3.36,1.94,-3.4),1.96,1.18,0)
	facade(Vector3(3,1,-10),0)
	rain(Vector3(3.,4,-5.3),1.7,1.68,1350)
	lamp(Vector3(3.5,1.88,-3.25),COLD,1.57,3.14)
	model("wooden_desk_chair",Vector3(3.2,0,-2.9))
	solid(Vector3(3.2,.411,-2.9),Vector3(1.35,.822,.67),"ledger")
	solid(Vector3(3.2,.465,-2.29),Vector3(.535,.93,.51))
	mains.append(lamp(Vector3(2.94,1.06,-2.78),WARM,.44,2.58,true))
	mirror = part(model("vanity_mirror",Vector3(5.15,0,-1.60),-90),"Swivel")
	solid(Vector3(5.04,1.23,-1.60),Vector3(.36,.914,.7),"mirror")
	trunk = model("opera_trunk",Vector3(4.73,0,-1.6),-90)
	solid(Vector3(4.754,.314,-1.60),Vector3(.69,.628,1.0),"trunk")
	chest_light = lamp(Vector3(4.62,.76,-1.60),WARM,.12,1.9)
	playbill = group("Playbill",Vector3(5.34,1.57,-2.625),-90)
	box(Vector3.ZERO,Vector3(.49,.826,.014),"paper",playbill)
	lettering("榕城戏班\n\n双 锁 山\n\n起 承 转 合\n月 月 日 日",Vector3(0,0,.01),.078,0,"842313",playbill)
	lettering("双锁山\n月月日日",Vector3(0,.302,.048),.071,0,"ffd488",mirror).shaded = false
	mirror.get_child(-1).name = "Reflection"
	show_bill(false)
	box(Vector3(2.28,1.58,-.051),Vector3(.462,.65,.02),"paper")
	box(Vector3(2.28,1.85,-.067),Vector3(.462,.11,.02),"red")
	lettering("一九九八",Vector3(2.28,1.85,-.083),.076,180)
	lettering("十一月\n15",Vector3(2.28,1.52,-.069),.13,180,"882716")
	for i in 4:
		var y := .22+i*.45
		block(Vector3(2.047,y,-1.52),Vector3(.38,.04,1.14),"timber")
		for k in 18:
			var h := .24+.11*absf(sin(i*10+k))
			box(Vector3(2.051,y+h*.5+.02,-2+.055*k),Vector3(.264,h,.054),["wood","paper","green","red","slate"][(i+k)%5])
	for z in [-2.1,-.94]:
		box(Vector3(2.047,.901,z),Vector3(.38,1.8,.04),"wood")
	solid(Vector3(2.047,.89,-1.52),Vector3(.389,1.78,1.2))

func show_bill(on: bool) -> void:
	playbill.visible = on
	mirror.get_node("Reflection").visible = on


func courtyard() -> void:
	slab(-4.2,0,-5,-1,0,"slate")
	wall(true,-4.2,-5,-1,6.2,0,"brick")
	wall(true,0,-5,-1,6.2,0,"brick")
	wall(false,-5,-4.2,0,6.2,0,"brick")
	wall(false,-1,-4.2,-3.28,6.2,0,"brick")
	wall(false,-1,-3.28,-2.28,6.2,2.07,"brick")
	wall(false,-1,-2.28,-1.55,6.2,0,"brick")
	wall(false,-1,-1.55,-.65,6.2,2.05,"brick")
	wall(false,-1,-.65,0,6.2,0,"brick")
	for x in [-1.57,-.63]:
		box(Vector3(x,1.02,-1),Vector3(.064,2.04,.17),"rust")
	box(Vector3(-1.1,2.037,-1),Vector3(.99,.065,.17),"rust")
	lettering("后 天 井",Vector3(-1.1,2.25,-.949),.119)
	rain(Vector3(-1.36,6.7,-3),1.25,1.89,1140)
	lamp(Vector3(-1.35,3.1,-2.6),COLD,3.6,5.8,true)
	lamp(Vector3(-3.42,3.4,-4.78),WARM,2.35,3.4)
	for h in [1.85,4.87]:
		box(Vector3(-1.26,h,-4.933),Vector3(1.67,1.08,.05),"glass")
		window_grid(Vector3(-1.26,h,-4.886),1.62,1.06,0)
		box(Vector3(-1.28,h+.72,-4.69),Vector3(1.99,.075,.6),"iron").rotation.x = .18
	for x in [-.2,-2.52]:
		tube(Vector3(x,0,-4.78),Vector3(x,6.2,-4.78),.064,"rust")
	var well := model("stone_well",Vector3(-1.8,0,-2.6))
	var pail := part(well,"Pail")
	pail.position = Vector3(.69,0,-.22)
	solid(Vector3(-1.11,.231,-2.82),Vector3(.33,.462,.33),"well")
	solid(Vector3(-1.80,.36,-2.60),Vector3(1.25,.72,1.25),"well")
	bell = model("spirit_bell_rope",Vector3(-1.80,.708,-2.35))
	bell.scale = Vector3.ONE*1.25
	solid(Vector3(-1.80,.867,-2.35),Vector3(.46,.334,.424),"bell",self,2)
	tube(Vector3(-2.306,.46,-2.35),Vector3(-2.306,2.76,-2.35),.009,"thread")
	tube(Vector3(-4.14,2.76,-2.35),Vector3(-.06,2.76,-2.35),.034,"wood")
	for i in range(1,6):
		var h := .786+i*.145
		tube(Vector3(-2.306,h-.015,-2.35),Vector3(-2.306,h+.015,-2.35),.026,"brass")
	thread_marker = box(Vector3(-2.31,.93,-2.351),Vector3(.169,.038,.051),"thread")
	solid(Vector3(-2.299,1.268,-2.35),Vector3(.359,1.07,.38),"line",self,2)
	for i in 17:
		var x := -2.306 + .132*i
		var y := 2.76-.28*sin(PI*i/17.)
		tube(Vector3(x,y,-2.35),Vector3(x+.132,2.76-.28*sin(PI*(i+1)/17.),-2.35),.007,"thread")
		if i%4==1:
			box(Vector3(x,y-.1,-2.35),Vector3(.047,.2,.011),"red").rotation.z = sin(i)*.28
	stairs()

func stairs() -> void:
	# Two 10-step flights, each with a smooth collision ramp below the nosings.
	for flight in 2:
		var x := -3.81+flight*.755
		var dir := -1+flight*2
		var start_z := -1.93 if flight==0 else -4.18
		var start_y := flight*1.55
		for i in 10:
			var z := start_z + dir*.225*(i+.5)
			box(Vector3(x,start_y+.155*(i+1)-.11,z),Vector3(.763,.22,.226),"slate")
			box(Vector3(x,start_y+.155*(i+1),z-dir*.098),Vector3(.76,.012,.03),"iron")
		var rail := model("stair_railing",Vector3(x+.335,start_y+.155,start_z+dir*.79),-dir*90.)
		rail.scale.x = .865
		model("stair_railing",Vector3(x+.335,start_y+.62,start_z+dir*1.464),-dir*90.).scale.x = .865
		var ramp := solid(Vector3(x,start_y+.73,start_z+dir*1.125),Vector3(.76,.15,2.755))
		ramp.rotation.x = -dir*atan(1.55/2.25)
	block(Vector3(-3.44,1.46,-4.59),Vector3(1.52,.18,.82),"slate")
	block(Vector3(-3.054,3.01,-1.465),Vector3(.762,.18,.93),"slate")
	box(Vector3(-3.054,4.11,-1.047),Vector3(.773,2.02,.04),"wood")
	lettering("封 楼",Vector3(-3.054,4.52,-1.072),.117,180)
	solid(Vector3(-3.43,1.65,-3.04),Vector3(.058,3.3,2.25))
	solid(Vector3(-2.686,2.4,-3.455),Vector3(.052,4.8,3.05))
	solid(Vector3(-2.686,3.82,-1.465),Vector3(.052,1.53,.93))
	solid(Vector3(-3.445,3.82,-1.465),Vector3(.052,1.53,.93))
	for x in [-3.446,-2.707]:
		for z in [-1.102,-1.51,-1.923]:
			tube(Vector3(x,3.1,z),Vector3(x,3.95,z),.019,"rust")
		tube(Vector3(x,3.95,-1.),Vector3(x,3.95,-1.926),.038,"wood")

func drain() -> void:
	gate = group("Floodgate",Vector3(-2.78,0,-1.021),180)
	for i in 10:
		tube(Vector3(-.465+i*.103,0,0),Vector3(-.465+i*.103,2.066,0),.018,"rust",gate)
	for h in [.08,1.04,1.99]:
		box(Vector3(0,h,0),Vector3(.988,.115,.077),"iron",gate)
	slider = part(model("iron_latch",Vector3(.16,1.04,.04),0,gate),"Slider")
	slider.position.x += .057
	solid(Vector3(0,1.031,0),Vector3(.994,2.063,.164),"latch",gate)
	descent(-2.78,-1,2.5,1.35)
	passage_light = lamp(Vector3(-2.78,.5,1.45),WARM,.09,3.26,true)
	wall(false,2.5,-3.28,-2.28,2.1,-1.4,"brick")
	ladder(Vector3(-2.78,-1.35,2.38),180,"down")
	lettering("传 物 梯    /    四 零 三",Vector3(-2.78,.71,2.29),.058,180)

func descent(x: float, start: float, end: float, drop: float) -> void:
	var length := end-start
	var slope := atan(drop/length)
	var ramp := solid(Vector3(x,-drop/2.-.08,(start+end)*.5),Vector3(1,.15,length/cos(slope)))
	ramp.rotation.x = slope
	for i in 14:
		var z := lerpf(start,end,(i+.5)/14.)
		box(Vector3(x,-drop*(i+.5)/14.-.09,z),Vector3(1,.18,length/14.),"slate")
	for side in [-1,1]:
		wall(true,x+side*.5,start,end,2.1,-drop-.3,"brick")
		tube(Vector3(x+.44*side,.9,start),Vector3(x+.44*side,.9-drop,end),.032,"rust")
	box(Vector3(x,2.16,(start+end)*.5),Vector3(1,.12,length),"brick")

func ladder(at: Vector3,yaw: float,id: String) -> void:
	var shaft := group("Shaft",at,yaw)
	for side in [-1,1]:
		tube(Vector3(side*.3,0,0),Vector3(side*.3,2.9,0),.034,"iron",shaft)
	for i in 10:
		tube(Vector3(-.3,i*.29,0),Vector3(.3,i*.29,0),.027,"rust",shaft)
	solid(Vector3(0,1,.03),Vector3(.87,2,.18),id,shaft,2)

func make_lin(at: Vector3, yaw: float) -> void:
	lin = model("npc_lin_apo",at,yaw)
	solid(Vector3(0,.78,0),Vector3(.65,1.56,.42),"lin",lin)
	var door_at := Vector3(0,0,.58) if chapter==1 else Vector3(-3.36,0,0)
	var d := group("Flat402",door_at,-90 if chapter==1 else 0)
	box(Vector3(0,1,.065),Vector3(.9,2,.05),"timber",d)
	for h in [.51,1.46]:
		box(Vector3(0,h,.095),Vector3(.76,.84,.045),"wood",d)
		box(Vector3(0,h,.12),Vector3(.66,.72,.022),"timber",d)
	box(Vector3(0,1.76,.14),Vector3(.35,.16,.025),"enamel",d)
	lettering("402",Vector3(0,1.76,.156),.119,0,"efddb3",d)
	lamp(at+Vector3(-.52,1.77,.65),Color("ffc78f"),.67,2.2)
	lamp(at+Vector3(.13,1.4,-.36),Color("ff8840"),.49,1.2)

func stairhead() -> void:
	for x in [-2.2,0]: wall(true,x,7.6,10,3,-1.8,"brick")
	wall(false,10,-2.2,0,3,-1.8,"brick")
	for i in 10:
		box(Vector3(-1.1,-.1-i*.155,7.72+i*.24),Vector3(2.2,.2,.24),"slate")
	model("stair_railing",Vector3(-1.86,-.47,8.4),90)
	solid(Vector3(-1.1,1,7.62),Vector3(2.2,2,.08))
	tube(Vector3(-2.2,.92,7.65),Vector3(0,.92,7.65),.045,"iron")
	lettering("四 层",Vector3(-1.1,1.43,9.93),.35,180)
	lamp(Vector3(-1.1,1.75,8.4),COLD,1.8,3.5)

func blackout(on: bool, flash := true) -> void:
	powered = not on
	flicker = .93 if flash else 0.
	environment.ambient_light_energy = .16 if on else .32

func fluctuate(delta: float) -> void:
	flicker = maxf(0.,flicker-delta)
	var lit := powered if flicker<=0 else int(flicker/.15)%2==1
	for b in bulbs: b.material_override = mats.lit if lit else mats.iron
	for light in mains:
		light.visible = lit
		if light.has_meta("base"):
			var phase := fmod(clock+light.position.x,9.6)
			light.light_energy = light.get_meta("base")*(1.+.036*sin(clock*17.) if phase>.36 else .55+.43*sin(phase*49.))
	if lin:
		lin.find_child("Fan",true,false).rotation.x = .12*sin(clock*3.)
		lin.find_child("Head",true,false).rotation.y = .14*sin(clock*1.5)
	if guard_beam:
		guard_beam.rotation.x = .34+.13*sin(clock)
		guard_beam.rotation.y = PI+.37*sin(clock*1.9)
	for c in candles:
		c.light_energy = c.get_meta("base")*(1.+.096*sin(clock*11.+c.position.x)+.041*sin(clock*29.))

func floor_y(_point: Vector3) -> float:
	return 0.

func fright(eye: Vector3) -> void:
	var ghost := model("monster_water_ghost",Vector3(-1.8,-1.4,-2.6))
	ghost.rotation.y = atan2(eye.x+1.8,eye.z+2.6)
	ghost.find_child("Arm_L",true,false).rotation.x = -.96
	var t := create_tween()
	t.tween_property(ghost,"position:y",-.39,.56).set_trans(Tween.TRANS_SINE)
	t.tween_property(ghost.find_child("Head",true,false),"rotation:z",-.31,.81)
	t.tween_property(ghost,"position:y",-1.96,.28)
	t.tween_callback(ghost.queue_free)

func open_door() -> void:
	door_open = true
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(leaf,"rotation:y",PI/2.,.89)

func slide_slot() -> void:
	altar_open = true
	var t := create_tween()
	t.tween_property(part(altar,"LeftWedge"),"position:x",-.46,.14)
	t.tween_property(part(altar,"SecretSlot"),"position:z",.32,.65)
	t.parallel().tween_property(table_drawer,"position:z",.572,.65)
	lamp(Vector3(1.5,.26,.995),WARM,.28,1.1)
	solid(Vector3(1.5,.155,.81),Vector3(.83,.277,.27),"note")
	solid(Vector3(2.6,.62,3.255),Vector3(.493,.154,.234),"note")
	box(Vector3(2.6,.687,3.219),Vector3(.233,.004,.118),"paper")

func open_trunk() -> void:
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(part(trunk,"Lid"),"rotation:x",-1.38,.89)
	chest_light.light_energy = .85
	targets.trunk.set_meta("action","score")

func open_gate() -> void:
	yard_open = true
	create_tween().set_parallel().set_trans(Tween.TRANS_SINE).tween_property(gate,"position:x",-3.806,1.46)
	create_tween().tween_property(passage_light,"light_energy",1.86,1.47)


func _process(delta: float) -> void:
	if paused:
		return
	clock += delta
	fluctuate(delta)
	var phase := fmod(clock,9.6)
	hall_light.light_energy = 3.4+.095*sin(clock*17.) if phase>0.36 else 1.7+1.54*sin(phase*49.)
	filament.emission_energy_multiplier = hall_light.light_energy
	if title_shot:
		return
	altar_light.light_energy = (.70 if altar_open else .36)+.054*sin(clock*9.)+.03*cos(clock*26.)
	pendulum.rotation.z = .15*sin(clock*PI)

