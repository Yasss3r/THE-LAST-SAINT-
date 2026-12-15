extends State
## GUARD: press guard to open the PARRY window (weapon.parry_window seconds from
## the press, held or not); keep holding to BLOCK. Judged in Player.resolve_hit():
##   - hit while the parry window is open -> parried (Player -> Parry state)
##   - hit later while still holding      -> blocked (reduced damage, pushed back)
## Released before the window closed and nothing came -> FAILED parry: a short
## vulnerable stumble (ParryFail). Held past the window -> just a block, no penalty.
## A new press soon after the last one opens no parry window (anti-mashing).

@onready var player: Player = owner

var _held: float = 0.0
var _released: bool = false
var _had_window: bool = false


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_held = 0.0
	_released = false
	player.is_blocking = true
	_had_window = player.try_open_parry_window()
	player.show_frame(&"guard", 0)


func physics_update(delta: float) -> void:
	_held += delta
	player.apply_gravity(delta)
	player.decelerate(delta, 900.0)
	player.show_frame(&"guard", 0 if _held < 0.05 else 1)

	if not _released and not Input.is_action_pressed("guard"):
		_released = true
		player.is_blocking = false
	if _released:
		# Still inside the parry window: wait and see if the gamble pays off.
		if player.parry_timer > 0.0:
			return
		state_machine.transition_to(&"ParryFail" if _had_window and _held < 0.5 else &"Move")
		return

	if player.take_dodge():
		state_machine.transition_to(&"Dodge")
		return
	if player.take_attack():
		state_machine.transition_to(&"Attack", {"kind": &"light"})


func exit() -> void:
	player.is_blocking = false
	player.parry_timer = 0.0
