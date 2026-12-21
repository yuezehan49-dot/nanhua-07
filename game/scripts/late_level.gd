extends "res://scripts/level.gd"

const BLUE := Color("6fcaff")
const VERMILION := Color("ff4422")

func _ready() -> void:
	setup()
	paint("wick","ffbc54",.46,0,6.)
	paint("moon","83e5ff",.4,0,4.)
	paint("silk","ccc5ac")
	paint("coal","272321")
	paint("signal","ff3814",.4,0,3.)
	if chapter==2: opera_house()
	else: underground()

func _process(delta: float) -> void:
	if paused: return
	clock += delta
	fluctuate(delta)
	if chapter==2:
		props.altar.find_child("curtain_white",true,false).rotation.x = .028*sin(clock*1.9)
		props.led.visible = sin(clock*7.)>0
		props.dial.visible = powered
	else:
		props.pool.position.y = -9.988+.004*sin(clock*2.)

func fixture(id: String, resource: String, at: Vector3, yaw: float, size: Vector3) -> Node3D:
	var obj := model(resource,at,yaw)
	props[id] = obj
	# Retain imported physics geometry, add generous ray-only interaction hulls.
	for body in obj.find_children("*","StaticBody3D",true,false):
		body.set_meta("action",id)
	solid(Vector3.UP*size.y*.5,size,id,obj,2)
	return obj

func wardrobe(at: Vector3, yaw: float) -> void:
	var id := "hide"+str(cabinets.size())
	var cab := fixture(id,"hiding_wardrobe",at,yaw,Vector3(1.25,2.06,.82))
	cabinets[id] = cab
	solid(Vector3(0,1,0),Vector3(1.2,2,.69),id,cab)
	cab.find_child("Door_L",true,false).rotation.y = -.38
	cab.find_child("Door_R",true,false).rotation.y = .38
	lettering("藏",Vector3(0,2.2,0),.1,0,"e8ce94",cab)

func takeable(id: String, at: Vector3, yaw := 0.) -> Node3D:
	var obj := group(id,at,yaw)
	pickup[id] = obj
	if id.begins_with("cell"):
		model("battery_pickup",Vector3.ZERO,0,obj).scale = Vector3.ONE*1.75
	elif id.begins_with("fuse"):
		tube(Vector3(-.095,.03,0),Vector3(.095,.03,0),.028,"silk",obj)
		for s in [-1,1]:
			tube(Vector3(s*.061,.03,0),Vector3(s*.098,.03,0),.031,"brass",obj)
	elif id=="hammer":
		tube(Vector3(-.28,.05,0),Vector3(.21,.05,0),.026,"wood",obj)
		tube(Vector3(.19,.05,-.065),Vector3(.19,.05,.065),.058,"brass",obj)
	else:
		box(Vector3(0,.13,0),Vector3(.14,.26,.049),"lacquer",obj)
		lettering("念\n安",Vector3(0,.13,.026),.068,0,"ffdb9b",obj)
	solid(Vector3(0,.1,0),Vector3(.42,.35,.4),id,obj,2)
	var hint := lettering("◇",Vector3(0,.35,0),.086,0,"ffcb74",obj)
	hint.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	hint.shaded = false
	return obj

func candle(at: Vector3, power: float, color := WARM, wax := "silk") -> void:
	tube(at,at+Vector3.UP*.235,.031,wax)
	var flame := tube(at+Vector3.UP*.235,at+Vector3.UP*.296,.013,"wick")
	var l := lamp(at+Vector3.UP*.32,color,power,2.7)
	l.set_meta("base",power)
	l.set_meta("fire",flame)
	candles.append(l)

func plaque(at: Vector3, yaw: float, copy: String, id := "") -> Node3D:
	var board := group("Plaque",at,yaw)
	box(Vector3.ZERO,Vector3(.71,.3,.05),"brass",board)
	box(Vector3(0,0,.024),Vector3(.675,.265,.02),"enamel",board)
	lettering(copy,Vector3(0,0,.036),.1,0,"ffdfa7",board)
	if id: solid(Vector3.ZERO,Vector3(.76,.55,.16),id,board,2)
	return board

func opera_house() -> void:
	spawn = Vector3(-4.96,.02,1.34)
	facing = Vector3(-3.35,1.31,.2)
	slab(-6,11.4,0,2.2,3)
	wall(true,-6,0,2.2,3)
	wall(true,11.4,0,2.2,3)
	wall(false,0,-6,-5.85,3)
	wall(false,0,-4.3,5.85,3)
	wall(false,0,5.85,6.95,3,2.19)
	wall(false,0,6.95,11.4,3)
	wall(false,2.2,-6,-5.5,3)
	wall(false,2.2,-4.5,8.2,1.02)
	wall(false,2.2,-4.5,8.2,3,2.57)
	window_grid(Vector3(1.8,1.79,2.2),12.62,1.55,180,true)
	facade(Vector3(1.6,0,8.3),180)
	rain(Vector3(1.7,6,4.7),6.29,2.34,5200)
	for x in [-3.9,.3,4.5,7.6]:
		box(Vector3(x,1.79,2.18),Vector3(.2,1.59,.21),"slate")
		lamp(Vector3(x,1.86,2.01),COLD,1.48,4.36)
	for x in [-2.,3.,8.]:
		pendant(Vector3(x,3,1.05),2.6)
		box(Vector3(x,2.89,1.1),Vector3(.21,.21,2.2),"slate")
		tube(Vector3(x-.6,0,.13),Vector3(x-.6,3,.13),.053,"iron")
	for h in [2.57,2.74]:
		tube(Vector3(-6,h,.19),Vector3(11.4,h,.19),.035,"rust")
	make_lin(Vector3(-3.4,0,.41),-24)
	model("security_door",Vector3(1.85,0,.055))
	plaque(Vector3(10.8,1.81,.064),0,"配电间")
	plaque(Vector3(-5.93,1.73,1.18),90,"井    下")
	# Open service passage around the backs of the flats.
	slab(-5.85,-4.3,-6.6,0,2.6,"slate")
	slab(-5.85,10.6,-8.2,-6.6,2.6,"slate")
	wall(true,-5.85,-8.2,0,2.6,0,"brick")
	wall(true,-4.3,-6.6,0,2.6,0,"brick")
	wall(false,-8.2,-5.85,10.6,2.6,0,"brick")
	wall(false,-6.6,-4.3,8.24,3,0,"brick")
	wall(false,-6.6,9.46,10.6,3,0,"brick")
	wall(true,10.6,-8.2,0,3)
	for x in [-5,-1,3,7,10]:
		lamp(Vector3(x,1.9,-7.4),COLD,1.7,4.25)
		box(Vector3(x,2.45,-7.4),Vector3(.18,.22,1.6),"timber")
	lamp(Vector3(-5,1.95,-3.3),COLD,1.8,4.6)
	plaque(Vector3(-5,1.52,-8.13),0,"灵堂  →")
	plaque(Vector3(8.82,1.53,-8.13),0,"←  井梯")
	plaque(Vector3(-5,2.42,0),0,"传物道")
	descent(-5,2.2,5.7,1.35)
	wall(false,5.7,-5.5,-4.5,2.1,-1.4,"brick")
	ladder(Vector3(-5,-1.35,5.48),180,"shaft")
	lamp(Vector3(-5,.47,4.91),VERMILION,1.72,3.3)
	for i in 7:
		tube(Vector3(-5.44+i*.145,-1.34,5.42),Vector3(-5.44+i*.145,1.12,5.42),.017,"iron")
	lettering("井 下 铜 锁",Vector3(-5,.42,5.35),.092,180)
	neighbor = group("OperaDoor",Vector3(6.4,0,0))
	block(Vector3(0,1.09,0),Vector3(1.1,2.18,.1),"wood","keydoor",neighbor)
	for h in [.52,1.58]:
		box(Vector3(0,h,0),Vector3(.89,.87,.132),"timber",neighbor)
		box(Vector3(0,h,0),Vector3(.76,.7,.154),"wood",neighbor)
	plaque(Vector3(0,1.73,.09),0,"403").reparent(neighbor,false)
	tube(Vector3(.38,.92,-.16),Vector3(.38,.92,.16),.049,"brass",neighbor)
	for x in [5.83,6.97]:
		box(Vector3(x,1.13,0),Vector3(.09,2.26,.24),"timber")
		model("talisman_item",Vector3(x,1.56,.125))
	lettering("四 零 三",Vector3(6.4,2.43,.064),.14)
	slab(5,10.6,-6.6,0,3,"wood")
	wall(true,5,-6.6,0,3)
	for z in [-6.46,-4.1,-1.1]:
		box(Vector3(7.8,2.9,z),Vector3(5.6,.21,.21),"timber")
	pendant(Vector3(7.72,3,-2.25),1.72)
	wardrobe(Vector3(10.14,0,-1.67),-90)
	wardrobe(Vector3(.14,0,.43),0)
	var a := fixture("altar","opera_altar_403",Vector3(7.85,0,-4.46),0,Vector3(1.86,2.29,.86))
	a.find_child("tablet_pivot",true,false).rotation.z = .19
	for side in [-1,1]:
		var x: float = 7.85+side*1.13
		block(Vector3(x,.38,-4.37),Vector3(.37,.76,.44),"timber")
		candle(Vector3(x,.77,-4.37),.92)
		var banner := group("Mourning",Vector3(7.85+side*2.27,2.8,-4.92))
		box(Vector3(0,-1.05,0),Vector3(.32,2.1,.022),"silk",banner)
		lettering("一\n曲\n未\n终\n人\n已\n散" if side<0 else "三\n更\n借\n火\n照\n归\n魂",Vector3(0,-1.05,.017),.187,0,"39271c",banner)
	for i in 13:
		var x := 5.46+i*.37
		tube(Vector3(x,2.78,-4.84),Vector3(x,2.52-.17*sin(i),-4.84),.006,"thread")
		box(Vector3(x,2.46-.17*sin(i),-4.84),Vector3(.067,.19,.008),"paper").rotation.z = .2*sin(i)
	lamp(Vector3(7.73,1.43,-3.52),Color("ff9346"),1.15,3.5)
	lamp(Vector3(8.63,2.07,-5.53),COLD,2.44,4.3)
	lamp(Vector3(9.59,1.69,-2.81),COLD,1.1,3.5)
	block(Vector3(5.91,.4,-5.61),Vector3(1.55,.8,.61),"timber")
	fixture("radio","vintage_radio",Vector3(5.92,.81,-5.51),8,Vector3(.48,.35,.31)).scale = Vector3.ONE*1.35
	props.dial = lamp(Vector3(5.97,1.09,-5.25),WARM,.36,1.22)
	candle(Vector3(5.34,.81,-5.6),.5)
	var trunk2 := model("opera_trunk",Vector3(5.57,0,-2.51),90)
	solid(trunk2.position+Vector3.UP*.31,Vector3(.74,.62,1.02),"bill")
	takeable("fuseA",Vector3(5.71,.637,-2.54))
	for z in [-3.25,-1.67]:
		tube(Vector3(5.25,0,z),Vector3(5.25,2.22,z),.039,"wood")
	tube(Vector3(5.25,2.1,-3.25),Vector3(5.25,2.1,-1.67),.039,"wood")
	for i in 14:
		box(Vector3(5.24,1.47,-3.13+.1*i),Vector3(.14,1.25,.11),["lacquer","red","timber","paper"][i%4]).rotation.z = .05*sin(i)
	power_room()
	waypoints = [Vector3(8,0,1.26),Vector3(-1.76,0,1.26),Vector3(9.6,0,1.44),Vector3(3.6,0,1.31)]
	lurks = [Vector3(9.55,0,-4.29),Vector3(6.11,0,-1.18)]
	blackout(true,false)

func power_room() -> void:
	slab(8.2,11.4,2.2,5.2,2.8,"slate")
	wall(false,2.2,8.2,8.65,3)
	wall(false,2.2,9.91,11.4,3)
	wall(false,5.2,8.2,11.4,2.8,0,"brick")
	for x in [8.2,11.4]: wall(true,x,2.2,5.2,2.8,0,"brick")
	pendant(Vector3(9.41,2.8,3.75),2.53)
	lamp(Vector3(10.32,1.89,3.06),COLD,1.12,3.55)
	var f := fixture("panel2","fuse_box",Vector3(11.23,1.02,3.94),-90,Vector3(.73,.88,.38))
	f.find_child("Door",true,false).rotation.y = -1.93
	plaque(Vector3(11.32,2.03,3.94),-90,"总 电 闸")
	for z in [3.8,3.97,4.09]:
		tube(Vector3(11.26,1.6,z),Vector3(11.26,2.8,z),.031,"iron")
	block(Vector3(8.76,.57,4.81),Vector3(.9,1.14,.63),"iron","archive")
	for i in 3:
		box(Vector3(8.76,.22+i*.35,4.48),Vector3(.8,.32,.04),"slate")
		box(Vector3(8.76,.22+i*.35,4.45),Vector3(.28,.071,.04),"brass")
	takeable("fuseB",Vector3(8.74,1.16,4.76))
	block(Vector3(10.63,.41,2.58),Vector3(1.34,.82,.63),"timber")
	takeable("cellA",Vector3(11.,.84,2.69))
	takeable("cellB",Vector3(4.97,1.05,2.04))
	box(Vector3(4.97,1.,2.04),Vector3(.45,.09,.31),"timber")
	var handset := Vector3(10.31,.83,2.61)
	box(handset+Vector3.UP*.115,Vector3(.134,.23,.08),"coal")
	tube(handset+Vector3(.046,.22,0),handset+Vector3(.046,.47,0),.01,"ink")
	for i in 5: box(handset+Vector3(0,.058+i*.017,.042),Vector3(.094,.007,.01),"iron")
	props.led = box(handset+Vector3(0,.2,.042),Vector3(.037,.016,.01),"signal")
	solid(handset+Vector3.UP*.16,Vector3(.51,.54,.48),"sos",self,2)
	tube(Vector3(10,.01,1.94),Vector3(10,.13,1.94),.155,"ink")
	tube(Vector3(10,.022,1.85),Vector3(10,.041,1.85),.148,"ink")
	box(Vector3(10,.082,1.79),Vector3(.056,.041,.018),"brass")
	solid(Vector3(10,.13,1.94),Vector3(.43,.38,.51),"sos",self,2)

func floor_y(point: Vector3) -> float:
	if chapter==2:
		return -clampf((point.z-2.2)/3.5,0.,1.)*1.35 if point.x< -4.5 else 0.
	return -8.5-clampf((point.z-8.5)/11.5,0.,1.)*1.5

func arch(at: Vector3, radius: float, rise: float, width: float) -> void:
	for side in [-1,1]:
		box(at+Vector3(side*radius,rise*.5,0),Vector3(.26,rise,width),"brick")
		box(at+Vector3(side*radius,rise-.05,0),Vector3(.38,.22,width+.09),"slate")
	for i in 17:
		var angle := (i+.5)*PI/17.
		var center := at+Vector3(cos(angle)*radius,rise+sin(angle)*radius,0)
		var stone := box(center,Vector3(.32 if i==8 else .254,PI*radius/17.*.98,width),"slate" if i%3==0 else "brick")
		stone.rotation.z = angle

func chains(at: Vector3, count: int) -> void:
	var link := TorusMesh.new()
	link.inner_radius = .046
	link.outer_radius = .078
	link.rings = 8
	link.ring_segments = 5
	for i in count:
		var ring := mesh(link,at-Vector3.UP*i*.103,"rust")
		ring.rotation = Vector3(PI/2.,i*.96,0)
		ring.scale.z = 1.97

func underground() -> void:
	spawn = Vector3(-3.2,-8.47,5.6)
	facing = Vector3(-4.97,-7.21,8.55)
	environment.fog_density = .026
	environment.ambient_light_energy = .38
	environment.volumetric_fog_density = .029
	environment.fog_light_color = Color("184254")
	tint("basalt","DampBrick","606f72")
	mats.basalt.roughness = .32
	block(Vector3(-3,-8.59,6),Vector3(10,.18,5),"basalt")
	block(Vector3(-3,-5.21,6),Vector3(10,.18,5),"brick")
	wall(false,3.5,-8,2,-5.3,-8.5,"brick")
	wall(false,8.5,-5.5,-.5,-5.3,-8.5,"brick")
	ladder(Vector3(-3.2,-8.5,3.7),0,"return")
	plaque(Vector3(-3,-7.13,8.41),180,"封 存 令","order")
	lettering("铜锤   ←    东龛          西龛    →   木牌",Vector3(-3,-6.65,8.42),.102,180)
	lamp(Vector3(-3,-6.12,6.3),BLUE,4.6,6.5,true)
	for x in [-8,2]: wall(true,x,3.5,20,-5.3,-10,"brick")
	for x in [-5.5,-.5]: wall(true,x,8.5,20,-5.3,-10,"brick")
	for x in [-6.75,.75]:
		var slope := atan(1.5/11.5)
		var floor_at := Vector3(x,-9.33,14.25)
		var length := 11.5/cos(slope)
		var ramp := group("Slope",floor_at)
		ramp.rotation.x = slope
		block(Vector3.ZERO,Vector3(2.5,.16,length),"basalt","",ramp)
		for i in 11:
			var mid := Vector3(x,-8.49-i*.15,8.5+i*1.15)
			arch(mid,1.25,1.68,.32)
			if i%3==1:
				lamp(mid+Vector3.UP*2.16,BLUE if i!=4 else WARM,1.77,4.6)
		box(floor_at+Vector3.UP*3.14,Vector3(2.5,.29,length),"brick").rotation.x = slope
		var left: bool = x<0
		var side := 1 if left else -1
		var base := Vector3(x+.9*side,-9.24,14.25)
		block(base+Vector3.UP*.41,Vector3(.52,.82,1.02),"brick","autopsy" if left else "rule")
		takeable("tablet" if left else "hammer",base+Vector3.UP*.85,-90*side)
		candle(base+Vector3(0,.83,.41),.6)
		plaque(base+Vector3(.24*side,1.55,0),-90*side,"验伤手记" if left else "镇煞古方","autopsy" if left else "rule")
		chains(Vector3(x+.31,-6.36,12),24)
	wardrobe(Vector3(-7.41,-9.06,12.93),90)
	wardrobe(Vector3(1.42,-9.05,12.8),-90)
	liang = model("npc_laoliang",Vector3(1.56,-9.65,17.21),-122)
	liang.rotation.z = -.21
	liang.find_child("Head",true,false).rotation.x = .43
	solid(Vector3(1.45,-8.93,17.24),Vector3(.78,1.69,.7),"wounded")
	lamp(Vector3(.84,-8.28,16.6),WARM,1.,2.51)
	hall()
	waypoints = [Vector3(-6.7,-9.92,19.5),Vector3(-6.7,-8.5,7.19),Vector3(.75,-8.5,7.19),Vector3(.75,-10,21.6),Vector3(.33,-10,29.94),Vector3(-6.82,-10,29.94)]
	lurks = [Vector3(-7.3,-10,24.5),Vector3(1.25,-10,27.3),Vector3(-3,-10,30.4)]

func hall() -> void:
	block(Vector3(-3,-10.1,26),Vector3(14,.2,12),"basalt")
	block(Vector3(-3,-4.65,26),Vector3(14,.3,12),"timber")
	props.pool = box(Vector3(-3,-9.988,26),Vector3(13.99,.01,11.99),"glass")
	var water := ShaderMaterial.new()
	water.shader = preload("res://assets/water.gdshader")
	props.pool.material_override = water
	for x in [-10,4]: wall(true,x,20,32,-4.8,-10,"brick")
	wall(false,32,-10,4,-4.8,-10,"brick")
	for pair in [[-10,-8],[-5.5,-.5],[2,4]]:
		wall(false,20,pair[0],pair[1],-4.8,-10,"brick")
	for z in [21.1,24.,27.98,30.9]:
		box(Vector3(-3,-5.43,z),Vector3(14,.42,.34),"timber")
		for x in [-8.18,2.18]:
			var at := Vector3(x,-10,z)
			tube(at,at+Vector3.UP*4.8,.235,"lacquer")
			solid(at+Vector3.UP*2.4,Vector3(.58,4.8,.58))
			for h in [.08,.27,.46,3.7,4.1]:
				tube(at+Vector3.UP*h,at+Vector3.UP*(h+.12),.31,"brass" if h==.46 else "slate")
			chains(at+Vector3(.51,-.01+4.6,0),17)
			candle(at+Vector3(.51,.05,0),1.26,VERMILION,"red")
	for x in [-6.8,-3.,.8]:
		lamp(Vector3(x,-7.68,21.37),BLUE,3.6,5.65)
	for side in [-1,1]:
		var x: float = -3.+side*3.02
		lamp(Vector3(x,-7.3,28.14),VERMILION,5.3,6.6)
		for z in [25.34,26.71,28.04]:
			var at := Vector3(x,-10,z)
			tube(at,at+Vector3.UP*1.07,.063,"iron")
			tube(at+Vector3.UP*.95,at+Vector3.UP*1.05,.24,"brass")
			for i in 3: candle(at+Vector3((i-1)*.105,1.06,0),.48,VERMILION,"red")
		for n in 3:
			var banner := Vector3(-3.+side*(2.+n*1.36),-6.77,29.65)
			box(banner,Vector3(.56,3.48,.046),"lacquer")
			lettering("镇\n水\n安\n魂" if side>0 else "借\n火\n归\n位",banner-Vector3.BACK*.028,.31,180,"ffc97b")
			chains(banner+Vector3(.32,1.84,0),36)
	for i in 4:
		var y := -9.98+i*.081
		tube(Vector3(-3,y-.08,26),Vector3(-3,y+.084,26),2.16-i*.16,"basalt")
	solid(Vector3(-3,-9.52,26),Vector3(3.12,.96,2.37),"ritual")
	var altar3 := fixture("ritual","underground_shrine",Vector3(-3,-9.66,26),180,Vector3(2.61,2.2,1.48))
	altar3.scale = Vector3.ONE*1.26
	arch(Vector3(-3,-10,28.85),3.04,1.84,.87)
	lamp(Vector3(-3,-7.17,24.35),Color("ff9650"),3.4,5.65,true)
	lamp(Vector3(-3,-6.15,27.37),BLUE,7.6,6.6)
	plaque(Vector3(-3,-6.01,28.32),180,"归    港").scale = Vector3.ONE*2.4
	for i in 3:
		candle(Vector3(-3+(i-1)*.68,-9.65,24.96),.64,WARM,"red")
	wardrobe(Vector3(-9.37,-10,25.74),90)
	wardrobe(Vector3(3.39,-10,29.02),-90)
	# Side alcove behind the chained grille.
	var recess := Vector3(3.33,-10,25.94)
	block(recess+Vector3.UP*.31,Vector3(.91,.62,1.64),"timber","box")
	model("opera_trunk",recess+Vector3.UP*.62,-90)
	solid(recess+Vector3.UP*.96,Vector3(.81,.74,1.06),"box")
	props.chains = group("ChainLock",Vector3(2.8,-10,25.94))
	for i in [-1,0,1]:
		tube(Vector3(0,.15,i*.33),Vector3(0,2.3,i*.33),.023,"rust",props.chains)
	box(Vector3(0,1,0),Vector3(.08,.12,1.03),"brass",props.chains)
	solid(Vector3(0,1,0),Vector3(.16,2,1.14),"box",props.chains,2)
	plaque(Vector3(3.89,-8.25,25.9),-90,"伯远亲笔","box")
	lamp(Vector3(2.39,-8.41,25.76),WARM,2.28,3.95)
