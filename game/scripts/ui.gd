extends Control

const IVORY := Color("f5e7c8")
const GOLD := Color("e3b470")
const MIST := Color("acc1b7")
const LIGHT := Color("e5e6d8")
const CINNABAR := Color("b4402e")
const DARK := Color("112124")
const LINE := Color("647568")
const Archive = preload("res://scripts/archive.gd")
const HELP := """W A S D   移动      鼠标   环顾      Shift   奔跑      C / Ctrl   蹲伏
E / 左键   调查、进出衣柜      F   手电      Tab   笔记      Esc   返回 / 暂停
1   钥匙       2   换电池       3   朱砂符       4   保险丝       5   招魂铜铃

对话时按数字或点击选项。调频可拖动滑块或用 A / D 微调。
听见水声就关灯慢走，摇铃后绕开声源。听见纸响，回头用手电
照住纸童 1.2 秒。井下镇阵记得留符。调查进度会自动保存。"""
var effect := ShaderMaterial.new()

func rect(parent: Control, pos: Rect2, color: Color) -> ColorRect:
	var r := ColorRect.new()
	r.mouse_filter = MOUSE_FILTER_IGNORE
	r.position = pos.position
	r.size = pos.size
	r.color = color
	parent.add_child(r)
	return r

func night(is_menu := false) -> void:
	var overlay := rect(self,Rect2(0,0,1280,720),Color.WHITE)
	effect.shader = preload("res://assets/night.gdshader")
	effect.set_shader_parameter("title",is_menu)
	overlay.material = effect

func words(parent: Control, pos: Rect2, copy: String, px := 19, color := LIGHT, align := HORIZONTAL_ALIGNMENT_LEFT, wrap := false) -> Label:
	var l := Label.new()
	parent.add_child(l)
	l.mouse_filter = MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size",px)
	l.add_theme_color_override("font_color",color)
	l.horizontal_alignment = align
	l.size = pos.size
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP if wrap else VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if wrap else TextServer.AUTOWRAP_OFF
	l.text = copy
	l.position = pos.position
	l.size = pos.size
	return l

func style(bg: Color, border: Color, bottom_only := false) -> StyleBoxFlat:
	var frame := StyleBoxFlat.new()
	frame.bg_color = bg
	frame.border_color = border
	if bottom_only:
		frame.border_width_bottom = 1
	else:
		frame.set_border_width_all(1)
	return frame

func button(parent: Control, pos: Rect2, copy: String, action: Callable, primary := false, px := 19, line := false) -> Button:
	var b := Button.new()
	parent.add_child(b)
	b.text = copy
	b.position = pos.position
	b.size = pos.size
	b.focus_mode = FOCUS_NONE
	b.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	b.add_theme_font_size_override("font_size",px)
	b.add_theme_color_override("font_color",IVORY if primary else LIGHT)
	b.add_theme_color_override("font_hover_color",Color.WHITE)
	b.add_theme_color_override("font_pressed_color",IVORY)
	var bg := Color("87382c") if primary else Color("1a2e30")
	if line:
		bg = Color("05151558")
	b.add_theme_stylebox_override("normal",style(bg,Color("cd7853") if primary else Color("5f7269"),line))
	b.add_theme_stylebox_override("hover",style(Color("a34332") if primary else Color("37514c"),GOLD,line))
	b.add_theme_stylebox_override("pressed",style(Color("592d26"),GOLD,line))
	b.pressed.connect(action)
	return b

func frame(parent: Control, area: Rect2) -> Control:
	var p := rect(parent,area,Color("0e1b1dfb"))
	var border := Color("907450")
	for y in [0.,area.size.y-1]:
		rect(p,Rect2(0,y,area.size.x,1),border)
	for x in [0.,area.size.x-1]:
		rect(p,Rect2(x,0,1,area.size.y),border)
	rect(p,Rect2(0,0,6,63),CINNABAR)
	return p

func clean(parent: Node) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()

func stamp(parent: Control, at: Vector2, copy: String) -> void:
	var p := rect(parent,Rect2(at,Vector2(51,55)),CINNABAR)
	p.rotation_degrees = -4.
	var text := words(p,Rect2(2,0,47,55),copy,21,IVORY,HORIZONTAL_ALIGNMENT_CENTER)
	text.add_theme_constant_override("line_spacing",-2)
	for i in [3,47]:
		rect(p,Rect2(i,3,1,49),IVORY)
	for i in [3,51]:
		rect(p,Rect2(3,i,45,1),IVORY)

