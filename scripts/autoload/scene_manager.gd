extends CanvasLayer
## SceneManager: a global "autoload" (one instance, always alive, reachable from
## any script as `SceneManager`). It changes levels with a fade to black,
## remembers where the player should appear in the new level, and shows the
## area's title card.

const FADE_COLOR := Color(0.078, 0.075, 0.086) # charcoal black
const FADE_TIME := 0.4

var _fade: ColorRect
var _title: Label
var _busy: bool = false
var _pending_spawn: StringName = &""
var _last_spawn: StringName = &"left" ## Where the player entered the current level.
var _title_tween: Tween


func _ready() -> void:
	layer = 100 # draw above everything in the game
	process_mode = Node.PROCESS_MODE_ALWAYS

	_fade = ColorRect.new()
	_fade.color = Color(FADE_COLOR, 0.0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fade)

	_title = Label.new()
	_title.set_anchors_preset(Control.PRESET_FULL_RECT)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_title.position.y = -70
	_title.add_theme_font_size_override("font_size", 16)
	_title.add_theme_color_override("font_color", Color(0.85, 0.81, 0.72))     # dirty ivory
	_title.add_theme_color_override("font_outline_color", FADE_COLOR)
	_title.add_theme_constant_override("outline_size", 4)
	_title.modulate.a = 0.0
	add_child(_title)


## Fade out, swap the level, fade back in. `spawn` names a Marker2D inside the
## new level's "Spawns" node (for example &"left" or &"right").
func change_level(level_path: String, spawn: StringName) -> void:
	if _busy:
		return # ignore a second exit touched during the fade
	_busy = true

	var fade_out := create_tween()
	fade_out.tween_property(_fade, "color:a", 1.0, FADE_TIME)
	await fade_out.finished

	_pending_spawn = spawn
	_last_spawn = spawn
	Fx.clear_hit_stop() # never carry a hit-stop into the next level
	get_tree().change_scene_to_file(level_path)
	# The new scene is added on the next frame; wait for it to run _ready().
	await get_tree().process_frame
	await get_tree().process_frame

	var fade_in := create_tween()
	fade_in.tween_property(_fade, "color:a", 0.0, FADE_TIME)
	await fade_in.finished
	_busy = false


## After the player dies: reload the current level, at the edge where he came in.
## (Stage 7 replaces this with "respawn at the last checkpoint".)
func respawn() -> void:
	GameState.prepare_respawn()
	change_level(get_tree().current_scene.scene_file_path, _last_spawn)


## Called by a level when it starts. Returns the spawn name once, then forgets it.
func take_pending_spawn() -> StringName:
	var spawn := _pending_spawn
	_pending_spawn = &""
	return spawn


## Shows the area name in the middle of the screen, then fades it away.
func show_title(text: String) -> void:
	_title.text = text.to_upper()
	if _title_tween:
		_title_tween.kill()
	_title_tween = create_tween()
	_title_tween.tween_property(_title, "modulate:a", 1.0, 0.8).set_delay(0.3)
	_title_tween.tween_interval(1.6)
	_title_tween.tween_property(_title, "modulate:a", 0.0, 1.0)
