extends CanvasLayer
## Runtime identity shared by the campus scene and subsystem previews.
## The launcher supplies the checkout revision. Godot/editor runs fall back to
## the project version and an explicit editor label.

const REVISION_FALLBACK := "editor"
const STATE_FALLBACK := "unknown"

func _ready() -> void:
	var args := Array(OS.get_cmdline_user_args())
	var version := str(ProjectSettings.get_setting("application/config/version", "unknown"))
	var revision := _argument(args, "--build-revision=", REVISION_FALLBACK)
	var state := _argument(args, "--build-state=", STATE_FALLBACK)
	var mode := "headless" if DisplayServer.get_name() == "headless" else "runtime"
	var identity := "HITWH v%s · src %s · %s · %s" % [version, revision, state, mode]
	print(identity)
	if DisplayServer.get_name() == "headless":
		return
	_build_overlay(identity)

func _argument(args: Array, prefix: String, fallback: String) -> String:
	for raw in args:
		var value := str(raw)
		if value.begins_with(prefix):
			return value.trim_prefix(prefix)
	return fallback

func _build_overlay(identity: String) -> void:
	layer = 100
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	var backdrop := ColorRect.new()
	backdrop.color = Color("102f33d9")
	backdrop.anchor_left = .5
	backdrop.anchor_right = .5
	backdrop.offset_left = -225
	backdrop.offset_right = 225
	backdrop.offset_top = 10
	backdrop.offset_bottom = 38
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(backdrop)

	var label := Label.new()
	label.text = identity
	label.anchor_left = .5
	label.anchor_right = .5
	label.offset_left = -218
	label.offset_right = 218
	label.offset_top = 13
	label.offset_bottom = 36
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_color_override("font_color", Color("fffaf0"))
	label.add_theme_font_size_override("font_size", 12)
	root.add_child(label)
