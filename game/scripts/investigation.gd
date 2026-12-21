extends "res://scripts/ui.gd"

const Book = preload("res://scripts/casebook.gd")
const Level = preload("res://scripts/level.gd")
const Player = preload("res://scripts/player.gd")
const Sound = preload("res://scripts/sound.gd")
const INSPECT := {"shrine":1,"rice":2,"ledger":3,"mirror":4,"bell":5,"sketch":6,"note":7,"score":8}
const MECHANISMS := {1:"shrine",2:"rice",4:"mirror",5:"bell"}

@onready var level: Level = $"../../Nanhua"
@onready var player: Player = $"../../ZhouMo"
@onready var sound: Sound = $"../../Sound"

var chapter := 1
var flags := {}
var items := [0,0,0,0,0]
var slots: Array[Label] = []
var meter: Control
var energy: Control
var selected := 0
var clues: Array[int] = []
var solved: Array[int] = []
var offerings := [true,true,true,true,true]
var rice := true
var angle := 0
var code := [0,0,0,0]
var knot := 1
var latch := 2
var elapsed := 0.
var mistakes := 0
var room := ""
var visited: Array[String] = []
var ending := ""
var mode := ""
var hud: Control
var objective_text: Label
var status: Label
var prompt: Control
var prompt_body: Label
var dot: Control
var caption: Control
var caption_text: Label
var caption_time := 0.
var modal: Control
var feedback: Label
var current_action := ""
var last_clue := 0

func _ready() -> void:
	chapter = level.chapter
	night()
	hud = rect(self,Rect2(0,0,1280,720),Color.TRANSPARENT)
	var task := rect(hud,Rect2(30,29,505,75),Color("061517cb"))
	rect(task,Rect2(0,0,4,75),CINNABAR)
	words(task,Rect2(18,7,466,24),Archive.TITLES[chapter],16,GOLD)
	objective_text = words(task,Rect2(18,34,480,32),"")
	status = words(hud,Rect2(704,29,541,36),"",17,IVORY,HORIZONTAL_ALIGNMENT_RIGHT)
	status.add_theme_constant_override("outline_size",5)
	status.add_theme_color_override("font_outline_color",Color("051011cf"))
	dot = rect(hud,Rect2(640,356,6,6),IVORY)
	dot.rotation = PI/4
	prompt = rect(hud,Rect2(390,508,500,44),Color("071315db"))
	prompt_body = words(prompt,Rect2(0,0,500,44),"",19,IVORY,HORIZONTAL_ALIGNMENT_CENTER)
	prompt.hide()
	caption = rect(hud,Rect2(147,555,986,52),Color("071014dc"))
	caption_text = words(caption,Rect2(16,0,954,52),"",20,LIGHT,HORIZONTAL_ALIGNMENT_CENTER)
	modal = rect(self,Rect2(0,0,1280,720),Color("050d10b8"))
	modal.mouse_filter = MOUSE_FILTER_STOP
	var vital := rect(hud,Rect2(32,630,202,60),Color("071418db"))
	for i in 2:
		words(vital,Rect2(12,3+i*26,54,26),["体力","电量"][i],15,MIST)
		rect(vital,Rect2(60,14+i*26,127,5),Color("405452"))
	meter = rect(vital,Rect2(60,14,127,5),Color("9acbb3"))
	energy = rect(vital,Rect2(60,40,127,5),GOLD)
	for i in 5:
		var item := rect(hud,Rect2(301+i*137,638,132,46),Color("061314db"))
		words(item,Rect2(11,1,18,43),str(i+1),15,GOLD)
		slots.append(words(item,Rect2(31,0,91,46),"",16,IVORY))
	player.step.connect(func(): sound.fx("ghost_wet_step" if chapter==3 else "footstep_terrazzo",-21. if player.crouching else -10.,randf_range(.89,1.09)))
	resume()


func objective() -> String:
	if not level.door_open: return "用黄铜钥匙打开走廊东侧的 404 室"
	if 1 not in clues: return "在 404 北墙神龛检查红白纸片"
	if 2 not in clues: return "检查客厅东窗下的米缸与铜勺"
	if 1 not in solved: return "回神龛整理供桌，试推左侧木楔"
	if 7 not in clues: return "检查弹出的神龛暗槽或八仙桌夹层"
	if 3 not in clues: return "穿过挂钟右侧的门，查阅书房账本"
	if 4 not in clues or angle != 3: return "检查书房东墙铜镜，找到戏单上的标记"
	if 2 not in solved: return "对照账页日期，打开镜前的红漆戏箱"
	if 8 not in clues: return "查看打开的戏箱，取出戏谱和车票"
	if 6 not in clues and 3 not in solved: return "出 404 右转，查走廊北端灯下的草图"
	if 5 not in clues: return "到走廊北端的后天井，检查井口的铜铃"
	if 3 not in solved:
		if knot != 3: return "拉动井边红线，对准磨损的绳结"
		if latch != 1: return "按草图调整天井南墙的铁门闩"
		return "回到井口，轻晃缠布条的铜铃"
	return "穿过井后的铁栅，沿暗梯下行至传物梯"

func say(line: String, seconds := 5.) -> void:
	caption_time = seconds
	caption_text.text = "周默    「"+line+"」"
	var font := caption_text.get_theme_font("font")
	var width := font.get_string_size(caption_text.text,HORIZONTAL_ALIGNMENT_LEFT,-1,20).x+50.
	caption.size.x = width
	caption.position.x = (1280-width)*.5
	caption_text.size.x = width-32.
	caption.visible = true
	caption.modulate.a = 1.

func zone() -> String:
	var p := player.position
	if chapter==2:
		if p.z>2.2: return "井梯" if p.x<0 else "配电暗房"
		if p.z>=0: return "四层走廊"
		return "403 灵堂" if p.x>5 and p.z> -6.6 else "传物道"
	if chapter==3:
		if p.z>20: return "旧祠堂"
		if p.z<8.5: return "防空洞前厅"
		return "西翼石龛" if p.x< -3 else "东翼石龛"
	if p.x < -2.22 and p.z > -1: return "暗渠"
	if p.x < 0: return "后天井" if p.z < -1 else "四层走廊"
	return "旧书房" if p.z<0 else "404 客厅"

func update_room() -> void:
	var new_room := zone()
	if new_room == room: return
	room = new_room
	sound.weather(-10. if room=="后天井" else (-13. if room=="四层走廊" else -19.))
	if chapter>1: return
	if room in visited: return
	visited.append(room)
	match room:
		"404 客厅": say("水磨石还是老样子。神龛上那半红半白的纸……表舅什么时候把规矩混成这样了？",7.)
		"旧书房": say("台灯还亮着，墨也没干透。表舅刚才还在这儿写字？")
		"后天井":
			sound.play(3,-12.)
			say("谁在叫……别回头。这风一吹过铁皮桶，就像有人在喊我的名字。")
		"暗渠": say("铜牌上刻着四零三。传物梯还通着楼上！")

func _process(delta: float) -> void:
	if mode!="": return
	elapsed += delta
	update_room()
	caption_time -= delta
	caption.visible = caption_time>0
	caption.modulate.a = clampf(caption_time*2.,0.,1.)
	status.text = "%s     /     F   手电%s  %d%%      Tab   笔记  %02d / 22" % [room,"亮" if player.flashlight.visible else "关",ceili(player.charge),clues.size()]
	meter.size.x = player.stamina*1.27
	energy.size.x = player.charge*1.27
	energy.color = CINNABAR if player.charge<15 else GOLD
	for i in 5:
		slots[i].text = ["井钥匙" if flags.has("incense") or chapter==3 else "403 钥匙","干电池","朱砂符","保险丝","铜铃"][i]+" ×"+str(items[i])
		slots[i].get_parent().color = Color("813727ed" if i==selected else "061314df")
	objective_text.text = objective()
	current_action = player.target()
	var text: String = Book.LABELS.get(current_action,"")
	if current_action.begins_with("hide"): text = "躲进衣柜"
	if player.hidden_in: text = "离开衣柜"
	match current_action:
		"door":
			if level.door_open: text = ""
		"shrine":
			if 1 in solved: text = "检查：神龛暗槽与黄铜钥匙"
			elif 1 in clues: text = "整理供桌与推动木楔"
		"table":
			if 1 in solved: text = "检查：八仙桌弹出的信笺"
		"bell","well":
			if 5 in clues: text = "轻晃：井口铜铃"
		"mirror":
			if 4 in clues: text = "转动：裂纹梳妆镜"
		"latch":
			if level.yard_open: text = ""
	prompt.visible = not text.is_empty()
	dot.color = GOLD if prompt.visible else IVORY
	if prompt.visible:
		prompt_body.text = "[ E ]    "+text
		var w := prompt_body.get_theme_font("font").get_string_size(prompt_body.text,HORIZONTAL_ALIGNMENT_LEFT,-1,19).x+42.
		prompt_body.size.x = w
		prompt.size.x = w
		prompt.position.x = (1280-w)/2.

func _input(event: InputEvent) -> void:
	if mode in ["ending","card","caught","transition"]: return
	if shortcut(event):
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseMotion:
		if mode=="" and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			player.mouse_look(event.relative)
		return
	if event.is_action_pressed("pause"):
		if mode=="": pause_page()
		else: resume()
	elif event.is_action_pressed("notebook"):
		if mode=="journal": resume()
		elif mode=="": journal(last_clue)
	elif mode=="":
		if player.hidden_in:
			if event.is_action_pressed("interact"): player.leave(); sound.fx("wardrobe_door")
			return
		if event.is_action_pressed("flashlight"):
			if player.charge<=0: say("没电了，按 2 换电池。"); return
			player.flashlight.visible = not player.flashlight.visible
			sound.play(4,-12)
		elif event.is_action_pressed("interact") or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed):
			interact(player.target())
		else: return
	elif event.is_action_pressed("interact") and mode in ["clue","extra"]:
		resume()
	else:
		return
	get_viewport().set_input_as_handled()

func shortcut(_event: InputEvent) -> bool:
	return false

func restart() -> void:
	Archive.pending = Archive.fresh(1)
	get_tree().change_scene_to_file(Archive.scene(1))

func home() -> void:
	get_tree().change_scene_to_file("res://scenes/MainMenu.tscn")

func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and not Archive.automated and elapsed>.35 and mode=="" and DisplayServer.get_name()!="headless":
		pause_page()

func set_mode(id: String) -> void:
	clean(modal)
	modal.color = Color("050d10b8")
	mode = id
	player.locked = mode!=""
	level.paused = mode=="pause"
	modal.visible = player.locked
	hud.visible = not player.locked
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if player.locked else Input.MOUSE_MODE_CAPTURED

func resume() -> void:
	set_mode("")
	prompt.hide()

func sheet(id: String, tag: String, heading: String, w := 806., h := 480.) -> Control:
	set_mode(id)
	var p := frame(modal,Rect2((1280-w)/2.,(720-h)/2.,w,h))
	words(p,Rect2(39,23,w-230,26),tag,16,GOLD)
	words(p,Rect2(38,58,w-75,45),heading,29,IVORY)
	rect(p,Rect2(39,118,w-78,1),LINE)
	button(p,Rect2(w-168,20,129,38),"返回  Esc",resume,false,16,true)
	return p

func pause_page() -> void:
	var p := sheet("pause","南华里七号     /     "+Archive.TITLES[chapter],"暂停调查",796,535)
	words(p,Rect2(40,146,713,238),HELP,19,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	button(p,Rect2(40,438,228,54),"继续探索",resume,true)
	button(p,Rect2(285,438,226,54),"重新开始",restart)
	button(p,Rect2(528,438,228,54),"返回主菜单",home)

func journal(index: int, start := 0) -> void:
	if not start: start = 1 if index<=8 else (9 if index<=16 else 17)
	var p := sheet("journal","周默    /    市报社会新闻部      ·      调查笔记      %d / 22"%clues.size(),objective(),1050,618)
	for k in 3:
		var first := k*8+1
		button(p,Rect2(41+124*k,132,114,39),"%02d — %02d"%[first,mini(first+7,22)],journal.bind(first,first),first==start,16)
	words(p,Rect2(423,132,570,39),"榕城晚报    /    周默         1998 年 11 月 15 日",17,MIST)
	for i in range(start,mini(start+8,23)):
		var loc: String = Book.CLUES[i][1].get_slice("  /",0)
		var title: String = Book.CLUES[i][0] if i in clues else loc + "  ·  尚未收录"
		var b := button(p,Rect2(41,187+(i-start)*49,349,43),"   %02d   %s"%[i,title],journal.bind(i),index==i,17)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.disabled = i not in clues
	var page := rect(p,Rect2(419,187,588,385),Color("e1d5b8"))
	if index not in clues:
		words(page,Rect2(36,39,508,280),"我叫周默。昨晚，表舅家里的长明灯灭了，人也不见了。林晚秋托我回来取一只木匣和一本戏班的旧账。\n\n先去 404 看看。遇到可疑的物件，靠近，按 E 检查。",21,DARK,HORIZONTAL_ALIGNMENT_LEFT,true)
		return
	var c: Array = Book.CLUES[index]
	words(page,Rect2(30,20,538,32),"CLUE-%02d      /      %s"%[index,c[1]],16,Color("843328"))
	words(page,Rect2(30,60,538,125),c[2],20,DARK,HORIZONTAL_ALIGNMENT_LEFT,true)
	words(page,Rect2(30,175,533,72),"「"+c[3]+"」",18,Color("44524c"),HORIZONTAL_ALIGNMENT_LEFT,true)
	rect(page,Rect2(30,256,528,1),Color("af9778"))
	words(page,Rect2(30,274,531,90),c[4],19,Color("852a20"),HORIZONTAL_ALIGNMENT_LEFT,true)

func inspect(index: int) -> void:
	var c: Array = Book.CLUES[index]
	var fresh := index not in clues
	if fresh:
		clues.append(index)
		last_clue = index
	sound.play(4,-16,.76)
	var p := sheet("clue","CLUE-%02d     /     %s     /     %s"%[index,c[1],"已收入笔记" if fresh else "重读"],c[0],840,457)
	words(p,Rect2(40,148,751,114),c[2],22,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	rect(p,Rect2(40,267,3,64),CINNABAR)
	words(p,Rect2(58,270,726,72),"周默    「"+c[3]+"」",19,GOLD,HORIZONTAL_ALIGNMENT_LEFT,true)
	button(p,Rect2(40,372,345,50),"收起线索     E",resume)
	if index in MECHANISMS:
		var verb: String = {1:"整理供桌",2:"查看米缸",4:"微调镜面",5:"轻晃铜铃"}[index]
		button(p,Rect2(403,372,397,50),verb,mechanism.bind(MECHANISMS[index]),true)
	else:
		button(p,Rect2(403,372,397,50),"查看推理     Tab",journal.bind(index),true)

func interact(id: String) -> void:
	if id=="" or mode!="": return
	if id=="door":
		if not level.door_open:
			sound.play(2)
			level.open_door()
		return
	if id in ["shrine","table"] and 1 in solved: id="note"
	if id=="well": id="bell"
	if id=="latch" and 3 in solved: return
	if id in INSPECT:
		var i: int = INSPECT[id]
		if i not in clues or i not in MECHANISMS:
			inspect(i)
			return
	if id in Book.EXTRA:
		var p := sheet("extra","南华里七号     /     "+room,Book.LABELS[id],756,366)
		words(p,Rect2(40,145,675,107),Book.EXTRA[id],21,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
		button(p,Rect2(40,280,676,48),"离开    E",resume)
	else:
		mechanism(id)


func mechanism(id: String, info := "") -> void:
	var nameplate: String = {
		"shrine":"神龛供桌   /   配重木楔", "rice":"米缸   /   铜勺",
		"mirror":"裂纹铜镜   /   镜面朝向", "trunk":"红漆戏箱   /   四象铜锁",
		"line":"染红麻绳   /   绳结刻度", "latch":"暗渠铁闩   /   行程", "bell":"招魂铜铃   /   井口"
	}[id]
	var stage := 1 if id in ["shrine","rice"] else (2 if id in ["mirror","trunk"] else 3)
	var p := sheet(id,"机关   %02d    /    %s"%[stage,room],nameplate,842,486)
	feedback = words(p,Rect2(42,348,760,67),"",19,GOLD,HORIZONTAL_ALIGNMENT_LEFT,true)
	match id:
		"shrine":
			words(p,Rect2(42,136,750,38),"供品不过三，红白不同桌。点击物件取下或放回。",19)
			for i in 5:
				var item: String = ["清水碗","素果盘","米糕碟","白祭纸","红喜纸"][i]
				button(p,Rect2(41+154*i,195,142,79),item+"\n"+("在桌上" if offerings[i] else "已取下"),toggle_item.bind(i),offerings[i],18)
			words(p,Rect2(42,288,752,36),"桌上共 %d 件     /     缸底%s"%[offerings.count(true),("留有生米" if rice else "已空") if 2 in clues else "尚未检查"],18,MIST)
			button(p,Rect2(41,405,760,49),"轻推左侧木楔",push_wedge,true)
		"rice":
			words(p,Rect2(42,153,760,88),"油纸上有一行小字，「米缸见底留一撮」。\n铜勺一碰到缸底，神龛那边便响了一声。",21)
			if 1 in solved:
				info = "木楔已经松开。配重归位，缸底还留着一撮生米。"
			else:
				selector(p,id,["舀空米缸","留底一撮"],int(rice))
			button(p,Rect2(41,405,760,49),"放下铜勺",resume,true)
		"mirror":
			words(p,Rect2(42,148,760,73),"镜背刻着「照见旧人莫照门，偏三度」。",21)
			if 2 not in solved:
				selector(p,id,["正对门","偏 1 度","偏 2 度","偏 3 度","偏 4 度"],angle)
			info = "镜中映出《双锁山》戏单！起、承、转、合，对应「月 月 日 日」。" if angle==3 else "镜里只有门框的影子。"
			button(p,Rect2(41,405,760,49),"离开镜前",resume,true)
		"trunk":
			for i in 4:
				var x := 61+185*i
				words(p,Rect2(x,131,164,34),["起","承","转","合"][i],19,GOLD,HORIZONTAL_ALIGNMENT_CENTER)
				button(p,Rect2(x,174,164,39),"＋",dial.bind(i,1),false,22)
				words(p,Rect2(x,215,164,70),str(code[i]),44,IVORY,HORIZONTAL_ALIGNMENT_CENTER)
				button(p,Rect2(x,288,164,39),"－",dial.bind(i,-1),false,22)
			if info=="":
				info = "锁孔刻着「戏」字。先找神龛里的钥匙。" if 7 not in clues else "按镜中戏单的次序排列四个数字。"
			button(p,Rect2(41,405,760,49),"插入黄铜钥匙，试开铜锁",unlock,true)
		"line","latch","bell":
			var lines := ["染红的绳子绕过井口，铜扣刚好能在五个绳结上固定。","铁环能钩住闩头。推得过深会咬死，完全拉出又会脱开。","布条还缠在铃舌上。绳结绷紧，井口深处传来水声。"]
			words(p,Rect2(42,145,760,76),lines[["line","latch","bell"].find(id)],20,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
			if 3 in solved:
				info = "铁栅已开，顺着灯光走进暗渠。"
			elif id=="line":
				selector(p,id,["第 1 格","第 2 格","第 3 格","第 4 格","第 5 格"],knot-1)
			elif id=="latch":
				selector(p,id,["全开   0%","半扣   50%","死锁   100%"],latch)
			else:
				button(p,Rect2(41,239,760,66),"轻晃缠布条的铜铃",ring_bell,true)
			if info=="":
				info = "红线   第 %d 格      /      铁闩   %s      /      %s"%[knot,["全开","半扣","死锁"][latch],"已取得铁环" if 8 in clues else "缺少戏箱内的铁环"]
			button(p,Rect2(41,405,760,49),"松 手",resume)
	feedback.text = info

func selector(p: Control, id: String, options: Array, selected: int) -> void:
	var step := 771./options.size()
	for i in options.size():
		button(p,Rect2(41+step*i,239,step-11,68),("◆  " if i==selected else "")+options[i],adjust.bind(id,i),i==selected,18)

func adjust(id: String, i: int) -> void:
	sound.play(4,-12.)
	match id:
		"rice":
			rice = i==1
			level.part(level.jar,"Rice").visible = rice
			level.part(level.jar,"Lid").position.z = -.25
		"mirror":
			angle = i
			create_tween().tween_property(level.mirror,"rotation:y",deg_to_rad(angle),.25)
			level.show_bill(angle==3)
		"line":
			knot = i+1
			create_tween().tween_property(level.thread_marker,"position:y",.786+.145*knot,.27)
		"latch":
			latch = i
			create_tween().tween_property(level.slider,"position:x",.057*(latch-2),.22)
	mechanism(id)

func toggle_item(i: int) -> void:
	offerings[i] = not offerings[i]
	level.part(level.plates,["Water","Body","Cakes","Funeral","Wedding"][i]).visible = offerings[i]
	sound.play(4,-15.,.9)
	mechanism("shrine")

func fail(reason: String) -> void:
	mistakes += 1
	sound.play(6,-8.)
	feedback.text = reason
	feedback.add_theme_color_override("font_color",Color("ff9877"))

func push_wedge() -> void:
	if 2 not in clues: fail("缸座连着一根铜丝。先去东窗下检查米缸。")
	elif not rice: fail("缸底空荡，木榫卡死。回米缸留下一撮生米。")
	elif offerings != [true,true,true,false,false]: fail("木榫受力不均，暗槽纹丝不动。供台只留清水、素果、米糕。")
	else:
		solved.append(1)
		sound.play(5)
		resume()
		level.slide_slot()
		say("底下的暗槽滑出来了，里面有把钥匙……八仙桌的夹层也开了。")

func dial(i: int, direction: int) -> void:
	code[i] = posmod(code[i]+direction,10)
	level.part(level.trunk,"CodeDial"+str(i+1)).rotation_degrees.x = code[i]*36.
	sound.play(4,-12.,1.15)
	mechanism("trunk")

func unlock() -> void:
	if 7 not in clues:
		fail("钥匙孔还空着。去 404 神龛取出便条与黄铜钥匙。")
	elif 3 not in clues:
		fail("还没查到账本里的演出日期。去看看台灯下的残页。")
	elif angle!=3 or code != [1,1,0,8]:
		code.fill(0)
		for i in 4:
			level.part(level.trunk,"CodeDial"+str(i+1)).rotation.x = 0.
		mechanism("trunk")
		fail("锁簧未咬合，拨盘已复位。再核对账本日期与镜中标记。")
	else:
		solved.append(2)
		resume()
		sound.play(5)
		level.open_trunk()
		level.blackout(true)
		player.flashlight.visible = true
		player.charge = maxf(30,player.charge)
		sound.fx("power_trip")
		sound.fx("ghost_opera",-24)
		say("全楼都停电了！东头 403……有人在敲门。按 F 开关手电。",7.)
		power_event()

func ring_bell() -> void:
	var motion := create_tween()
	motion.tween_property(level.bell,"rotation:z",.23,.1)
	motion.tween_property(level.bell,"rotation:z",-.16,.17)
	motion.tween_property(level.bell,"rotation:z",0.,.24)
	sound.play(3)
	if 8 not in clues: fail("缺了能带动门闩的铁环。先打开书房戏箱，取出戏谱。")
	elif knot!=3: fail("铜扣滑脱了。井沿有三道石痕，把红线拉到对应的绳结。")
	elif latch!=1: fail("铁闩卡住了。天井入口旁的铁栅门要留半寸气口，不能推到底。")
	else:
		solved.append(3)
		sound.play(5,-9.,.71)
		resume()
		level.open_gate()
		items[4] = 1
		level.fright(player.position)
		player.face(Vector3(-1.8,1.02,-2.6))
		sound.fx("ghost_opera",-4.,1.21)
		say("井里有人！……水退了，铁栅背后有一条暗梯。")
		well_event()

func power_event() -> void:
	pass

func well_event() -> void:
	pass

