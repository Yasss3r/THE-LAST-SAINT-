class_name Enemy
extends CharacterBody2D
## Shared BODY of every enemy: health, poise, physics verbs, senses, and the
## judging of incoming hits. Like the Player, it never decides what to do -
## its states (Idle, Alert, Chase, Attack, Hurt, Stagger, Dead) do.
## A new enemy = a new scene reusing this script + its own sprites, attack
## data and (if needed) extra states. The Hollow Pilgrim is the first.
##
## POISE: hidden stagger resistance. Every hit wears it down; at zero the enemy
## is STAGGERED (stunned, takes extra damage). Big hits break poise fast, so
## heavy attacks and combo finishers matter. Poise refills if left alone.

signal died(enemy: Enemy)

@export_group("Stats")
@export var max_poise: float = 25.0
@export var poise_regen: float = 10.0      ## Per second, after `poise_regen_delay`.
@export var poise_regen_delay: float = 1.5
@export var stagger_damage_multiplier: float = 1.5 ## Punish window: staggered enemies take more.
@export var stagger_time: float = 1.1      ## How long a poise break stuns.
@export var faith_reward: float = 4.0

@export_group("Movement")
@export var walk_speed: float = 28.0
@export var chase_speed: float = 46.0
@export var acceleration: float = 400.0
@export var gravity: float = 980.0
@export var patrol_range: float = 60.0

@export_group("Senses")
@export var detect_range: float = 150.0
@export var lose_range: float = 280.0
@export var vertical_tolerance: float = 56.0
@export var attack_range: float = 40.0

@export_group("Combat")
@export var attacks: Array[AttackData] = []
@export var attack_cooldown: Vector2 = Vector2(0.9, 1.6) ## Random wait (min, max) between attacks.

var facing: int = 1
var poise: float
var home_x: float
var target: Player
var attack_cooldown_left: float = 0.0

var _poise_delay: float = 0.0

@onready var visual: Node2D = $Visual
@onready var sprite: AnimatedSprite2D = $Visual/Sprite
@onready var health: HealthComponent = $Health
@onready var hitbox: Hitbox = $Hitbox
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var state_machine: StateMachine = $StateMachine


func _ready() -> void:
	add_to_group("enemies")
	home_x = global_position.x
	poise = max_poise
	health.died.connect(_on_died)
	state_machine.setup()


func _physics_process(delta: float) -> void:
	if target == null or not is_instance_valid(target):
		target = get_tree().get_first_node_in_group("player") as Player
	attack_cooldown_left = maxf(attack_cooldown_left - delta, 0.0)
	if _poise_delay > 0.0:
		_poise_delay -= delta
	else:
		poise = minf(poise + poise_regen * delta, max_poise)
	if not is_on_floor():
		velocity.y = minf(velocity.y + gravity * delta, 500.0)
	state_machine.physics_update(delta)
	move_and_slide()
	visual.scale.x = facing


# --- Verbs and senses (used by states) ---------------------------------------------

func move_toward_speed(speed: float, delta: float) -> void:
	velocity.x = move_toward(velocity.x, speed, acceleration * delta)


func target_alive() -> bool:
	return target != null and is_instance_valid(target) and not target.is_dead()


func target_dx() -> float:
	return target.global_position.x - global_position.x


func can_see_target() -> bool:
	if not target_alive():
		return false
	var dx := target_dx()
	var dy := absf(target.global_position.y - global_position.y)
	if dy > vertical_tolerance:
		return false
	# Sees far in front, hears close behind.
	var in_front := signf(dx) == facing
	return absf(dx) < (detect_range if in_front else detect_range * 0.35)


func face_target() -> void:
	if target_alive() and absf(target_dx()) > 2.0:
		facing = int(signf(target_dx()))


func pick_attack() -> AttackData:
	return attacks.pick_random()


func start_attack_cooldown() -> void:
	attack_cooldown_left = randf_range(attack_cooldown.x, attack_cooldown.y)


func play_animation(anim: StringName) -> void:
	if sprite.animation != anim or not sprite.is_playing():
		sprite.play(anim)


func show_frame(anim: StringName, frame: int) -> void:
	if sprite.animation != anim:
		sprite.animation = anim
	sprite.pause()
	sprite.frame = frame


## Crimson warning glow while winding up an attack (the visual telegraph).
func set_telegraph(amount: float) -> void:
	(sprite.material as ShaderMaterial).set_shader_parameter("tint", amount)


func body_center() -> Vector2:
	return global_position + Vector2(0, -24)


func is_dead() -> bool:
	return health.is_dead()


# --- Being hit ------------------------------------------------------------------------

func resolve_hit(hit: HitData) -> HitData.Result:
	if is_dead():
		return HitData.Result.IGNORED
	var staggered := state_machine.is_in(&"Stagger")
	var damage := hit.damage * (stagger_damage_multiplier if staggered else 1.0)
	health.take_damage(damage)
	poise -= hit.attack.poise_damage
	_poise_delay = poise_regen_delay
	_hit_feedback(hit, staggered)

	if is_dead():
		state_machine.transition_to(&"Dead", {"direction": hit.direction, "knockback": hit.attack.knockback})
	elif poise <= 0.0:
		poise = max_poise
		state_machine.transition_to(&"Stagger", {"direction": hit.direction,
				"knockback": hit.attack.knockback, "time": stagger_time})
		Fx.ring(body_center(), 16.0, Fx.IVORY, 0.25)
	elif not staggered and not _is_armored():
		state_machine.transition_to(&"Hurt", {"direction": hit.direction, "knockback": hit.attack.knockback})
	return HitData.Result.HIT


## Called by the player when he parries one of our attacks.
func on_parried(time: float) -> void:
	if is_dead():
		return
	poise = max_poise
	state_machine.transition_to(&"Stagger", {"direction": -facing, "knockback": 90.0, "time": time})


## Armour: attacks marked `armor` can't be interrupted during startup/active -
## only by breaking poise. This is what makes the heavy attacks important.
func _is_armored() -> bool:
	if not state_machine.is_in(&"Attack"):
		return false
	return state_machine.current_state.call(&"is_armored")


func _hit_feedback(hit: HitData, staggered: bool) -> void:
	var heavy := hit.attack.heavy_feedback or staggered
	var contact := body_center() + Vector2(-hit.direction * 6, randf_range(-6, 4))
	Fx.play("hit_heavy" if heavy else "hit_flesh", -1.0)
	Fx.hit_stop(hit.attack.hit_stop * (1.4 if staggered else 1.0))
	Fx.shake(hit.attack.shake)
	Fx.flash_sprite(sprite, 0.12)
	Fx.flash(contact, 12.0 if heavy else 8.0)
	Fx.blood(contact, Vector2(hit.direction, -0.35), 1.4 if heavy else 0.8)


func _on_died() -> void:
	died.emit(self)
	if target_alive():
		target.on_enemy_killed()
