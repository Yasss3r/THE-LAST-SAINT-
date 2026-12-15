extends State
## ATTACK: the same three phases as the player's attacks, driven by AttackData.
## STARTUP is the TELEGRAPH: a sound cue, a crimson glow building on the body,
## and a long wind-up - long enough to react with a parry or a dodge.
## RECOVERY is the punish window: the enemy is stuck and open.

enum Phase { STARTUP, ACTIVE, RECOVERY }

@onready var enemy: Enemy = owner

var attack: AttackData
var phase: Phase = Phase.STARTUP
var _t: float = 0.0


func enter(_previous: StringName, _msg: Dictionary) -> void:
	attack = enemy.pick_attack()
	phase = Phase.STARTUP
	_t = 0.0
	enemy.face_target()
	enemy.velocity.x = 0.0
	enemy.show_frame(attack.animation, 0)
	Fx.play("telegraph", -2.0)


func physics_update(delta: float) -> void:
	_t += delta
	match phase:
		Phase.STARTUP:
			enemy.move_toward_speed(0.0, delta)
			enemy.show_frame(attack.animation, 0 if _t < attack.startup * 0.5 else 1)
			# The glow builds slowly, then pulses in the last moments: "NOW".
			var k := clampf(_t / attack.startup, 0.0, 1.0)
			var pulse := 0.15 * sin(_t * 30.0) if k > 0.7 else 0.0
			enemy.set_telegraph(k * k * 0.55 + pulse)
			if _t >= attack.startup:
				phase = Phase.ACTIVE
				enemy.set_telegraph(0.0)
				enemy.hitbox.activate(attack, enemy, enemy.facing)
				enemy.velocity.x = enemy.facing * attack.lunge_speed
				Fx.play("swing_heavy", -3.0)
				Fx.slash(enemy.body_center(), enemy.facing, attack, Fx.CRIMSON.lightened(0.25))
		Phase.ACTIVE:
			enemy.show_frame(attack.animation, 2 if _t < attack.startup + attack.active * 0.5 else 3)
			if _t >= attack.startup + attack.active:
				phase = Phase.RECOVERY
				enemy.hitbox.deactivate()
				if attack.heavy_feedback:
					Fx.dust(enemy.global_position + Vector2(enemy.facing * 34, 0), 8)
					Fx.shake(0.1)
		Phase.RECOVERY:
			enemy.move_toward_speed(0.0, delta)
			var into := _t - attack.startup - attack.active
			enemy.show_frame(attack.animation, 4 if into < attack.recovery * 0.6 else 5)
			if into >= attack.recovery:
				state_machine.transition_to(&"Chase")


func exit() -> void:
	enemy.hitbox.deactivate()
	enemy.set_telegraph(0.0)
	enemy.start_attack_cooldown()


func is_armored() -> bool:
	return attack != null and attack.armor and phase != Phase.RECOVERY
