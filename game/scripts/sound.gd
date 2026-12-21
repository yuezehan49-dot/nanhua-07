extends Node

const SAMPLES := ["rain_ambience","footstep_terrazzo","door_creak","bell_echo","click_switch","unlock_mechanism","error_clunk",
	"heartbeat","ghost_opera","ghost_wet_step","paper_rustle","power_trip","radio_static","wardrobe_door",
	"door_knock","jumpscare_sting","talisman_banish","broadcast","tape","sos"]
var tracks: Dictionary = {}
var rain: AudioStreamPlayer

func _ready() -> void:
	for key in SAMPLES:
		var track := AudioStreamPlayer.new()
		var folder := "voice" if key in ["broadcast","tape","sos"] else "audio"
		track.stream = load("res://assets/"+folder+"/"+key+".wav")
		track.max_polyphony = 4
		add_child(track)
		tracks[key] = track
	rain = tracks.rain_ambience
	rain.volume_db = -13
	if AudioServer.get_driver_name() != "Dummy":
		rain.play()

func play(id: int, db := -7., rate := 1.) -> void:
	var sound: AudioStreamPlayer = tracks[SAMPLES[id]]
	sound.volume_db = db
	sound.pitch_scale = rate
	if AudioServer.get_driver_name() != "Dummy":
		sound.play()

func weather(db: float, duration := 1.4) -> void:
	create_tween().tween_property(rain,"volume_db",db,duration)

func _exit_tree() -> void:
	for s in tracks.values():
		s.stop()

func fx(id: String, db := -7., pitch := 1.) -> void:
	var s: AudioStreamPlayer = tracks[id]
	s.volume_db = db
	s.pitch_scale = pitch
	if AudioServer.get_driver_name()!="Dummy":
		if s.stream.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.playing: return
		s.play()

func pulse(danger: float) -> void:
	if danger<.02:
		tracks.heartbeat.stop()
	else:
		fx("heartbeat",lerpf(-30,-3,danger),lerpf(65,145,danger)/80.)

func positional(parent: Node3D, id: String, db: float) -> AudioStreamPlayer3D:
	var s := AudioStreamPlayer3D.new()
	s.stream = tracks[id].stream
	s.unit_size = 2.8
	s.max_distance = 14
	s.volume_db = db
	parent.add_child(s)
	return s
