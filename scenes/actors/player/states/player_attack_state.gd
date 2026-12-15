extends State
## ATTACK: plays ONE AttackData through its three phases:
##   STARTUP (wind-up, frames 0-1) -> ACTIVE (hitbox on, frames 2-3) -> RECOVERY (frames 4-5).
## The attack's numbers come from the weapon (data), not from this script.
##
## Rules:
## - Combo: an attack press buffered during the previous swing starts the next
##   hit of the light combo once `combo_ready` seconds of recovery have passed.
## - The finisher ends the chain: presses during it are discarded (no infinite combos).
## - Interruptions: recovery can be cancelled into a dodge (if the attack allows)
##   or a guard, after `combo_ready`. Startup and active can't be cancelled:
##   pressing attack is a commitment.
## - Being hit interrupts any attack (the player has no armour).

enum Phase { STARTUP, ACTIVE, RECOVERY }

@onready var player: Player = owner

var attack: AttackData
var kind: StringName = &"light"
var combo_index: int = 0
var phase: Phase = Phase.STARTUP
var _t: float = 0.0


func enter(_previous: StringName, msg: Dictionary) -> void:
	kind = msg.get("kind", &"light")
	combo_index = player.take_combo_index() if kind == &"light" else 0
	var w := player.weapon
	match kind:
		&"light": attack = w.light_combo[combo_index]
		&"up": attack = w.up_attack
		&"air": attack = w.air_attack
		&"heavy": attack = w.heavy_attack
		&"charged": attack = w.charged_attack
		&"counter": attack = w.counter_attack
		&"dodge": attack = w.dodge_attack
	_start(attack)


func _start(a: AttackData) -> void:
	attack = a
	phase = Phase.STARTUP
	_t = 0.0
	player.face_input() # directional: you may turn around as the swing starts
	player.show_frame(attack.animation, 0)


func physics_update(delta: float) -> void:
	_t += delta
	_move(delta)

	match phase:
		Phase.STARTUP:
			player.show_frame(attack.animation, 0 if _t < attack.startup * 0.5 else 1)
			if _t >= attack.startup:
				_begin_active()
		Phase.ACTIVE:
			player.show_frame(attack.animation, 2 if _t < attack.startup + attack.active * 0.5 else 3)
			if _t >= attack.startup + attack.active:
				phase = Phase.RECOVERY
				player.hitbox.deactivate()
		Phase.RECOVERY:
			var into := _t - attack.startup - attack.active
			player.show_frame(attack.animation, 4 if into < attack.recovery * 0.5 else 5)
			if _try_chain(into):
				return
			if into >= attack.recovery:
				state_machine.transition_to(&"Move")


func _begin_active() -> void:
	phase = Phase.ACTIVE
	var w := player.weapon
	player.hitbox.activate(attack, player, player.facing)
	var heavy := attack.heavy_feedback
	Fx.play("swing_heavy" if heavy else "swing_light", -2.0)
	Fx.slash(player.body_center(), player.facing, attack, w.heavy_trail_color if heavy else w.trail_color)
	if kind == &"charged":
		# The ground-breaker: the blade splits the floor whether or not it hits anyone.
		var ground := player.global_position + Vector2(player.facing * 22, 0)
		Fx.play("ground_slam")
		Fx.shake(0.6)
		Fx.dust(ground, 18, true)
		Fx.ring(ground + Vector2(0, -4), 34.0, Fx.GOLD, 0.35, 3.0)
	elif heavy and player.is_on_floor():
		Fx.dust(player.global_position + Vector2(player.facing * 18, 0), 8)


## The step forward that gives attacks their weight; air attacks keep momentum.
func _move(delta: float) -> void:
	player.apply_gravity(delta)
	if not player.is_on_floor():
		player.velocity.x = move_toward(player.velocity.x, 0.0, 200.0 * delta)
	elif phase == Phase.RECOVERY:
		player.decelerate(delta, 900.0)
	elif player.enemy_ahead(24.0):
		player.velocity.x = 0.0 # plant the feet: don't slide through the target
	else:
		player.velocity.x = player.facing * attack.lunge_speed


## Combo, cancels and the finisher lockout. Returns true if it left the state.
func _try_chain(into: float) -> bool:
	if into < attack.combo_ready:
		return false
	if attack.can_dodge_cancel and player.take_dodge():
		state_machine.transition_to(&"Dodge")
		return true
	if player.is_on_floor() and Input.is_action_just_pressed("guard"):
		state_machine.transition_to(&"Guard")
		return true
	if kind == &"light" and player.is_on_floor():
		if combo_index + 1 < player.weapon.light_combo.size() and player.take_attack():
			combo_index += 1
			_start(player.weapon.light_combo[combo_index])
			return true
		if player.take_heavy():
			state_machine.transition_to(&"Charge") # light combo -> heavy finisher
			return true
	return false


func exit() -> void:
	player.hitbox.deactivate()
	if kind != &"light":
		return
	if combo_index == player.weapon.light_combo.size() - 1:
		player.clear_buffers() # presses during the finisher don't start a new chain
	elif phase == Phase.RECOVERY:
		player.remember_combo(combo_index + 1) # a slightly late press still continues


func is_in_recovery() -> bool:
	return phase == Phase.RECOVERY
