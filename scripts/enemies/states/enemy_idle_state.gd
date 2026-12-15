extends State
## IDLE / PATROL: wander slowly around the spawn point, pausing at each end.
## Turns back at walls. Spotting the player -> Alert.

@onready var enemy: Enemy = owner

var _pause: float = 0.0
var _goal_x: float = 0.0


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_pause = randf_range(0.5, 1.5)
	_goal_x = enemy.home_x
	enemy.set_telegraph(0.0)


func physics_update(delta: float) -> void:
	if enemy.can_see_target():
		state_machine.transition_to(&"Alert")
		return
	if _pause > 0.0:
		_pause -= delta
		enemy.move_toward_speed(0.0, delta)
		enemy.play_animation(&"idle")
		if _pause <= 0.0:
			_goal_x = enemy.home_x + randf_range(-enemy.patrol_range, enemy.patrol_range)
		return
	var dx := _goal_x - enemy.global_position.x
	if absf(dx) < 4.0 or enemy.is_on_wall():
		_pause = randf_range(1.0, 2.2)
		if enemy.is_on_wall():
			enemy.facing = -enemy.facing
		return
	enemy.facing = int(signf(dx))
	enemy.move_toward_speed(enemy.facing * enemy.walk_speed, delta)
	enemy.play_animation(&"walk")
