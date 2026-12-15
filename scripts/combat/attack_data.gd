class_name AttackData
extends Resource
## Everything that defines ONE attack, as data. Weapons and enemies list these.
## Timing: STARTUP (wind-up) -> ACTIVE (hitbox on) -> RECOVERY (committed).
## The sprite animation for an attack always has 6 frames:
##   frames 0-1 = startup, 2-3 = active, 4-5 = recovery.

@export var display_name: String = "Slash"
@export var animation: StringName = &"attack_1"

@export_group("Damage")
@export var damage: float = 10.0
@export var poise_damage: float = 10.0 ## Wears down stagger resistance.
@export var knockback: float = 90.0    ## Push speed given to the target (px/s).
@export var parry_stagger: float = 1.0 ## Seconds the ATTACKER is stunned if this gets parried.

@export_group("Timing")
@export var startup: float = 0.10
@export var active: float = 0.08
@export var recovery: float = 0.25
@export var combo_ready: float = 0.08 ## Seconds into recovery after which the next combo hit may start.
@export var can_dodge_cancel: bool = true ## May recovery be cancelled into a dodge?
@export var armor: bool = false       ## Hits don't interrupt this attack during startup/active.

@export_group("Movement")
@export var lunge_speed: float = 60.0 ## Forward push during startup + active.

@export_group("Hitbox")
@export var hitbox_size: Vector2 = Vector2(34, 22)
@export var hitbox_offset: Vector2 = Vector2(22, -22) ## Facing right; mirrored when facing left.

@export_group("Rules")
@export var can_be_blocked: bool = true
@export var can_be_parried: bool = true
@export var breaks_guard: bool = false

@export_group("Feedback")
@export var hit_stop: float = 0.05   ## Freeze-frame on hit (seconds).
@export var shake: float = 0.25      ## Camera trauma added on hit (0..1).
@export var slash_arc: Vector2 = Vector2(-100, 40) ## Trail start/end angle in degrees (0 = forward, -90 = up).
@export var slash_radius: float = 26.0
@export var slash_thickness: float = 7.0
@export var heavy_feedback: bool = false ## Bigger sounds, blood and dust.


func total_time() -> float:
	return startup + active + recovery
