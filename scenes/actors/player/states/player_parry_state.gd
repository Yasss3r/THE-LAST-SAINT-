extends State
## PARRY (success): the deflection. Briefly invulnerable; pressing attack during
## it (or just after) unleashes the RIPOSTE - the counterattack against the
## staggered enemy. The Last Vow flares: a parry is an act of faith.

const DURATION := 0.34
const FRAME_TIME := DURATION / 4.0
const COUNTER_WINDOW := 0.25 ## Extra time after the animation to start the riposte.

@onready var player: Player = owner

var _t: float = 0.0


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_t = 0.0
	player.invulnerable = true
	player.velocity.x = -player.facing * 40.0
	player.set_glow(0.6)
	player.show_frame(&"parry", 0)


func physics_update(delta: float) -> void:
	_t += delta
	player.apply_gravity(delta)
	player.decelerate(delta, 400.0)
	player.show_frame(&"parry", mini(int(_t / FRAME_TIME), 3))
	player.set_glow(maxf(0.6 - 0.6 * _t / DURATION, 0.0))
	if _t > 0.08 and player.take_attack() and player.weapon.counter_attack:
		state_machine.transition_to(&"Attack", {"kind": &"counter"})
		return
	if _t >= DURATION + COUNTER_WINDOW:
		state_machine.transition_to(&"Move")
	elif _t >= DURATION:
		player.invulnerable = false
		if player.input_direction() != 0.0 or player.take_dodge():
			state_machine.transition_to(&"Move")


func exit() -> void:
	player.invulnerable = false
	player.set_glow(0.0)
