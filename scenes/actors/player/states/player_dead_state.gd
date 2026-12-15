extends State
## DEAD: the Wanderer kneels, his sword planted; the Last Vow goes dark and a
## bell tolls. There is no transition out of this state - the level is
## reloaded instead (SceneManager.respawn), so nothing can override the death.

const RESPAWN_DELAY := 3.2

@onready var player: Player = owner

var _t: float = 0.0
var _respawn_requested: bool = false


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_t = 0.0
	_respawn_requested = false
	player.hitbox.deactivate()
	player.hurtbox.set_deferred("monitorable", false)
	player.is_blocking = false
	player.parry_timer = 0.0
	player.sprite.self_modulate.a = 1.0
	player.set_glow(0.0)
	player.velocity.x = 0.0
	player.play_animation(&"death")
	Fx.play("player_death")
	Fx.hit_stop(0.2)
	create_tween().tween_property(player.vow_light, "energy", 0.0, 1.5)


func physics_update(delta: float) -> void:
	_t += delta
	player.apply_gravity(delta)
	player.decelerate(delta)
	if _t >= RESPAWN_DELAY and not _respawn_requested:
		_respawn_requested = true
		SceneManager.respawn()
