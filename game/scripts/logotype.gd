extends Control
## Original brush lettering, in five 100-unit squares.
const STROKES := [
	[[10,23,78,15,90,16],[51,4,48,36],[17,39,17,67,15,91],[17,39,80,32,85,35,84,81,80,94,66,83],[31,43,39,51],[61,39,53,52],[27,56,67,51],[24,70,68,64],[47,56,48,89]],
	[[34,5,23,23,4,39],[23,23,22,50],[49,4,46,31,49,42,61,45,82,42,88,38,86,25],[76,10,60,22,33,35],[8,68,72,59,91,60],[48,49,49,76,47,98]],
	[[20,12,23,51],[20,12,77,6,81,9,76,50],[27,29,73,23],[22,49,75,44],[49,13,48,82],[15,67,68,60,81,61],[5,88,74,81,94,83]],
	[[6,57,25,52,80,31,96,31],[39,7,41,14,40,66,44,80,57,83,81,80,89,75,87,55]],
	[[23,10,25,35],[24,10,74,5,78,8,72,30],[24,34,75,29],[7,52,65,44,93,44],[36,50,29,67,73,60,76,63,68,83,57,94,42,83]]
]

func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1991
	for i in STROKES.size():
		var offset := Vector2(i*95,[2,0,4,-1,3][i])
		for path in STROKES[i]:
			var a := Vector2(path[0],path[1])
			var coords := PackedVector2Array()
			for k in range(2,path.size(),2):
				var b := Vector2(path[k],path[k+1])
				var n := maxi(int(a.distance_to(b)),3)
				for j in n:
					coords.append(a.lerp(b,float(j)/n))
				a = b
			var width := rng.randf_range(5.7,8.6)
			var prev: Vector2
			for j in coords.size():
				var t := float(j)/coords.size()
				var p := coords[j]
				p.x += (.5-p.y/100.)*5.8
				p = offset + p
				var thick := (1.-.8*pow(t,6))*width*(.78+.26*sin(t*4.)) + rng.randf_range(-.95,.94)
				if j>0:
					draw_line(prev,p,Color("f2e4c3"),thick,true)
					if rng.randf()<.34:
						draw_circle(p+Vector2.from_angle(rng.randf()*TAU)*thick*.6,rng.randf_range(.29,.84),Color("ebd0a394"))
				prev = p

