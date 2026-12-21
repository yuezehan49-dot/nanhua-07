extends "res://scripts/ui.gd"

var sound := preload("res://scripts/sound.gd").new()
var camera := Camera3D.new()
var chapters: Control
var help: Control
var elapsed := 0.
var leaving := false

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	add_child(sound)
	sound.weather(-17)
	var hall := preload("res://scripts/level.gd").new()
	hall.title_shot = true
	add_child(hall)
	hall.add_child(camera)
	camera.position = Vector3(-1.59,1.389,4.39)
	camera.fov = 60
	camera.look_at(Vector3(-1.12,1.04,1.55))
	camera.current = true
	night(true)
	rect(self,Rect2(92,121,44,2),CINNABAR)
	words(self,Rect2(151,103,410,35),"一 九 九 八   /   榕 城 怪 谈",17,GOLD)
	var title := preload("res://scripts/logotype.gd").new()
	add_child(title)
	title.position = Vector2(83,158)
	title.mouse_filter = MOUSE_FILTER_IGNORE
	stamp(self,Vector2(578,166),"南华\n七号")
	words(self,Rect2(96,277,535,29),"P  R  O  J  E  C  T      N  A  N  H  U  A      /      0  7",14,MIST)
	var labels := ["开始新游戏", "继续探索", "章节选择", "操作说明", "退出游戏"]
	var data := Archive.read()
	for i in labels.size():
		var choice := button(self,Rect2(93,337+i*55,302,48),"      "+labels[i],[start,restore,select,explain,leave][i],i==0,21,true)
		choice.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var diamond := rect(choice,Rect2(13,20,8,8),CINNABAR if i==0 else LINE)
		diamond.rotation = PI/4
		var suffix := "0"+str(i+1)
		if i==1:
			suffix = "暂无存档" if data.is_empty() else "第 %d 章"%data.chapter
			choice.disabled = data.is_empty()
			choice.add_theme_color_override("font_disabled_color",MIST)
			choice.add_theme_stylebox_override("disabled",style(Color("05151558"),LINE,true))
		words(choice,Rect2(192,0,94,48),suffix,14,GOLD if i==0 else MIST,HORIZONTAL_ALIGNMENT_RIGHT)
		choice.mouse_entered.connect(func(): diamond.color = GOLD)
		choice.mouse_exited.connect(func(): diamond.color = CINNABAR if i==0 else LINE)
	words(self,Rect2(94,640,660,33),"井底有声      /      四零三借火      /      潮落归港",16,MIST)
	chapters = rect(self,Rect2(0,0,1280,720),Color("030807b4"))
	chapters.mouse_filter = MOUSE_FILTER_STOP
	var panel := frame(chapters,Rect2(315,123,650,472))
	words(panel,Rect2(39,25,570,56),"章节选择",32,IVORY)
	words(panel,Rect2(40,85,575,40),"从章节起点开始，写入新的自动存档。",17,MIST)
	for i in range(1,4):
		button(panel,Rect2(40,132+(i-1)*79,570,64),Archive.TITLES[i]+"      ·      "+Archive.TIMES[i],begin.bind(Archive.fresh(i)))
	button(panel,Rect2(40,386,570,51),"返回    /    Esc",select,true)
	chapters.hide()
	help = rect(self,Rect2(0,0,1280,720),Color("030807cd"))
	help.mouse_filter = MOUSE_FILTER_STOP
	var p := frame(help,Rect2(264,125,752,470))
	words(p,Rect2(40,33,600,46),"操作说明",32,IVORY)
	words(p,Rect2(40,107,678,242),HELP,19,LIGHT,HORIZONTAL_ALIGNMENT_LEFT,true)
	button(p,Rect2(40,380,672,52),"返回    /    Esc",explain,true)
	help.hide()
	var veil := rect(self,Rect2(0,0,1280,720),Color("061113"))
	create_tween().tween_property(veil,"modulate:a",0.,.72)

func _process(delta: float) -> void:
	elapsed += delta
	camera.position.x = -1.59+.024*sin(.33*elapsed)

func _unhandled_input(event: InputEvent) -> void:
	if chapters.visible:
		if event.is_action_pressed("pause"): select()
	elif help.visible and event.is_action_pressed("pause"):
		explain()
	elif not help.visible and (event.is_action_pressed("interact") or event.is_action_pressed("ui_accept")):
		start()

func explain() -> void:
	sound.play(4,-12.)
	help.visible = not help.visible

func select() -> void:
	chapters.visible = not chapters.visible

func restore() -> void:
	var saved := Archive.read()
	if saved: begin(saved)

func start() -> void:
	begin(Archive.fresh(1))

func begin(data: Dictionary) -> void:
	if leaving:
		return
	leaving = true
	sound.play(2,-10)
	var veil := rect(self,Rect2(0,0,1280,720),Color("081514"))
	veil.mouse_filter = MOUSE_FILTER_STOP
	Archive.pending = data
	await create_tween().tween_property(veil,"modulate:a",1.,.32).finished
	get_tree().change_scene_to_file(Archive.scene(data.chapter))

func leave() -> void:
	get_tree().quit()

