extends SceneTree
## Repeatable native viewport captures. No image composition or post-processing.
const Archive = preload("res://scripts/archive.gd")
var ui
var player
var level
var folder := ProjectSettings.globalize_path("res://../docs/")

func _initialize() -> void:
	Archive.path = "user://photo_session.tmp"
	Archive.automated = true
	run.call_deferred()

func snap(id: String) -> void:
	for i in 9: await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	print(id," ",shot.get_size())
	if shot.get_size()!=Vector2i(1280,720) or shot.save_png(folder+"v2_screenshot_"+id+".png")!=OK:
		quit(1)

func enter(ch: int) -> void:
	Archive.pending = Archive.fresh(ch)
	change_scene_to_file(Archive.scene(ch))
	await scene_changed
	ui = current_scene.get_node("Canvas/Interface")
	level = ui.level
	player = ui.player
	while ui.mode=="card": await process_frame
	if ui.ai: ui.ai.grace = 100.
	ui.caption_time = 0.

func point(at: Vector3, to: Vector3, fov: float) -> void:
	player.position = at
	player.velocity = Vector3.ZERO
	player.camera.fov = fov
	player.face(to)
	ui.caption_time = 0.

func run() -> void:
	Archive.save(Archive.fresh(2))
	change_scene_to_file("res://scenes/MainMenu.tscn")
	await scene_changed
	await create_timer(1.1).timeout
	await snap("menu")
	await enter(1)
	point(Vector3(-1.56,.01,1.12),level.lin.position+Vector3.UP*1.32,54)
	ui.interact(player.target())
	if ui.mode!="talk": quit(1); return
	await snap("npc")
	await enter(2)
	ui.talk("lin2")
	ui.answer(0)
	ui.resume()
	ui.interact("keydoor")
	ui.interact("fuseA")
	ui.interact("fuseB")
	ui.interact("sos")
	ui.resume()
	for i in 3: ui.interact("panel2")
	level.blackout(false,false)
	ui.caption_time = 0.
	point(Vector3(4.39,.01,1.38),Vector3(7.22,1.27,1.27),57)
	ui.ai.set_state("PATROL")
	ui.ai.grace = 0.
	ui.ai.water.position = Vector3(6.65,0,1.31)
	ui.ai.water.rotation.y = -PI/2
	player.flashlight.show()
	await create_timer(.55).timeout
	ui.set_physics_process(false)
	if ui.mode!="" or not ui.hud.visible: quit(1); return
	await snap("monster")
	ui.set_physics_process(true)
	ui.ai.reset()
	ui.ai.grace = 100.
	player.flashlight.hide()
	point(Vector3(7.87,.01,-.89),Vector3(7.53,1.16,-4.46),53)
	ui.ai.child.rotation.y = -.36
	await create_timer(.7).timeout
	await snap("403")
	await enter(3)
	ui.interact("tablet")
	ui.interact("hammer")
	point(Vector3(-4.49,-9.97,21.29),Vector3(-2.97,-8.49,26.14),61)
	await snap("underground")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Archive.path))
	quit()
