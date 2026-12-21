extends "res://scripts/investigation.gd"

const Pursuit = preload("res://scripts/pursuit.gd")
const Dialogue = preload("res://scripts/dialogue.gd")
var ai: Pursuit
var options := []
var active_round := ""
var fear := 0.
var scare := 0.
var seal_wait := 0.
var bell_wait := 0.
var auto_time := 0.
var last_save := 0
var frequency := 880
var scale_slider: HSlider
var tuning: Label
var incense := [0,0,0]
var straight := false
var handover := false
var chant := 0
var broadcast_step := 0
var stage_label: Label
var sound_line: Label

func _ready() -> void:
	super()
	var data := Archive.pending
	Archive.pending = {}
	if data.get("chapter")!=chapter: data = Archive.fresh(chapter)
	flags = data.flags.duplicate(true)
	items = data.items.duplicate()
	clues.assign(data.clues)
	solved.assign(data.solved)
	if clues: last_clue = clues.back()
	elapsed = data.get("elapsed",0.)
	chant = data.get("chant",0)
	player.charge = data.charge
	player.position = level.spawn
	player.face(level.facing)
	if chapter==1:
		restore_first(data)
	else:
		ai = Pursuit.new()
		ai.setup(level,player,sound)
		for id in level.pickup:
			if flags.has(id): remove_item(id)
		if chapter==2:
			if flags.has("open"): unlock_403(false)
			if flags.has("power"):
				level.blackout(false,false)
				level.props.panel2.find_child("Lever",true,false).rotation.x = 1.3
			for i in flags.get("installed",0): show_fuse(i)
			if flags.has("incense"): open_drawer()
			frequency = data.get("frequency",880)
			incense = data.get("incense",[0,0,0])
			straight = data.get("straight",false)
		else:
			if flags.has("box"): level.props.chains.position.y += 2.5
			if flags.has("placed"): change_tide()
			if flags.has("sealed"): protect()
	stage_label = words(hud,Rect2(981,635,265,49),"",17,GOLD,HORIZONTAL_ALIGNMENT_RIGHT)
	stage_label.add_theme_constant_override("outline_size",5)
	save()
	card()

func restore_first(data: Dictionary) -> void:
	if data.get("door",false):
		level.door_open = true
		level.leaf.rotation.y = PI/2
	if 1 in solved: level.slide_slot()
	offerings = data.get("offerings",offerings)
	for i in 5:
		level.part(level.plates,["Water","Body","Cakes","Funeral","Wedding"][i]).visible = offerings[i]
	rice = data.get("rice",true)
	level.part(level.jar,"Rice").visible = rice
	angle = data.get("angle",0)
	level.mirror.rotation_degrees.y = angle
	level.show_bill(angle==3)
	knot = data.get("knot",1)
	latch = data.get("latch",2)
	level.thread_marker.position.y = .786+.145*knot
	level.slider.position.x = .057*(latch-2)
	if 2 in solved:
		level.open_trunk()
		level.blackout(true,false)
		player.flashlight.visible = player.charge>0
		sound.fx("ghost_opera",-24)
	if 3 in solved: level.open_gate()
	if flags.has("liang2"): dismiss_guard(false)

func save() -> void:
	if handover or ending!="": return
	var d := {"v":2,"chapter":chapter,"flags":flags,"items":items,"clues":clues,"solved":solved,"charge":player.charge,"chant":chant,
		"door":level.door_open,"offerings":offerings,"rice":rice,"angle":angle,"knot":knot,"latch":latch,
		"frequency":frequency,"incense":incense,"straight":straight}
	var signature := hash(d)
	if signature==last_save: return
	d.elapsed = elapsed
	if Archive.save(d): last_save = signature
	else: say("存档写入失败，请检查磁盘空间。")

func card() -> void:
	set_mode("card")
	modal.color = Color("041013ee")
	words(modal,Rect2(0,276,1280,48),"一 九 九 八    ·    榕 城       "+Archive.TIMES[chapter],18,GOLD,HORIZONTAL_ALIGNMENT_CENTER)
	words(modal,Rect2(0,330,1280,78),Archive.TITLES[chapter],44,IVORY,HORIZONTAL_ALIGNMENT_CENTER)
	rect(modal,Rect2(580,443,120,2),CINNABAR)
	var t := create_tween()
	t.tween_interval(1.05)
	t.tween_property(modal,"modulate:a",0.,.51)
	t.tween_callback(func():
		modal.modulate.a = 1.
		resume()
		say(["","表舅的挂号信只剩一半。先找找 404 门旁的林阿婆和东头的老梁。","暗梯通到四楼了。东头有湿脚步。关灯蹲伏，用衣柜躲开她。","水声太响了。东西两翼各有一件遗物，穿过拱道就是祠堂。"][chapter],6.)
	)

func travel(next: int) -> void:
	handover = true
	Archive.pending = {"v":2,"chapter":next,"flags":flags.duplicate(true),"items":items.duplicate(),"clues":clues.duplicate(),"solved":solved.duplicate(),"charge":player.charge,"elapsed":elapsed}
	set_mode("transition")
	sound.play(2)
	var t := create_tween().set_parallel()
	t.tween_property(player.camera,"position:y",.4,.73)
	t.tween_property(modal,"color",Color("030910"),.74)
	t.chain().tween_callback(func(): get_tree().change_scene_to_file(Archive.scene(next)))

func home() -> void:
	save()
	super()

func resume() -> void:
	if mode in ["talk","reply"]: player.torch.show()
	super()
	options.clear()
	if sound:
		for track in ["radio_static","broadcast","tape","sos"]: sound.tracks[track].stop()
	if is_node_ready(): save()

func objective() -> String:
	if chapter==1: return super()
	if chapter==2:
		if not flags.has("lin2") and not flags.has("incense"): return "在西端 402 门旁询问林阿婆，取钥匙"
		if not flags.has("open") and not flags.has("incense"): return "沿走廊向东，用老钥匙打开 403"
		if not flags.has("fuseA"): return "取 403 西墙戏箱上的保险丝，留意纸响"
		if 13 not in clues: return "到东端配电间，检查对讲机和铁皮柜"
		if not flags.has("fuseB"): return "取配电间铁皮柜上的第二枚保险丝"
		if not flags.has("power"): return "装好左右两枚保险丝，拉闸复电"
		if 14 not in clues: return "回 403 西北角，把收音机调到 98.4 MHz"
		if not flags.has("incense"): return "白幔下借火，按戏箱借火单校正牌位"
		return "沿传物道或走廊回 402 对面，开井下铜锁"
	if not flags.has("tablet"): return "西翼石龛取水袖木牌，搜查验伤手记"
	if not flags.has("hammer"): return "东翼石龛取司鼓铜锤，查看老梁的伤势"
	if not flags.has("placed"): return "到祠堂祭坛前，按方位归还两件遗物"
	if not flags.has("sealed"): return "祭坛前按 3 镇煞，或调查铜盆提前封存"
	if not flags.has("box"): return "检查祠堂东墙铁链，摇铃开启真相木匣"
	if flags.has("publish"): return "面向祭坛按 5 摇铃送魂    %d / 3"%chant
	return "回祭坛，决定账册和家书的去向"

func power_event() -> void:
	scare = .46
	get_tree().create_timer(.99).timeout.connect(knock)
	save()

func knock() -> void:
	sound.fx("door_knock",-6.)
	var t := create_tween()
	for at in [.02,.07,.07,.55]:
		t.tween_interval(at)
		t.tween_property(level.neighbor,"position:x",-.06,.042)
		t.tween_property(level.neighbor,"position:x",0.,.071)

func well_event() -> void:
	fear = 1.
	scare = .35
	save()

func _physics_process(delta: float) -> void:
	if mode=="audio" and broadcast_step==0 and AudioServer.get_driver_name()!="Dummy" and not sound.tracks.broadcast.playing: see_tape(1)
	if mode!="": return
	seal_wait = maxf(0.,seal_wait-delta)
	bell_wait = maxf(0.,bell_wait-delta)
	if ai and ai.enabled:
		var caught := ai.tick(delta)
		if caught!="":
			capture(caught)
			return
		fear = ai.panic
		if flags.has("stay") and chapter==2 and player.position.distance_to(level.lin.position)<2.: fear *= .32
	else: fear = maxf(0.,fear-delta*.42)
	scare = maxf(0.,scare-delta*1.21)
	effect.set_shader_parameter("danger",fear)
	effect.set_shader_parameter("shock",scare)
	sound.pulse(fear)
	stage_label.text = ""
	if player.hidden_in: stage_label.text = "柜内  /  已隐蔽"
	elif ai and ai.enabled:
		if ai.paper=="STUNNED": stage_label.text = "强光定身    %d%%"%int(ai.exposure/1.2*100)
		elif ai.state=="CHASE": stage_label.text = "水鬼追逐   ·   Shift 奔跑"
		elif ai.paper=="STALK": stage_label.text = "身后有纸响   ·   回头照射"
		elif ai.state=="ALERT": stage_label.text = "脚步停了   ·   关灯蹲伏"
		elif player.crouching: stage_label.text = "蹲伏    /    轻声移动"
	if chapter==1 and 2 in solved and not flags.has("knock") and player.position.distance_to(level.neighbor.position)<2.5:
		flags.knock = true
		knock()
		scare = .43
		say("三短一长……门是从外面锁的。")
	auto_time += delta
	if auto_time>2.5:
		auto_time = 0.
		save()

func capture(kind: String) -> void:
	set_mode("caught")
	var attacker := ai.water if kind=="water" else ai.child
	player.face(attacker.position+Vector3.UP*(1.5 if kind=="water" else .83))
	player.flashlight.visible = true
	sound.fx("jumpscare_sting",-1.)
	effect.set_shader_parameter("shock",1.)
	effect.set_shader_parameter("danger",1.)
	modal.color = Color("590b0b35")
	words(modal,Rect2(0,493,1280,77),"潮水没过了头顶    /    回到本章安全点",24,IVORY,HORIZONTAL_ALIGNMENT_CENTER)
	var t := create_tween()
	t.tween_property(player.camera,"fov",48.,.32)
	t.tween_property(modal,"color",Color("050b0d"),.87)
	t.tween_callback(func():
		player.camera.fov = 71
		player.position = level.spawn
		player.velocity = Vector3.ZERO
		player.stamina = 100.
		player.face(level.facing)
		player.flashlight.visible = false
		ai.reset()
		fear = 0.
		scare = 0.
		resume()
		say("又回来了。笔记和随身的东西都还在。")
	)

func shortcut(event: InputEvent) -> bool:
	if event is not InputEventKey or not event.pressed: return false
	var k: int = event.physical_keycode if event.physical_keycode else event.keycode
	if mode=="radio" and k in [KEY_A,KEY_D,KEY_LEFT,KEY_RIGHT]:
		scale_slider.value += -1 if k in [KEY_A,KEY_LEFT] else 1
		return true
	if event.echo: return false
	if mode=="radio" and k==KEY_ENTER:
		listen()
		return true
	if mode=="reply" and k==KEY_E:
		after_reply()
		return true
	if k==KEY_R and mode=="": k = KEY_2
	if k<KEY_1 or k>KEY_5: return false
	var idx := k-KEY_1
	if mode=="" and not player.hidden_in:
		use(idx)
		save()
	elif idx<options.size() and mode in ["talk","choice"]:
		options[idx].call()
	return true

func use(i: int) -> void:
	selected = i
	var target := player.target()
	match i:
		0:
			if target in ["keydoor","shaft"]: interact(target)
			else: say("靠近锁孔，准星对准门锁。")
		1:
			if items[1]<=0: say("没有备用电池。")
			elif player.charge>=99.: say("电量充足。")
			else:
				items[1] -= 1
				player.charge = minf(100,player.charge+65)
				sound.play(4)
				say("换好了，电量还有 %d%%。"%ceili(player.charge))
		2:
			if items[2]<=0: say("朱砂符用完了。")
			elif target=="ritual" and flags.has("placed") and not flags.has("sealed"):
				items[2] -= 1
				flags.sealed = true
				protect()
				sound.fx("talisman_banish")
				say("青火齐了。去东墙夹层看看铁链背后。")
			elif seal_wait>0: say("符灰还没落下。")
			elif ai and ai.enabled and ai.repel():
				items[2] -= 1
				seal_wait = 2.
				sound.fx("talisman_banish")
				scare = .18
				say("符纸烧尽了，得趁现在离开。")
			else: say("四周没有近身的邪祟，留着符吧。")
		3:
			if target=="panel2": fuse()
			else: say("保险丝要装进配电间的总闸箱。")
		4:
			if not items[4]: say("先去天井取回铜铃。")
			elif target=="box": truth()
			elif flags.has("publish") and target=="ritual":
				if bell_wait>0: return
				sound.play(3,-4.,1.+.06*chant)
				bell_wait = .56
				chant += 1
				if chant>=3: finish("潮落归港" if eligible() else "灯花不落")
			elif bell_wait<=0:
				sound.play(3)
				if ai: ai.lure(player.position)
				bell_wait = 3.5
				say("铃声会把她引来。趁现在绕开。")

func record(i: int) -> void:
	if i not in clues:
		clues.append(i)
		last_clue = i

func interact(id: String) -> void:
	if mode!="": return
	if id in level.cabinets:
		sound.fx("wardrobe_door")
		player.hide_inside(level.cabinets[id])
		return
	if id in level.pickup and not flags.has(id):
		flags[id] = true
		if id.begins_with("cell"): items[1] += 1
		if id.begins_with("fuse"): items[3] += 1
		sound.play(4)
		say(Book.LABELS[id]+"。")
		remove_item(id)
		save()
		return
	match id:
		"lin":
			if not flags.has("lin1") and chapter==1: talk("lin1")
			elif not flags.has("lin2") and (chapter==2 or 2 in solved): talk("lin2")
			else: say("阿婆说，别站在水声来的方向。")
		"liang": talk("liang2" if flags.has("liang1") else "liang1")
		"down":
			if 3 in solved: travel(2)
		"keydoor":
			if flags.has("lin2"):
				items[0] = 1 if flags.has("incense") else 0
				unlock_403(true)
			else: say("先去西边 402 找林阿婆拿老钥匙。")
		"shaft":
			if flags.has("incense"):
				items[0] = 0
				travel(3)
			else: say("铜锁锈死了。四零三，借火取匙。")
		"sos":
			inspect(13)
			sound.fx("radio_static",-22)
			sound.fx("sos",-3.)
		"wounded":
			if not flags.has("rescued"): items[1] += 1
			flags.rescued = true
			var p := sheet("extra","东翼石龛     /     取回最后一节干电池","梁德胜",740,350)
			words(p,Rect2(40,144,656,119),"幸亏你提醒我，我攀住了井绳……堂哥骗我说，守楼只是怕老邻居闹事。铜铃能引开她，小周，别让她毁了坛子！" if flags.has("warned") else "老梁已经昏过去了。脉搏很弱，手里还攥着对讲机。他在地上写了两个字，铜铃。",21,IVORY,HORIZONTAL_ALIGNMENT_LEFT,true)
			button(p,Rect2(40,264,660,50),"给他包扎，等救援    E",resume)
		"bill","archive","order","autopsy","rule": inspect({"bill":11,"archive":12,"order":19,"autopsy":20,"rule":22}[id])
		"panel2": fuse()
		"radio": radio()
		"altar": shrine()
		"ritual": ritual()
		"box": truth()
		"return": say("潮水已经漫过上层铁闸，只能继续往前。")
		_: super(id)
	save()

func remove_item(id: String) -> void:
	var node: Node3D = level.pickup[id]
	node.hide()
	level.targets[id].collision_layer = 0

func talk(id: String) -> void:
	active_round = id
	set_mode("talk")
	modal.color = Color("03090919")
	var d: Array = Dialogue.ROUNDS[id]
	var person := level.lin if id.begins_with("lin") else level.liang
	var at := person.position+Vector3.UP*(1.23 if person==level.lin else 1.38)
	player.face(at)
	player.rotation.y -= .32
	player.torch.hide()
	var p := frame(modal,Rect2(657,118,560,486))
	p.modulate.a = .98
	words(p,Rect2(32,21,390,26),"访 谈 记 录     /     "+d[1],16,GOLD)
	words(p,Rect2(30,56,360,47),d[0],34,IVORY)
	stamp(p,Vector2(471,35),"南华\n口述")
	rect(p,Rect2(32,113,492,1),LINE)
	words(p,Rect2(32,136,494,106),d[2],20,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	options.clear()
	for i in 3:
		options.append(answer.bind(i))
		button(p,Rect2(31,246+i*61,498,52),"  %d    %s"%[i+1,d[3][i]],options[i],i==0,17).alignment = HORIZONTAL_ALIGNMENT_LEFT
	words(p,Rect2(32,435,496,30),"数字键  1 — 3   或点击作答                         Esc   离开",15,MIST)

func answer(i: int) -> void:
	var reply: String = Dialogue.ROUNDS[active_round][4][i]
	var result := ""
	flags[active_round] = i+1
	match active_round:
		"lin1":
			flags.trust = 1-i
			if i!=2:
				record(10)
				result = "收录 10   /   冬夜的黑车"
		"lin2":
			if not flags.has("open"): items[0] = 1
			result = "取得 403 老钥匙"
			if i==0 and flags.get("trust",0)>0:
				flags.hint = true
				reply = Dialogue.TRUSTED
				items[2] += 1
				result += "    ·    朱砂符 ×1    ·    三声送魂"
			if i==2: flags.stay = true
		"liang1":
			if i!=1:
				record(9)
				result = "收录 09   /   守夜人的巡夜记录"
			else: flags.archive = true
			if i==2:
				items[1] += 1
				result += "    ·    电池 ×1"
				flags.gift = true
		"liang2":
			if i==0: flags.warned = true
			if i==1: flags.training = true
			if not flags.has("gift") and i!=2:
				items[1] += 1
				flags.gift = true
				result = "取得 5 号干电池 ×1"
			dismiss_guard(true)
	save()
	set_mode("reply")
	modal.color = Color("03090919")
	var p := frame(modal,Rect2(657,151,560,414))
	words(p,Rect2(31,25,498,47),Dialogue.ROUNDS[active_round][0],29,IVORY)
	words(p,Rect2(32,98,490,166),reply,21,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	words(p,Rect2(32,265,498,33),result,17,GOLD)
	button(p,Rect2(31,327,498,53),"继续询问    E" if active_round=="liang1" else "告辞    E",after_reply,true)

func after_reply() -> void:
	if active_round=="liang1": talk("liang2")
	else: resume()

func dismiss_guard(animate: bool) -> void:
	level.targets.liang.collision_layer = 0
	if animate:
		var t := create_tween()
		t.tween_property(level.liang,"rotation:y",TAU,.55)
		t.tween_property(level.liang,"position",Vector3(-1.1,-1.41,9.76),1.94)
		t.tween_callback(level.liang.hide)
	else: level.liang.hide()
	if not flags.has("gift") and not flags.has("cellC"):
		var c := level.model("battery_pickup",Vector3(-1.13,.97,7.61))
		c.scale = Vector3.ONE*1.5
		level.pickup.cellC = c
		level.solid(Vector3(-1.13,1.,7.52),Vector3(.46,.41,.42),"cellC",level,2)

func unlock_403(animate: bool) -> void:
	flags.open = true
	level.targets.keydoor.collision_layer = 0
	if animate:
		sound.play(2)
		create_tween().tween_property(level.neighbor,"position:x",7.56,.66)
		ai.lure(level.neighbor.position,5.)
	else: level.neighbor.position.x = 7.56
	level.neighbor.position.z = -.14
	ai.grid = AStarGrid2D.new()

func show_fuse(i: int) -> void:
	var slot := level.props.panel2.find_child("slot_fuse_l" if i==0 else "slot_fuse_r",true,false) as Node3D
	level.tube(Vector3(0,-.069,.078),Vector3(0,.069,.078),.021,"silk",slot)
	for direction in [-1,1]:
		level.tube(Vector3(0,.055*direction,.078),Vector3(0,.074*direction,.078),.024,"brass",slot)

func fuse() -> void:
	var n: int = flags.get("installed",0)
	if flags.has("power"): say("两路供电都正常。")
	elif n<2:
		if items[3]<=0:
			say("还缺保险丝。去铁柜和 403 戏箱找找。")
			return
		items[3] -= 1
		show_fuse(n)
		flags.installed = n+1
		sound.play(4)
		say("左路接通了，还要一枚保险丝。" if n==0 else "左右两路接通，按 E 拉下总闸。")
	else:
		flags.power = true
		level.blackout(false)
		create_tween().tween_property(level.props.panel2.find_child("Lever",true,false),"rotation:x",1.3,.22)
		sound.fx("power_trip",-6.,1.42)
		var arc := level.lamp(Vector3(10.95,1.36,3.94),Color("9beaff"),9.,3.1)
		create_tween().tween_property(arc,"light_energy",0.,.32)
		ai.lure(player.position)
		say("电来了。她听见了……关手电，从门边绕出去！")
	save()

func radio() -> void:
	if not flags.has("power"):
		say("刻度盘不亮。先到走廊东头修复两路供电。")
		return
	var p := sheet("radio","榕城人民广播电台     /     调频接收机","寻找被覆写的频率",810,459)
	tuning = words(p,Rect2(42,140,728,68),"",43,GOLD,HORIZONTAL_ALIGNMENT_CENTER)
	for i in 41:
		rect(p,Rect2(60+17.25*i,228,1,22 if i%4==0 else 11),GOLD)
	scale_slider = HSlider.new()
	p.add_child(scale_slider)
	scale_slider.position = Vector2(54,253)
	scale_slider.size = Vector2(702,39)
	scale_slider.min_value = 880
	scale_slider.max_value = 1080
	scale_slider.value = frequency
	scale_slider.value_changed.connect(tune)
	tune(frequency)
	feedback = words(p,Rect2(42,299,727,38),"88.0 MHz                 拖动或 A / D 微调                 108.0 MHz",18,MIST,HORIZONTAL_ALIGNMENT_CENTER)
	button(p,Rect2(42,362,728,54),"锁定频道    Enter",listen,true)

func tune(f: float) -> void:
	frequency = roundi(f)
	tuning.text = "%.1f  MHz"%(frequency*.1)
	level.props.radio.find_child("DialNeedle",true,false).position.x = .005+(f-984)*.00054
	level.props.radio.find_child("Knob_Tune",true,false).rotation.z = (f-880)*.03
	sound.fx("radio_static",-30.+minf(21,absf(f-984)*1.14),.9+fmod(f,.7))

func listen() -> void:
	if frequency!=984:
		fail("只有杂音。租户档案的夹页上写着旧台频率。")
		return
	record(14)
	record(15)
	save()
	sound.fx("radio_static",-31)
	see_tape(0)

func see_tape(index: int) -> void:
	broadcast_step = index
	sound.tracks.broadcast.stop()
	sound.fx("broadcast" if index==0 else "tape",-2.,.95)
	var p := sheet("audio","98.4 MHz    /    %s"%["1991.11.15","1998.11.12"][index],Book.CLUES[14+index][0],813,420)
	sound_line = words(p,Rect2(40,155,730,145),Book.CLUES[14+index][2],23,IVORY,HORIZONTAL_ALIGNMENT_LEFT,true)
	sound_line.visible_ratio = 0.
	create_tween().tween_property(sound_line,"visible_ratio",1.,4.7)
	button(p,Rect2(41,327,731,51),"快进至表舅留言" if index==0 else "收好两段录音，去香案",see_tape.bind(1) if index==0 else resume,true)

func shrine() -> void:
	if flags.has("incense"): inspect(16); return
	if 15 not in clues:
		say("香炉下写着，先听收音机里的留声。")
		return
	var p := sheet("incense","四零三     /     借火香案","长香镇北，余火分东西",823,480)
	for i in 3:
		words(p,Rect2(41+248*i,144,234,37),["西位   /   左","北位   /   中","东位   /   右"][i],19,GOLD,HORIZONTAL_ALIGNMENT_CENTER)
		button(p,Rect2(41+248*i,193,234,65),["空","断香","半截香","长香"][incense[i]],cycle.bind(i),incense[i]>0)
	button(p,Rect2(41,279,730,47),"牌位已回正" if straight else "扶正歪斜的牌位",cycle.bind(3),straight)
	feedback = words(p,Rect2(42,335,730,47),"戏班借火单压在西墙的旧戏箱上。",18,MIST)
	button(p,Rect2(41,397,730,51),"划火柴，借三柱阴火",light_incense,true)

func cycle(i: int) -> void:
	if i==3: straight = not straight
	else: incense[i] = (incense[i]+1)%4
	level.props.altar.find_child("tablet_pivot",true,false).rotation.z = 0. if straight else .19
	sound.play(4)
	shrine()

func light_incense() -> void:
	if incense!=[2,3,1] or not straight:
		fail("火灭了。中长、左半、右断，牌位不可倾斜。")
		return
	flags.incense = true
	items[0] = 1
	items[2] += 2
	open_drawer()
	sound.play(5)
	record(16)
	resume()
	say("暗屉里有下井密道钥匙，还有两张朱砂符。")

func open_drawer() -> void:
	var a: Node3D = level.props.altar
	a.find_child("tablet_pivot",true,false).rotation.z = 0.
	create_tween().tween_property(a.find_child("secret_drawer",true,false),"position:z",.55,.61)
	for i in 3:
		var slot := a.find_child("incense_slot_"+str(i+1),true,false)
		level.tube(Vector3.ZERO,Vector3.UP*[.25,.41,.14][i],.007,"thread",slot)

func ritual() -> void:
	if not flags.has("placed"):
		var p := sheet("place","归位     /     第一式","西座与东座",797,440)
		words(p,Rect2(40,146,717,70),"两处石龛，各藏一件遗物。旦角立西，司鼓坐东。",20,IVORY)
		feedback = words(p,Rect2(40,219,716,42),"水袖木牌   %s      /      司鼓铜锤   %s"%["已取" if flags.has("tablet") else "未取","已取" if flags.has("hammer") else "未取"],18,GOLD)
		button(p,Rect2(40,279,716,51),"西置水袖木牌    /    东置司鼓铜锤",place_relics.bind(true),true)
		button(p,Rect2(40,345,716,51),"西置司鼓铜锤    /    东置水袖木牌",place_relics.bind(false))
	elif not flags.has("sealed"):
		var p := sheet("seal","镇煞     /     第二式","一符镇四方",771,364)
		words(p,Rect2(40,144,682,77),"面向祭坛按 3 镇住四个阵眼。放弃镇阵，会让这一夜重新开始。",20,IVORY,HORIZONTAL_ALIGNMENT_LEFT,true)
		button(p,Rect2(40,257,319,54),"返回坛前",resume,true)
		button(p,Rect2(382,257,346,54),"放弃仪式，强开铜盆",finish.bind("灯花不落"))
	elif flags.has("publish"):
		say("对准铜盆按 5 摇铃，还差 %d 声。"%(3-chant))
	else: choice()

func place_relics(right: bool) -> void:
	if not flags.has_all(["tablet","hammer"]):
		fail("还缺石龛里的遗物。")
	elif not right: fail("铜座不合。再看石上的字。")
	else:
		flags.placed = true
		change_tide()
		sound.fx("ghost_opera",-9.)
		resume()
		say("北座归位了，按 3 用朱砂符镇住阵眼！")

func change_tide() -> void:
	ai.phase = 1
	level.props.pool.material_override.set_shader_parameter("tide",1.)
	for c in level.candles:
		c.light_color = Color("79ffdb")
		c.get_meta("fire").material_override = level.mats.moon
	var a: Node3D = level.props.ritual
	level.box(Vector3(.39,1.32,-.3),Vector3(.14,.27,.06),"lacquer",a)
	level.tube(Vector3(-.39,1.18,-.3),Vector3(-.39,1.48,-.3),.042,"brass",a)

func protect() -> void:
	ai.enabled = false
	ai.water.hide()
	ai.child.hide()
	ai.voice.stop()
	sound.tracks.ghost_opera.stop()
	for i in 4:
		var anchor := level.props.ritual.find_child("talisman_anchor_0"+str(i+1),true,false) as Node3D
		level.model("talisman_item",Vector3(0,-.09,.07),0,anchor)
	level.lamp(Vector3(-3,-8.44,24.57),Color("99f9ff"),1.82,4.25)

func truth() -> void:
	if not flags.has("sealed"):
		inspect(21)
		return
	if not flags.has("box"):
		record(21)
		var p := sheet("chain","祠堂东夹层     /     陈伯远","铁链背后有微弱的呼吸声",812,390)
		words(p,Rect2(40,151,732,116),Book.CLUES[21][2],21,IVORY,HORIZONTAL_ALIGNMENT_LEFT,true)
		button(p,Rect2(40,294,729,51),"摇响铜铃，解开锁链，取出账册与家书",open_box,true)
	else: journal(17)

func open_box() -> void:
	flags.box = true
	sound.play(3)
	create_tween().tween_property(level.props.chains,"position:y",-7.62,.65)
	record(17)
	record(18)
	save()
	journal(18)

func eligible() -> bool:
	return clues.size()>=18 and 17 in clues and 18 in clues and 14 in clues and flags.has("hint") and flags.has("sealed")

func choice() -> void:
	var p := sheet("choice","送魂     /     第三式","灯花落下之前",872,517)
	var tip := "证据齐全。留下原账和家书誊本，焚去副本与原信。"
	if not eligible(): tip = "尚缺证据或三声送魂秘辛。需 18 条线索，含 14、17、18。强行破局将陷入循环。"
	words(p,Rect2(40,142,791,85),tip,19,GOLD,HORIZONTAL_ALIGNMENT_LEFT,true)
	options = [publish,substitute,finish.bind("灯花不落")]
	for i in 3:
		var b := button(p,Rect2(40,224+82*i,792,63),["1    公开账册与家书，摇铃超度念安","2    以朱砂符镇压，在命纸上签下周默    ×1","3    封存木匣，让旧事沉入水底"][i],options[i],i==0)
		if i==1: b.disabled = items[2]<1

func publish() -> void:
	if not eligible(): finish("灯花不落"); return
	flags.publish = true
	bell_wait = 0.
	resume()
	say("念安，听好了。面向祭坛按 5，连摇三声铜铃。")

func substitute() -> void:
	if items[2]<1: return
	items[2] -= 1
	sound.fx("talisman_banish")
	finish("替身借命")

func finish(title: String) -> void:
	ending = title
	set_mode("ending")
	player.torch.hide()
	ai.enabled = false
	ai.voice.stop()
	player.flashlight.hide()
	sound.pulse(0.)
	effect.set_shader_parameter("danger",0.)
	var index := ["潮落归港","替身借命","灯花不落"].find(title)
	var color: Color = [Color("ffe3ad"),Color("fd4026"),Color("83c8ce")][index]
	var env := level.environment
	env.ambient_light_color = color
	env.background_color = color if index==0 else Color("29485b")
	env.fog_light_color = color
	create_tween().tween_property(env,"ambient_light_energy",1.21 if index==0 else .34,2.4)
	var final_set := preload("res://scripts/epilogue.gd").new()
	final_set.outcome = index
	final_set.position.x = 50.
	level.add_child(final_set)
	final_set.compose(player.camera)
	env.fog_density = .023
	env.volumetric_fog_density = .012
	if index==2:
		var watch := rect(modal,Rect2(914,496,269,112),Color("071310df"))
		words(watch,Rect2(0,10,269,28),"1998 . 11 . 15",16,MIST,HORIZONTAL_ALIGNMENT_CENTER)
		words(watch,Rect2(0,35,269,66),"02:17",49,Color("bbd9a5"),HORIZONTAL_ALIGNMENT_CENTER)
	if index==0:
		sound.weather(-44.)
		level.props.pool.hide()
	elif index==1: sound.fx("ghost_opera",-8.)
	else: sound.fx("radio_static",-19.)
	modal.color = Color("07121552")
	var p := frame(modal,Rect2(66,51,763,618))
	words(p,Rect2(38,25,651,37),["真结局     /     1998.11.16    05:40     雨止","宿命结局     /     1999 年夏夜     404 室","循环结局     /     1998.11.15    02:17"][index],18,GOLD)
	words(p,Rect2(35,76,585,65),title,47,IVORY)
	stamp(p,Vector2(656,68),["归港\n结案","守楼\n借命","回井\n未决"][index])
	rect(p,Rect2(39,158,682,1),LINE)
	words(p,Rect2(39,179,684,310),Book.ENDINGS[index],18,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	words(p,Rect2(39,494,680,31),"周默    /    榕城晚报         线索  %d / 22"%clues.size(),16,GOLD)
	button(p,Rect2(39,539,331,50),"重新开始",restart,true)
	button(p,Rect2(392,539,332,50),"返回主菜单",home)
	modal.modulate.a = 0.
	create_tween().tween_property(modal,"modulate:a",1.,1.12)
