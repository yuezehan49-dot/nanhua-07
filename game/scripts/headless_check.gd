extends SceneTree
## Regression run from the project root. Uses real scenes, camera rays,
## collisions, keyboard actions and UI signals. A failed assertion exits 1.
const Archive = preload("res://scripts/archive.gd")
var totals := {"glb":0,"wav":0,"ttc":0,"png":0}
const Chapter := "res://scenes/Chapter01.tscn"
var ui
var player
var level
var errors: Array[String] = []
var checks := 0
var count := 0

func _initialize() -> void:
	Archive.automated = true
	Archive.path = "user://regression_07.tmp"
	run.call_deferred()

func require(value: bool, what: String) -> void:
	checks += 1
	if not value:
		errors.append(what)
		printerr("FAIL ",what)

func assets(dir: String) -> void:
	for folder in DirAccess.get_directories_at(dir):
		if not folder.begins_with("."):
			assets(dir.path_join(folder))
	for file in DirAccess.get_files_at(dir):
		if file.get_extension() not in ["gd","tscn","glb","ttc","png","wav","tres","gdshader"]: continue
		var path := dir.path_join(file)
		var res := load(path)
		count += 1
		if file.get_extension() in totals: totals[file.get_extension()] += 1
		require(res!=null,path)
		if res is GDScript and path!=get_script().resource_path:
			require(res.can_instantiate(),"GDScript "+path)
		if res is AudioStreamWAV:
			require(res.format==AudioStreamWAV.FORMAT_16_BITS,"PCM "+path)
			if file in ["heartbeat.wav","ghost_opera.wav","radio_static.wav"]:
				require(res.loop_mode==AudioStreamWAV.LOOP_FORWARD,"loop mode "+file)
			if file=="rain_ambience.wav":
				require(res.loop_mode==AudioStreamWAV.LOOP_FORWARD and is_equal_approx(res.get_length(),8.),"rain loop")
		if res is PackedScene and file.ends_with(".glb"):
			var obj: Node = res.instantiate()
			var meshes := obj.find_children("*","MeshInstance3D",true,false)
			require(not meshes.is_empty(),"mesh "+path)
			for m in meshes:
				for i in m.mesh.get_surface_count():
					require(m.get_active_material(i)!=null,"material "+path)
			obj.free()
		if file.get_extension()=="gd":
			var font: Font = load("res://assets/ui_theme.tres").default_font
			var missing := ""
			for c in FileAccess.get_file_as_string(path):
				var cp := c.unicode_at(0)
				if cp >= 0x3000 and not font.has_char(cp) and c not in missing: missing += c
			require(missing.is_empty(),"font in "+file+" "+missing)

func key(code: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	ui._input(event)

func click(text: String, n := 0) -> void:
	for b in ui.modal.find_children("*","Button",true,false):
		if text in b.text and not b.disabled:
			if n>0:
				n -= 1
				continue
			b.pressed.emit()
			return
	require(false,"missing button "+text+" in "+ui.mode)

func bind_scene() -> void:
	ui = current_scene.get_node("Canvas/Interface")
	player = ui.player
	level = ui.level

func aim(point: Vector3, expected: String) -> void:
	var dir: Vector3 = (point-player.camera.global_position).normalized()
	player.rotation.y = atan2(-dir.x,-dir.z)
	player.camera.rotation.x = asin(dir.y)
	var hit: String = player.target()
	require(hit==expected,"ray from %s to %s expected %s got %s"%[player.position,point,expected,hit])
	key(KEY_E)

func place(x: float,z: float) -> void:
	player.position = Vector3(x,.01,z)
	player.velocity = Vector3.ZERO

# Follow a segment in small sweeps, allowing no teleport past a wall.
func sweep(x: float,z: float) -> void:
	var end := Vector3(x,player.position.y,z)
	var start: Vector3 = player.position
	var n := ceili(start.distance_to(end)/.035)
	for i in n:
		if player.move_and_collide((end-start)/n): break
	require(player.position.distance_to(end)<.014,"blocked from %s toward %s at %s"%[start,end,player.position])

func run() -> void:
	create_timer(120.).timeout.connect(func(): printerr("Test timeout"); quit(1))
	assets("res://")
	require(totals=={"glb":29,"wav":20,"ttc":0,"png":12},"resource manifest "+str(totals))
	require(load("res://assets/ui_theme.tres").default_font is SystemFont, "system CJK font")
	for key_name in preload("res://scripts/sound.gd").SAMPLES:
		var folder := "voice" if key_name in ["sos","broadcast","tape"] else "audio"
		require(ResourceLoader.exists("res://assets/"+folder+"/"+key_name+".wav"),key_name)
	print(totals)
	print("Loaded ",count," resources, checked meshes, fonts and PCM.")
	for pair in [["run",KEY_SHIFT],["crouch",KEY_C],["crouch",KEY_CTRL],["forward",KEY_W],["back",KEY_S],["left",KEY_A],["right",KEY_D],["flashlight",KEY_F],["pause",KEY_ESCAPE],["notebook",KEY_TAB],["interact",KEY_E]]:
		var ev := InputEventKey.new()
		ev.physical_keycode = pair[1]
		require(InputMap.event_is_action(ev,pair[0]),"binding "+pair[0])
	var main: String = ProjectSettings.get_setting("application/run/main_scene")
	require(main=="res://scenes/MainMenu.tscn","entry")
	require(change_scene_to_file(main)==OK,"main menu")
	await scene_changed
	current_scene.explain()
	require(current_scene.help.visible,"controls")
	current_scene.explain()
	current_scene.start()
	await scene_changed
	require(current_scene.scene_file_path==Chapter,"chapter")
	bind_scene()
	await playable()
	# Walk up both flights using the real movement controller, then back.
	place(-3.81,-1.42)
	player.rotation.y = 0.
	for action in ["forward","right","back","forward","left","back"]:
		Input.action_press(action)
		for i in (40 if action in ["right","left"] else 100):
			await physics_frame
		Input.action_release(action)
		for i in 12: await physics_frame
		if action=="back":
			if player.position.x > -3.4:
				require(absf(player.position.y-3.1)<.025,"upper landing")
			else: require(absf(player.position.y)<.025,"return from stairs")
	print("Walked both flights of stairs.")
	await first()
	await second()
	await third()
	print("Three chapters completed, testing menu and alternate endings.")
	click("返回主菜单")
	await scene_changed
	require(current_scene.scene_file_path==main,"home")
	current_scene.select()
	require(current_scene.chapters.visible,"chapter selection")
	current_scene.select()
	for branch in ["替身借命","灯花不落","缺证"]:
		var saved := Archive.read()
		require(saved.get("chapter")==3 and saved.flags.has("box"),"checkpoint file")
		saved.flags.erase("publish")
		if branch=="缺证": saved.clues = [14,17,18]
		Archive.save(saved)
		current_scene.restore()
		await scene_changed
		bind_scene()
		await playable()
		require(ui.flags.has("sealed") and not ui.ai.enabled,"loaded chapter 3")
		place3(-3,23.74)
		aim(Vector3(-3,-8.57,26),"ritual")
		key(KEY_2 if branch=="替身借命" else (KEY_3 if branch=="灯花不落" else KEY_1))
		require(ui.ending==("灯花不落" if branch=="缺证" else branch),"ending "+branch)
		print("Ending ",ui.ending)
		click("返回主菜单")
		await scene_changed
	await variants()
	var seed := Archive.fresh(3)
	current_scene.begin(seed)
	await scene_changed
	bind_scene()
	await playable()
	require(level.chapter==3 and ui.items[4]==1 and ui.flags.has("hint"),"chapter select preset")
	ui.ai.grace = 60.
	place3(-3,23.72)
	aim(Vector3(-3,-8.57,26),"ritual")
	click("西置水袖")
	require(not ui.flags.has("placed"),"cannot skip relics")
	key(KEY_ESCAPE)
	ui.save()
	var reloaded := Archive.read()
	require(reloaded.chapter==3 and reloaded.clues.size()==16,"standalone save")
	current_scene.queue_free()
	await process_frame
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Archive.path))
	print("Nanhua-07   ",checks," checks   ",errors.size()," failures")
	quit(0 if errors.is_empty() else 1)

func playable() -> void:
	for i in 130:
		if ui.mode=="": break
		await physics_frame
	require(ui.mode=="","chapter card")
	await physics_frame

func first() -> void:
	place(-1.29,1.07)
	aim(Vector3(-.38,1.23,.66),"lin")
	key(KEY_1)
	require(ui.flags.get("trust")==1 and 10 in ui.clues,"Lin testimony")
	key(KEY_E)
	place(-1.11,5.61)
	aim(Vector3(-.86,1.46,6.86),"liang")
	click("一直在响")
	key(KEY_E)
	key(KEY_1)
	require(ui.flags.has("warned") and 9 in ui.clues and ui.items[1]==1,"guard dialogue/gift")
	key(KEY_E)
	place(-1.47,2.62)
	player.rotation.y = -1.33
	player.camera.rotation.x = -.159
	await physics_frame
	await physics_frame
	require(level.models.size()>=19 and player.torch!=null,"all 18 props on stage")
	require(player.target()=="door","spawn view")
	key(KEY_F)
	require(player.flashlight.visible,"flashlight")
	key(KEY_ESCAPE)
	require(ui.mode=="pause" and player.locked,"pause")
	key(KEY_ESCAPE)
	key(KEY_TAB)
	require(ui.mode=="journal","journal")
	key(KEY_TAB)
	key(KEY_E)
	require(level.door_open,"door opened")
	await create_timer(1.04).timeout
	place(-1.36,2.32)
	sweep(1.40,2.32)
	sweep(1.40,1.54)
	aim(Vector3(1.55,.82,.55),"shrine")
	require(ui.mode=="clue" and 1 in ui.clues,"CLUE-01")
	click("整理供桌")
	click("轻推")
	require(ui.solved.is_empty(),"wedge without rice inspection")
	key(KEY_ESCAPE)
	sweep(1.40,3.84)
	sweep(4.,3.84)
	aim(Vector3(4.85,.55,3.55),"rice")
	click("查看米缸")
	click("舀空")
	click("放下")
	sweep(1.40,3.84)
	sweep(1.40,1.54)
	aim(Vector3(1.55,.82,.55),"shrine")
	click("白祭纸")
	click("红喜纸")
	click("轻推")
	require(ui.solved.is_empty() and "缸底" in ui.feedback.text,"empty jar")
	key(KEY_ESCAPE)
	place(4.,3.82)
	aim(Vector3(4.85,.45,3.55),"rice")
	click("留底")
	click("放下")
	place(1.40,1.54)
	aim(Vector3(1.55,.82,.55),"shrine")
	click("清水碗")
	click("轻推")
	require(ui.solved.is_empty(),"wrong offerings")
	click("清水碗")
	click("轻推")
	await create_timer(.94).timeout
	require(1 in ui.solved and is_equal_approx(level.part(level.altar,"SecretSlot").position.z,.32),"PUZZLE-01")
	aim(Vector3(1.5,.12,.81),"note")
	require(7 in ui.clues,"CLUE-07")
	key(KEY_E)
	sweep(1.4,1.252)
	sweep(4.05,1.252)
	sweep(4.05,-1.37)
	aim(Vector3(3.15,.78,-2.85),"ledger")
	require(3 in ui.clues,"CLUE-03")
	key(KEY_E)
	place(3.57,-1.35)
	aim(Vector3(4.90,1.35,-1.60),"mirror")
	click("微调镜面")
	click("偏 2 度")
	click("离开镜前")
	aim(Vector3(4.73,.4,-1.6),"trunk")
	click("＋")
	click("试开")
	require(ui.code==[0,0,0,0] and 2 not in ui.solved,"lock reset")
	key(KEY_ESCAPE)
	aim(Vector3(4.90,1.35,-1.60),"mirror")
	click("偏 3 度")
	click("离开镜前")
	require(level.playbill.visible,"playbill")
	aim(Vector3(4.73,.4,-1.6),"trunk")
	click("＋")
	click("＋",1)
	click("－",3)
	click("－",3)
	click("试开")
	await create_timer(1.).timeout
	require(2 in ui.solved and level.part(level.trunk,"Lid").rotation.x < -1.3 and is_equal_approx(level.mirror.rotation_degrees.y,3.),"PUZZLE-02")
	aim(Vector3(4.95,.45,-1.6),"score")
	key(KEY_E)
	sweep(4.05,-1.38)
	sweep(4.05,1.252)
	sweep(1.41,1.252)
	sweep(1.41,2.3)
	sweep(-1.1,2.3)
	sweep(-1.1,5.6)
	aim(Vector3(0,1.71,5.65),"neighbor")
	require(ui.mode=="extra","403")
	key(KEY_ESCAPE)
	sweep(-1.1,-1.48)
	aim(Vector3(-1.8,.79,-2.35),"bell")
	click("轻晃铜铃")
	click("轻晃缠")
	require(3 not in ui.solved,"bell jam")
	key(KEY_ESCAPE)
	sweep(-1.1,.25)
	aim(Vector3(-1.85,1.15,.2),"sketch")
	key(KEY_E)
	sweep(-1.1,-1.48)
	sweep(-1.78,-1.48)
	aim(Vector3(-2.3,1.2,-2.35),"line")
	click("第 3 格")
	click("松 手")
	aim(Vector3(-2.78,1.05,-1.02),"latch")
	click("半扣")
	click("松 手")
	aim(Vector3(-1.8,.79,-2.35),"bell")
	click("轻晃缠")
	await create_timer(1.64).timeout
	require(ui.solved==[1,2,3] and level.gate.position.x<-3.75,"PUZZLE-03")
	sweep(-2.78,-1.48)
	require(ui.clues.size()==10 and ui.items[4]==1 and not level.powered,"chapter 1 clues, power and bell")
	player.rotation.y = PI
	await walk("forward",75)
	require(player.position.y<-.59,"down real staircase "+str(player.position))
	aim(Vector3(-2.78,.05,2.38),"down")
	print("Chapter 1: NPCs, 10 clues, 3 locks, blackout, gate, ladder")
	await scene_changed
	bind_scene()
	await playable()
	require(level.chapter==2 and ui.clues.size()==10,"travel to 2")

func walk(action: String, frames: int) -> void:
	Input.action_press(action)
	for i in frames: await physics_frame
	Input.action_release(action)
	for i in 10: await physics_frame

func place3(x: float,z: float) -> void:
	place(x,z)
	player.position.y += level.floor_y(player.position)

func point_at(id: String) -> void:
	var pos: Vector3 = level.targets[id].global_position
	aim(pos,id)

func check_patrol() -> void:
	var a = ui.ai
	if a.grid.is_dirty() or a.grid.region.size.x<=1: a.bake()
	for i in level.waypoints.size():
		var start: Vector2i = a.cell(level.waypoints[i])
		var end: Vector2i = a.cell(level.waypoints[(i+1)%level.waypoints.size()])
		require(a.grid.is_in_boundsv(start) and a.grid.is_in_boundsv(end) and a.grid.get_point_path(start,end).size()>1,"patrol segment "+str(i)+" in "+str(level.chapter))

func second() -> void:
	check_patrol()
	point_at("lin")
	key(KEY_1)
	key(KEY_E)
	require(ui.items==[1,1,1,0,1] and ui.flags.has("hint"),"Lin key, seal and ritual hint")
	key(KEY_F)
	Input.action_press("run")
	player.rotation.y = -PI/2
	await walk("forward",34)
	Input.action_release("run")
	require(player.stamina<98 and player.charge<100,"running stamina and battery")
	Input.action_press("crouch")
	await walk("forward",20)
	require(player.crouching and player.camera.position.y<1.1,"stealth")
	Input.action_release("crouch")
	key(KEY_2)
	require(ui.items[1]==0 and player.charge==100. and ui.selected==1,"battery")
	await monsters()
	ui.ai.grace = 90.
	place(6.4,1.33)
	player.face(level.targets.keydoor.global_position)
	key(KEY_1)
	await create_timer(.85).timeout
	require(ui.flags.has("open") and ui.items[0]==0,"403 unlocked")
	sweep(6.4,-1.3)
	sweep(7.01,-1.3)
	sweep(7.01,-2.64)
	point_at("bill")
	key(KEY_E)
	point_at("fuseA")
	require(ui.items[3]==1 and 11 in ui.clues,"trunk fuse")
	place(8.85,-5.72)
	sweep(8.85,-7.39)
	sweep(-5.12,-7.39)
	sweep(-5.12,1.36)
	sweep(9.29,1.36)
	sweep(9.29,3.53)
	point_at("archive")
	key(KEY_E)
	point_at("fuseB")
	aim(Vector3(10.3,1.,2.62),"sos")
	key(KEY_E)
	place(10.26,3.77)
	point_at("cellA")
	require(ui.items[1]==1 and ui.items[3]==2,"both fuses, battery")
	player.face(level.targets.panel2.global_position)
	key(KEY_4)
	key(KEY_4)
	require(ui.items[3]==0 and ui.flags.get("installed")==2 and not level.powered,"two circuits")
	key(KEY_E)
	require(level.powered,"restored electricity")
	var money_before := str(ui.items)
	ui.home()
	await scene_changed
	current_scene.restore()
	await scene_changed
	bind_scene()
	await playable()
	ui.ai.grace = 100.
	require(level.powered and ui.flags.has("open") and str(ui.items)==money_before,"restore chapter 2")
	require(not level.pickup.fuseA.visible and not level.targets.fuseB.collision_layer and not level.pickup.cellA.visible,"no duplicate pickups on reload")
	sweep(-4.96,1.36)
	sweep(6.38,1.36)
	sweep(6.38,-1.51)
	place(6.19,-4.54)
	point_at("radio")
	click("锁定")
	require(14 not in ui.clues,"wrong channel")
	ui.scale_slider.value = 983
	key(KEY_D)
	key(KEY_ENTER)
	require(ui.frequency==984 and ui.mode=="audio" and 14 in ui.clues,"98.4 MHz broadcast")
	click("快进")
	click("收好")
	place(7.85,-3.11)
	point_at("altar")
	click("划火柴")
	require(not ui.flags.has("incense"),"reject wrong incense")
	for i in 3: click("空")
	click("断香")
	click("断香")
	click("半截香",1)
	click("扶正")
	click("划火柴")
	require(ui.items[0]==1 and ui.items[2]==2 and ui.flags.has("incense"),"borrow fire")
	require(ui.clues.size()==16,"16 clues "+str(ui.clues))
	place(-5,1.88)
	player.rotation.y = PI
	await walk("forward",73)
	aim(Vector3(-5,.02,5.48),"shaft")
	print("Chapter 2: loop, fuses, 98.4 MHz, incense and key")
	await scene_changed
	bind_scene()
	await playable()
	require(level.chapter==3 and ui.clues.size()==16,"travel to 3")

func monsters() -> void:
	var a = ui.ai
	place(.21,1.59)
	player.flashlight.hide()
	a.reset()
	a.grace = 0.
	var prev: Vector3 = a.water.position
	for i in 26: await physics_frame
	require(a.state=="PATROL" and a.water.position.distance_to(prev)>.32,"patrol walks, lights off")
	Input.action_press("run")
	Input.action_press("right")
	for i in 9: await physics_frame
	Input.action_release("run")
	Input.action_release("right")
	require(a.state=="ALERT","heard running")
	player.flashlight.show()
	for i in 92: await physics_frame
	require(a.state=="CHASE" and a.panic>0.,"strong light chase")
	var bpm: float = ui.sound.tracks.heartbeat.pitch_scale
	var volume: float = ui.sound.tracks.heartbeat.volume_db
	ui.sound.pulse(.99)
	require(ui.sound.tracks.heartbeat.pitch_scale>bpm and ui.sound.tracks.heartbeat.volume_db>volume,"heartbeat scales with danger")
	point_at("hide1")
	await create_timer(.63).timeout
	require(player.hidden_in!=null and not player.flashlight.visible and is_equal_approx(player.camera.position.y,1.35),"wardrobe")
	require(a.state=="SEARCH","lost hidden player")
	require(absf(level.cabinets.hide1.find_child("Door_L",true,false).rotation.y)<.001,"doors closed")
	require(player.camera.global_position.distance_to(level.cabinets.hide1.to_global(Vector3(.27,1.35,.18)))<.005,"camera aligned with louvres")
	await create_timer(2.).timeout
	require(a.state=="PATROL","search to patrol")
	key(KEY_E)
	require(player.hidden_in==null,"leave wardrobe")
	a.water.position = player.position+Vector3.RIGHT*.83
	a.set_state("CHASE")
	var before := str(ui.clues,ui.items)
	for i in 4: await physics_frame
	require(ui.mode=="caught","capture cutscene")
	await create_timer(1.4).timeout
	require(ui.mode=="" and player.position.distance_to(level.spawn)<.11 and str(ui.clues,ui.items)==before,"checkpoint retained")
	place(7.8,-1.4)
	a.child.position = Vector3(7.8,0,-3.74)
	a.grace = 0.
	player.rotation.y = PI
	prev = a.child.position
	for i in 18: await physics_frame
	require(a.paper=="STALK" and a.child.position.distance_to(prev)>.35,"paper stalk")
	player.face(a.child.position+Vector3.UP*.83)
	key(KEY_F)
	for i in 36: await physics_frame
	require(a.paper=="STUNNED" and a.exposure>.4,"paper stunned")
	for i in 48: await physics_frame
	require(a.paper=="BANISHED" and not a.child.visible,"paper banished by beam")
	a.cooldown = .04
	for i in 6: await physics_frame
	require(a.child.visible,"paper respawn")
	a.water.position = Vector3(7.82,0,-2.53)
	key(KEY_3)
	require(a.state=="STUNNED" and a.paper=="BANISHED" and ui.items[2]==0,"seal repels both")
	a.reset()
	key(KEY_5)
	require(a.state=="SEARCH" and a.sound_at.distance_to(player.position)<.1,"bell lure")
	print("AI: patrol, sound alert, chase, search, hide, capture, respawn, paper, seal, lure")

func third() -> void:
	check_patrol()
	ui.ai.grace = 120.
	place3(-3,6.94)
	point_at("order")
	key(KEY_E)
	sweep(-6.75,6.94)
	player.rotation.y = PI
	await walk("forward",170)
	require(player.position.y< -8.96 and player.position.z>12,"west descent "+str(player.position))
	place3(-6.84,14.23)
	point_at("tablet")
	point_at("autopsy")
	key(KEY_E)
	await walk_south()
	sweep(.4,21.91)
	place3(.75,17.94)
	point_at("wounded")
	key(KEY_E)
	player.rotation.y = 0.
	await walk("forward",91)
	require(player.position.y> -9.45,"east ascent")
	place3(.88,14.23)
	point_at("hammer")
	point_at("rule")
	key(KEY_E)
	place3(-3,23.74)
	aim(Vector3(-3,-8.57,26),"ritual")
	click("西置司鼓")
	require(not ui.flags.has("placed"),"wrong seats")
	click("西置水袖")
	key(KEY_3)
	require(ui.flags.has_all(["sealed","placed"]) and ui.items[2]==1,"relics, seal")
	place3(1.68,25.94)
	aim(Vector3(2.8,-9.,25.94),"box")
	click("摇响铜铃")
	key(KEY_TAB)
	require(ui.clues.size()==22 and ui.eligible(),"box and all 22 clues "+str(ui.clues))
	for i in range(1,23): ui.journal(i)
	key(KEY_TAB)
	place3(-3,23.74)
	aim(Vector3(-3,-8.57,26),"ritual")
	key(KEY_1)
	for i in 3:
		key(KEY_5)
		await create_timer(.62).timeout
	require(ui.ending=="潮落归港" and ui.chant==3,"true ending")
	print("Ending ",ui.ending)

func walk_south() -> void:
	player.rotation.y = PI
	await walk("forward",201)
	require(absf(player.position.y+10)<.08 and player.position.z>20,"enter hall "+str(player.position))
	place3(-6.76,21.91)

func variants() -> void:
	for branch in [2,3]:
		current_scene.select()
		for b in current_scene.chapters.find_children("*","Button",true,false):
			if "第一章" in b.text: b.pressed.emit(); break
		await scene_changed
		bind_scene()
		await playable()
		ui.talk("lin1")
		key(KEY_1+branch-1)
		key(KEY_E)
		require(ui.flags.trust==2-branch and ((10 in ui.clues)==(branch==2)),"Lin alternate")
		ui.talk("liang1")
		key(KEY_1+branch-1)
		key(KEY_E)
		key(KEY_1+branch-1)
		key(KEY_E)
		require(ui.items[1]==1 and not ui.flags.has("warned"),"guard alternate")
		ui.talk("lin2")
		key(KEY_1+branch-1)
		key(KEY_E)
		require(ui.items[0]==1 and ui.items[2]==0 and not ui.flags.has("hint"),"key fallback")
		ui.home()
		await scene_changed
