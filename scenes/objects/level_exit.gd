class_name LevelExit
extends Area2D
## An invisible zone at the edge of a level. When the player walks into it,
## the SceneManager takes him to `target_level`, at the Marker2D `target_spawn`.

@export_file("*.tscn") var target_level: String
@export var target_spawn: StringName = &"left"


func _ready() -> void:
	# Signals: Area2D *emits* body_entered when a physics body enters it.
	# We *connect* that signal to our own function, which then runs automatically.
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player and target_level != "":
		SceneManager.change_level(target_level, target_spawn)
