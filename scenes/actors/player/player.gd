class_name Player
extends CharacterBody2D
## The Wanderer.
##
## This script is the BODY: physics "verbs" (run, fall, jump), combat helpers,
## and the one function that judges incoming hits (resolve_hit). It never
## decides WHAT he is doing - that is the job of the states under StateMachine:
##   Move, Dodge, Attack, Charge, Guard, Parry, ParryFail, Hurt, Dead, Rise.
## Weapons are data (WeaponData resources), so new weapons never touch this file.

signal died

# --- Tuning -----------------------------------------------------------------
# Units: pixels and seconds. 1 unit = 1 art pixel at 640x360.

@export_group("Run")
@export var max_speed: float = 120.0
@export var ground_acceleration: float = 900.0
@export var ground_deceleration: float = 1400.0
@export var air_acceleration: float = 700.0
@export var air_deceleration: float = 400.0

@export_group("Jump")
@export var jump_height: float = 56.0
@export var time_to_peak: float = 0.38
@export var time_to_land: float = 0.30
@export var max_fall_speed: float = 420.0
@export_range(0.0, 1.0) var jump_cut_multiplier: float = 0.5
@export var coyote_time: float = 0.10
@export var jump_buffer_time: float = 0.12

@export_group("Dodge")
@export var dodge_speed: float = 260.0
@export var dodge_duration: float = 0.22
@export var dodge_iframes: float = 0.15   ## Invulnerable for this long at the START of a dodge.
@export var dodge_cooldown: float = 0.35
@export var backstep_speed: float = 200.0 ## Dodge with no direction held = short backstep.
@export var backstep_duration: float = 0.16

@export_group("Combat")
@export var weapon: WeaponData
@export var input_buffer_time: float = 0.25 ## Attack/dodge pressed this early still counts.
@export var hurt_iframes: float = 0.7      ## Mercy invulnerability after taking a hit.
@export var reparry_cooldown: float = 0.45 ## A new guard press this soon opens no parry window.
@export var combo_grace: float = 0.2       ## After a combo hit ends, the next hit can still follow.
@export var parry_faith: float = 8.0
@export var kill_faith: float = 4.0

# --- Runtime state ------------------------------------------------------------

var facing: int = 1             ## 1 = right, -1 = left.
var invulnerable: bool = false  ## Set by states (dodge i-frames, parry).
var is_blocking: bool = false   ## Set by the Guard state.
var parry_timer: float = 0.0    ## > 0 while the parry window is open.
var air_attack_used: bool = false

var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _dodge_cooldown_timer: float = 0.0
var _attack_buffer: float = 0.0
var _heavy_buffer: float = 0.0
var _dodge_buffer: float = 0.0
var _mercy_timer: float = 0.0
var _parry_cooldown: float = 0.0
var _combo_next: int = 0
var _combo_grace_left: float = 0.0

@onready var visual: Node2D = $Visual
@onready var sprite: AnimatedSprite2D = $Visual/Sprite
@onready var vow_light: PointLight2D = $Visual/VowLight
@onready var state_machine: StateMachine = $StateMachine
@onready var health: HealthComponent = $Health
@onready var faith: FaithComponent = $Faith
@onready var hitbox: Hitbox = $Hitbox
@onready var hurtbox: Hurtbox = $Hurtbox


func _ready() -> void:
	add_to_group("player")
	GameState.apply_to_player(self)
	health.died.connect(_on_died)
	state_machine.setup()


func _physics_process(delta: float) -> void:
	_update_timers(delta)
	state_machine.physics_update(delta)
	move_and_slide()
	visual.scale.x = facing
	if is_on_floor():
		air_attack_used = false


# --- Movement verbs (used by states) -------------------------------------------

func input_direction() -> float:
	return Input.get_axis("move_left", "move_right")


func face_input() -> void:
	var d := input_direction()
	if d != 0.0:
		facing = int(signf(d))


func apply_horizontal_movement(direction: float, delta: float, speed_scale: float = 1.0) -> void:
	var target_speed: float = direction * max_speed * speed_scale
	var rate: float
	if is_on_floor():
		rate = ground_acceleration if direction != 0.0 else ground_deceleration
	else:
		rate = air_acceleration if direction != 0.0 else air_deceleration
	velocity.x = move_toward(velocity.x, target_speed, rate * delta)


func decelerate(delta: float, rate: float = 1400.0) -> void:
	velocity.x = move_toward(velocity.x, 0.0, rate * delta)


func apply_gravity(delta: float) -> void:
	if is_on_floor():
		return
	# Heavier gravity on the way down makes the jump feel weighty, not floaty.
	var gravity: float = _rise_gravity() if velocity.y < 0.0 else _fall_gravity()
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)


## Jumps if a (buffered) press and the (coyote) ground allow it.
func try_jump() -> bool:
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = -2.0 * jump_height / time_to_peak
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
		if not Input.is_action_pressed("jump"):
			velocity.y *= jump_cut_multiplier # buffered tap = short hop
		return true
	return false


## Variable jump height: releasing jump while rising cuts the jump short.
func cut_jump_if_released() -> void:
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= jump_cut_multiplier


# --- Input buffers -----------------------------------------------------------------
# A press is remembered for `input_buffer_time`, so pressing slightly too early
# (during the end of another action) still works. Taking it clears it.

func take_attack() -> bool:
	if _attack_buffer > 0.0:
		_attack_buffer = 0.0
		return true
	return false


func take_heavy() -> bool:
	if _heavy_buffer > 0.0:
		_heavy_buffer = 0.0
		return true
	return false


func take_dodge() -> bool:
	if _dodge_buffer > 0.0 and can_dodge():
		_dodge_buffer = 0.0
		return true
	return false


func has_buffered_attack() -> bool:
	return _attack_buffer > 0.0


func clear_buffers() -> void:
	_attack_buffer = 0.0
	_heavy_buffer = 0.0
	_dodge_buffer = 0.0


## Opens the parry window unless the last one was too recent. Returns true if opened.
func try_open_parry_window() -> bool:
	if _parry_cooldown > 0.0:
		return false
	parry_timer = weapon.parry_window
	_parry_cooldown = reparry_cooldown
	return true


## The Attack state remembers where a light combo stopped; a press within
## `combo_grace` continues it instead of starting over.
func remember_combo(next_index: int) -> void:
	_combo_next = next_index
	_combo_grace_left = combo_grace


func take_combo_index() -> int:
	var i := _combo_next if _combo_grace_left > 0.0 else 0
	_combo_next = 0
	_combo_grace_left = 0.0
	return i


func can_dodge() -> bool:
	return is_on_floor() and _dodge_cooldown_timer <= 0.0


func start_dodge_cooldown() -> void:
	_dodge_cooldown_timer = dodge_cooldown


# --- Animation helpers ---------------------------------------------------------------

## Plays a looping/free-running animation (does nothing if it is already playing).
func play_animation(anim: StringName, speed: float = 1.0) -> void:
	if sprite.animation != anim or not sprite.is_playing():
		sprite.play(anim)
	sprite.speed_scale = speed


## Shows one exact frame: attacks drive their frames from their timing data,
## so the picture can never drift out of sync with the hitbox.
func show_frame(anim: StringName, frame: int) -> void:
	if sprite.animation != anim:
		sprite.animation = anim
	sprite.pause()
	sprite.frame = frame


## Golden glow on the sprite and the Last Vow (charging, parrying).
func set_glow(amount: float) -> void:
	(sprite.material as ShaderMaterial).set_shader_parameter("tint", amount)
	vow_light.energy = 0.7 + amount * 1.6


## Is a living enemy within `distance` px in front? Attacks stop their forward
## lunge then, so the Wanderer plants his feet instead of sliding through.
func enemy_ahead(distance: float) -> bool:
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy.is_dead():
			continue
		var dx := (enemy.global_position.x - global_position.x) * facing
		if dx > -4.0 and dx < distance and absf(enemy.global_position.y - global_position.y) < 40.0:
			return true
	return false


## Centre of the body, in world space (where effects appear).
func body_center() -> Vector2:
	return global_position + Vector2(0, -22)


func is_dead() -> bool:
	return health.is_dead()


# --- Being hit ------------------------------------------------------------------------
# Every incoming hit is judged HERE, in a fixed order:
#   1. invulnerable (dodge i-frames, mercy time)     -> IGNORED
#   2. parry window open + parryable + from the front -> PARRIED
#   3. blocking + blockable + from the front           -> BLOCKED (guard-breakers break it)
#   4. otherwise                                       -> HIT

func resolve_hit(hit: HitData) -> HitData.Result:
	if is_dead() or invulnerable or _mercy_timer > 0.0:
		return HitData.Result.IGNORED
	var from_front := signf(hit.attacker.global_position.x - global_position.x) == facing
	if parry_timer > 0.0 and hit.attack.can_be_parried and from_front:
		_parry_success(hit)
		return HitData.Result.PARRIED
	if is_blocking and hit.attack.can_be_blocked and from_front:
		if hit.attack.breaks_guard:
			_guard_broken(hit)
			return HitData.Result.HIT
		_block(hit)
		return HitData.Result.BLOCKED
	_take_hit(hit, hit.damage, 0.32)
	return HitData.Result.HIT


func _parry_success(hit: HitData) -> void:
	var contact := body_center() + Vector2(facing * 14, -4)
	Fx.play("parry")
	Fx.hit_stop(0.14)
	Fx.shake(0.4)
	Fx.flash(contact, 16.0, Fx.WHITE_HOT, 0.14)
	Fx.ring(contact, 22.0, Fx.GOLD, 0.25)
	Fx.sparks(contact, Vector2(facing, -0.6), 18, true)
	faith.gain(parry_faith)
	Fx.motes(body_center(), Fx.GOLD, 6)
	if hit.attacker.has_method("on_parried"):
		hit.attacker.on_parried(hit.attack.parry_stagger)
	state_machine.transition_to(&"Parry")


func _block(hit: HitData) -> void:
	var contact := body_center() + Vector2(facing * 10, -2)
	health.take_damage(hit.damage * (1.0 - weapon.block_reduction))
	velocity.x = hit.direction * hit.attack.knockback * 0.5
	Fx.play("block")
	Fx.hit_stop(0.05)
	Fx.shake(0.15)
	Fx.sparks(contact, Vector2(facing, -0.4), 8)
	Fx.flash(contact, 7.0)


func _guard_broken(hit: HitData) -> void:
	Fx.play("guard_break")
	Fx.ring(body_center(), 18.0, Fx.IVORY, 0.3)
	_take_hit(hit, hit.damage * 0.6, 0.75)


func _take_hit(hit: HitData, damage: float, stun: float) -> void:
	health.take_damage(damage)
	Fx.play("player_hurt")
	Fx.hit_stop(0.07)
	Fx.shake(0.35)
	Fx.flash_sprite(sprite, 0.15)
	Fx.blood(body_center(), Vector2(hit.direction, -0.5), 0.6)
	if is_dead():
		return # _on_died() takes over
	_mercy_timer = hurt_iframes
	state_machine.transition_to(&"Hurt", {"direction": hit.direction, "knockback": hit.attack.knockback, "stun": stun})


func _on_died() -> void:
	died.emit()
	state_machine.transition_to(&"Dead")


## Called by an enemy when it dies.
func on_enemy_killed() -> void:
	faith.gain(kill_faith)
	Fx.motes(body_center(), Fx.GOLD, 5)


# --- Timers ---------------------------------------------------------------------------

func _update_timers(delta: float) -> void:
	_jump_buffer_timer = maxf(_jump_buffer_timer - delta, 0.0)
	_dodge_cooldown_timer = maxf(_dodge_cooldown_timer - delta, 0.0)
	_attack_buffer = maxf(_attack_buffer - delta, 0.0)
	_heavy_buffer = maxf(_heavy_buffer - delta, 0.0)
	_dodge_buffer = maxf(_dodge_buffer - delta, 0.0)
	parry_timer = maxf(parry_timer - delta, 0.0)
	_parry_cooldown = maxf(_parry_cooldown - delta, 0.0)
	_combo_grace_left = maxf(_combo_grace_left - delta, 0.0)
	if _mercy_timer > 0.0:
		_mercy_timer = maxf(_mercy_timer - delta, 0.0)
		# Blink while mercy-invulnerable, so the player can see it.
		var blink := int(_mercy_timer * 20.0) % 2 == 0 and _mercy_timer > 0.0
		sprite.self_modulate.a = 0.45 if blink else 1.0

	if is_on_floor():
		_coyote_timer = coyote_time
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)

	if Input.is_action_just_pressed("jump"):
		_jump_buffer_timer = jump_buffer_time
	if Input.is_action_just_pressed("attack"):
		_attack_buffer = input_buffer_time
	if Input.is_action_just_pressed("heavy_attack"):
		_heavy_buffer = input_buffer_time
	if Input.is_action_just_pressed("dodge"):
		_dodge_buffer = input_buffer_time


func _rise_gravity() -> float:
	return 2.0 * jump_height / (time_to_peak * time_to_peak)


func _fall_gravity() -> float:
	return 2.0 * jump_height / (time_to_land * time_to_land)
