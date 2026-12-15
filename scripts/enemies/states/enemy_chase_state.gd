extends State
## CHASE: close the distance. In range with the cooldown ready -> Attack.
## In range but waiting -> hold position (it doesn't hug the player).
## Player too far, dead, or on another level of the terrain -> give up (Idle).

@onready var enemy: Enemy = owner


func physics_update(delta: float) -> void:
	if not enemy.target_alive():
		state_machine.transition_to(&"Idle")
		return
	var dx := enemy.target_dx()
	var dy := absf(enemy.target.global_position.y - enemy.global_position.y)
	if absf(dx) > enemy.lose_range or dy > enemy.vertical_tolerance * 2.0:
		enemy.home_x = enemy.global_position.x
		state_machine.transition_to(&"Idle")
		return

	enemy.face_target()
	if absf(dx) <= enemy.attack_range:
		enemy.move_toward_speed(0.0, delta)
		enemy.play_animation(&"idle")
		if enemy.attack_cooldown_left <= 0.0 and dy < enemy.vertical_tolerance:
			state_machine.transition_to(&"Attack")
		return
	enemy.move_toward_speed(enemy.facing * enemy.chase_speed, delta)
	enemy.play_animation(&"walk")
