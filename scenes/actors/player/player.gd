class_name Player
extends CharacterBody2D
## The wanderer: the player character.
##
## Movement (Stage 2) + animation selection (Stage 3). Combat and health come
## in Stage 4. Every tuning value is an @export, so you can
## adjust it in the Inspector, even while the game is running.

# --- Tuning -----------------------------------------------------------------
# Units: pixels and seconds. The base resolution is 640x360, so 1 unit = 1 art pixel.

@export_group("Run")
@export var max_speed: float = 120.0           ## Top horizontal speed (px/s).
@export var ground_acceleration: float = 900.0 ## How fast he reaches top speed on the ground.
@export var ground_deceleration: float = 1400.0 ## How fast he stops when no key is held.
@export var air_acceleration: float = 700.0    ## Steering control while airborne.
@export var air_deceleration: float = 400.0    ## Lower than on the ground, so jumps keep momentum.

@export_group("Jump")
@export var jump_height: float = 56.0          ## Apex height of a full jump (px).
@export var time_to_peak: float = 0.38         ## Seconds from take-off to the apex.
@export var time_to_land: float = 0.30         ## Seconds from the apex back to take-off height.
@export var max_fall_speed: float = 420.0      ## Terminal velocity (px/s).
@export_range(0.0, 1.0) var jump_cut_multiplier: float = 0.5 ## Upward speed kept when jump is released early.
@export var coyote_time: float = 0.10          ## Grace period to jump after leaving a ledge.
@export var jump_buffer_time: float = 0.12     ## A jump pressed this long before landing still counts.

@export_group("Dodge")
@export var dodge_speed: float = 260.0
@export var dodge_duration: float = 0.22
@export var dodge_cooldown: float = 0.35

# --- State --------------------------------------------------------------------

enum State { NORMAL, DODGE }

var state: State = State.NORMAL
var facing: int = 1 ## 1 = right, -1 = left.

var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _dodge_timer: float = 0.0
var _dodge_cooldown_timer: float = 0.0

@onready var _visual: Node2D = $Visual
@onready var _sprite: AnimatedSprite2D = $Visual/Sprite


func _physics_process(delta: float) -> void:
	_update_timers(delta)

	match state:
		State.NORMAL:
			_process_normal(delta)
		State.DODGE:
			_process_dodge(delta)

	move_and_slide()
	_visual.scale.x = facing
	_update_animation()


# --- States -----------------------------------------------------------------

func _process_normal(delta: float) -> void:
	var direction: float = Input.get_axis("move_left", "move_right")
	if direction != 0.0:
		facing = int(signf(direction))

	_apply_horizontal_movement(direction, delta)
	_apply_gravity(delta)
	_try_jump()

	# Variable jump height: releasing jump while rising cuts the jump short.
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= jump_cut_multiplier

	if Input.is_action_just_pressed("dodge") and is_on_floor() and _dodge_cooldown_timer <= 0.0:
		_start_dodge()


func _process_dodge(delta: float) -> void:
	_dodge_timer -= delta
	velocity.x = facing * dodge_speed
	_apply_gravity(delta) # Dodging off a ledge still falls.

	if _dodge_timer <= 0.0:
		state = State.NORMAL
		_dodge_cooldown_timer = dodge_cooldown
		velocity.x = clampf(velocity.x, -max_speed, max_speed)


# --- Animation --------------------------------------------------------------

## Picks the animation from the CURRENT physics state. The movement code never
## touches animations: it changes state/velocity, and this reads the result.
func _update_animation() -> void:
	var anim: StringName
	match state:
		State.DODGE:
			anim = &"dodge"
		State.NORMAL:
			if is_on_floor():
				anim = &"run" if absf(velocity.x) > 10.0 else &"idle"
			else:
				anim = &"jump" if velocity.y < 0.0 else &"fall"

	if _sprite.animation != anim:
		_sprite.play(anim)

	# Legs move in time with the ground: a slow start = a slow stride (no "ice skating").
	if anim == &"run":
		_sprite.speed_scale = clampf(absf(velocity.x) / max_speed, 0.5, 1.0)
	else:
		_sprite.speed_scale = 1.0


# --- Helpers ----------------------------------------------------------------

func _update_timers(delta: float) -> void:
	_jump_buffer_timer = maxf(_jump_buffer_timer - delta, 0.0)
	_dodge_cooldown_timer = maxf(_dodge_cooldown_timer - delta, 0.0)

	# Coyote time: stays full while grounded, drains once airborne.
	if is_on_floor():
		_coyote_timer = coyote_time
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)

	# Jump buffer: remember the press for a short moment.
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_timer = jump_buffer_time


func _apply_horizontal_movement(direction: float, delta: float) -> void:
	var target_speed: float = direction * max_speed
	var rate: float
	if is_on_floor():
		rate = ground_acceleration if direction != 0.0 else ground_deceleration
	else:
		rate = air_acceleration if direction != 0.0 else air_deceleration
	velocity.x = move_toward(velocity.x, target_speed, rate * delta)


func _apply_gravity(delta: float) -> void:
	if is_on_floor():
		return
	# Heavier gravity on the way down makes the jump feel weighty, not floaty.
	var gravity: float = _rise_gravity() if velocity.y < 0.0 else _fall_gravity()
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)


func _try_jump() -> void:
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = _jump_velocity()
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
		# A buffered tap that was already released gives a short hop.
		if not Input.is_action_pressed("jump"):
			velocity.y *= jump_cut_multiplier


func _start_dodge() -> void:
	state = State.DODGE
	_dodge_timer = dodge_duration


# Jump physics derived from height and timing, so designers tune feel, not raw numbers.
#   gravity  = 2h / t^2
#   velocity = -2h / t   (negative = upwards in Godot)
func _jump_velocity() -> float:
	return -2.0 * jump_height / time_to_peak


func _rise_gravity() -> float:
	return 2.0 * jump_height / (time_to_peak * time_to_peak)


func _fall_gravity() -> float:
	return 2.0 * jump_height / (time_to_land * time_to_land)
