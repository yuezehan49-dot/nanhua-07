@tool
extends Theme

func _init() -> void:
	var chinese := SystemFont.new()
	chinese.font_names = PackedStringArray(["PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", "WenQuanYi Micro Hei"])
	default_font = chinese
