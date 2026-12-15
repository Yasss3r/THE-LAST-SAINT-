extends State
## DODGE: a short committed burst. With a direction held: a forward dash in that
## direction. With no direction: a backstep, still facing the enemy.
## Invulnerable only during the first part (dodge_iframes) - timing matters.
## Pressing attack late in the dodge chains into the dodge attack (a thrust).

@onready var player: Player = owner

var _time: float = 0.0
var _duration: float = 0.0
var _speed: float = 0.0
var _backstep: bool = false
var _attack_queued: bool = false


func enter(_previous: StringName, _msg: Dictionary) -> void:
	var direction := player.input_direction()
	_backstep = direction == 0.0
	if _backstep:
		_speed = -player.facing * player.backstep_speed
		_duration = player.backstep_duration
		player.play_animation(&"backstep")
	else:
		player.facing = int(signf(direction))
		_speed = player.facing * player.dodge_speed
		_duration = player.dodge_duration
		player.play_animation(&"dodge")
	_time = 0.0
	_attack_queued = false
	player.invulnerable = true
	player.clear_buffers()
	Fx.play("dodge", -4.0)
	Fx.dust(player.global_position + Vector2(-player.facing * 6, -2), 6)


func physics_update(delta: float) -> void:
	_time += delta
	player.velocity.x = _speed
	player.apply_gravity(delta) # dodging off a ledge still falls
	if _time >= player.dodge_iframes:
		player.invulnerable = false
	if _time > _duration * 0.4 and player.take_attack() and player.weapon.dodge_attack:
		_attack_queued = true
	if _time >= _duration:
		if _attack_queued and player.is_on_floor():
			state_machine.transition_to(&"Attack", {"kind": &"dodge"})
		else:
			state_machine.transition_to(&"Move")


func exit() -> void:
	player.invulnerable = false
	player.start_dodge_cooldown()
	player.velocity.x = clampf(player.velocity.x, -player.max_speed, player.max_speed)
