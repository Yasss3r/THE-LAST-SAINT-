extends State
## DEAD: collapse, snuff out, fade away. No way out of this state.
## (Enemies come back when the level is reloaded.)

const LINGER := 2.5
const FADE := 1.2

@onready var enemy: Enemy = owner

var _t: float = 0.0


func enter(_previous: StringName, msg: Dictionary) -> void:
	_t = 0.0
	enemy.velocity.x = msg.get("direction", -enemy.facing) * msg.get("knockback", 80.0) * 0.4
	enemy.hitbox.deactivate()
	enemy.set_telegraph(0.0)
	enemy.hurtbox.set_deferred("monitorable", false)
	enemy.play_animation(&"death")
	Fx.play("enemy_death", -2.0)
	Fx.blood(enemy.body_center(), Vector2(msg.get("direction", 1), -0.6), 2.0)
	for light in enemy.find_children("*", "PointLight2D"):
		create_tween().tween_property(light, "energy", 0.0, 0.8)


func physics_update(delta: float) -> void:
	_t += delta
	enemy.velocity.x = move_toward(enemy.velocity.x, 0.0, 300.0 * delta)
	if _t > LINGER:
		enemy.modulate.a = 1.0 - (_t - LINGER) / FADE
		if _t > LINGER + FADE:
			enemy.queue_free()
