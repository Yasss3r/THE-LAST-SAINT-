extends State
## CHARGE: the wind-up of a heavy attack. Hold the heavy button:
## - released before `charge_time`  -> Execution Strike (heavy attack)
## - held past `charge_time`         -> Ground-Breaker (charged attack); the Vow flares
## - held to `max_charge_time`       -> released automatically
## A tap still winds up for `heavy_min_windup`: heavy attacks are slow on purpose.
## Taking a hit here cancels everything - that is the risk of a heavy attack.

@onready var player: Player = owner

var _held: float = 0.0
var _ready_flash: bool = false


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_held = 0.0
	_ready_flash = false
	player.face_input()
	player.show_frame(&"heavy", 0)


func physics_update(delta: float) -> void:
	_held += delta
	var w := player.weapon
	player.apply_gravity(delta)
	player.decelerate(delta, 1600.0)
	player.show_frame(&"heavy", 0 if _held < w.heavy_min_windup * 0.5 else 1)

	var charge := clampf((_held - w.heavy_min_windup) / (w.charge_time - w.heavy_min_windup), 0.0, 1.0)
	var pulse := 0.12 * sin(_held * 18.0) if _ready_flash else 0.0
	player.set_glow(charge * 0.3 + (0.2 + pulse if _ready_flash else 0.0))
	if charge >= 1.0 and not _ready_flash:
		_ready_flash = true
		Fx.play("charge_ready", -3.0)
		Fx.flash(player.body_center() + Vector2(player.facing, -5), 9.0, Fx.GOLD, 0.18)
		Fx.motes(player.body_center(), Fx.GOLD, 10)

	if player.take_dodge():
		state_machine.transition_to(&"Dodge")
		return
	var released := not Input.is_action_pressed("heavy_attack")
	if (released and _held >= w.heavy_min_windup) or _held >= w.max_charge_time:
		state_machine.transition_to(&"Attack", {"kind": &"charged" if _ready_flash else &"heavy"})


func exit() -> void:
	player.set_glow(0.0)
