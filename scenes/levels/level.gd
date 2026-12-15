class_name Level
extends Node2D
## Shared script for every level (room) of the game. It:
##  - fits the camera to the level's size,
##  - puts the player at the right spawn point when arriving from another level,
##  - shows the area's title card,
##  - adds the HUD and connects it to the player,
##  - after a death, makes the Wanderer rise again.
## Each level scene needs: a "Player" instance and a "Spawns" node with Marker2D children.

const HUD_SCENE := preload("res://scenes/ui/hud.tscn")

@export var level_title: String = ""
@export var level_size: Vector2i = Vector2i(1600, 360)

@onready var _player: Player = $Player


func _ready() -> void:
	var hud: HUD = HUD_SCENE.instantiate()
	add_child(hud)
	hud.bind(_player)
	if GameState.respawning:
		GameState.respawning = false
		_player.state_machine.transition_to(&"Rise")

	var cam: Camera2D = _player.get_node("Camera2D")
	cam.limit_left = 0
	cam.limit_top = 0
	cam.limit_right = level_size.x
	cam.limit_bottom = level_size.y

	var spawn_name: StringName = SceneManager.take_pending_spawn()
	if spawn_name != &"":
		var marker := get_node_or_null(NodePath("Spawns/" + String(spawn_name))) as Marker2D
		if marker:
			_player.global_position = marker.global_position
			# Arriving on the right edge means he walked in going left.
			_player.facing = -1 if spawn_name == &"right" else 1
	# Snap the camera onto the player instead of sliding from the old position.
	cam.reset_smoothing.call_deferred()

	if level_title != "":
		SceneManager.show_title(level_title)
