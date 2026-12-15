extends State
## MOVE: running, jumping, falling - the "free" state. Every action starts here,
## checked in priority order: guard > dodge > attack > heavy > movement.

@onready var player: Player = owner


func enter(_previous: StringName, _msg: Dictionary) -> void:
	player.set_glow(0.0)


func physics_update(delta: float) -> void:
	var direction := player.input_direction()
	player.face_input()
	player.apply_horizontal_movement(direction, delta)
	player.apply_gravity(delta)

	if player.is_on_floor() and Input.is_action_pressed("guard"):
		state_machine.transition_to(&"Guard")
		return
	if player.take_dodge():
		state_machine.transition_to(&"Dodge")
		return
	if player.take_attack():
		if player.is_on_floor():
			var up := Input.is_action_pressed("move_up") and player.weapon.up_attack != null
			state_machine.transition_to(&"Attack", {"kind": &"up" if up else &"light"})
			return
		if not player.air_attack_used and player.weapon.air_attack:
			player.air_attack_used = true
			state_machine.transition_to(&"Attack", {"kind": &"air"})
			return
	if player.is_on_floor() and player.take_heavy():
		state_machine.transition_to(&"Charge")
		return

	player.try_jump()
	player.cut_jump_if_released()
	_animate()


func _animate() -> void:
	if player.is_on_floor():
		if absf(player.velocity.x) > 10.0:
			# Legs keep time with the ground speed (no "ice skating").
			player.play_animation(&"run", clampf(absf(player.velocity.x) / player.max_speed, 0.5, 1.0))
		else:
			player.play_animation(&"idle")
	else:
		player.play_animation(&"jump" if player.velocity.y < 0.0 else &"fall")
