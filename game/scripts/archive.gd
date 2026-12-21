extends RefCounted
## Scene hand-off and one atomic checkpoint. Test runners use a separate slot.
const TITLES = ["","第一章    /    井底有声","第二章    /    四零三借火","第三章    /    潮落归港"]
const TIMES = ["","01:12","01:55","02:30"]
static var path := "user://nanhua_07_v2.save"
static var pending := {}
static var automated := false

static func scene(ch: int) -> String:
	return "res://scenes/Chapter%02d.tscn"%ch

static func fresh(ch: int) -> Dictionary:
	var data := {"v":2, "chapter":ch, "flags":{}, "items":[0,0,0,0,0], "clues":[], "solved":[], "charge":100.0}
	# Chapter select is a self-contained start based on a cooperative earlier run.
	if ch>=2:
		data.clues = range(1,11)
		data.solved = [1,2,3]
		data.flags = {"trust":1,"warned":true,"lin1":1,"liang2":1}
		data.items = [0,1,0,0,1]
	if ch==3:
		data.clues = range(1,17)
		data.items = [0,2,3,0,1]
		data.flags.hint = true
	return data

static func read() -> Dictionary:
	if not FileAccess.file_exists(path): return {}
	var file := FileAccess.open(path,FileAccess.READ)
	if not file: return {}
	var d = file.get_var(false)
	if d is Dictionary and d.get("v")==2 and d.get("chapter") in [1,2,3] and d.get("items",[]).size()==5 and d.has_all(["clues","flags","charge","solved"]):
		return d
	return {}

static func save(data: Dictionary) -> bool:
	var file := FileAccess.open(path+".tmp",FileAccess.WRITE)
	if not file: return false
	file.store_var(data)
	file.flush()
	var ok := file.get_error()==OK
	file.close()
	return ok and DirAccess.rename_absolute(ProjectSettings.globalize_path(path+".tmp"),ProjectSettings.globalize_path(path))==OK
