class_name WeaponData
extends Resource
## A weapon, fully described as data. Adding a weapon = a new .tres file
## (+ its animations). The player script never changes.

@export var display_name: String = "Weapon"
@export_multiline var description: String = ""
@export var icon: Texture2D

@export_group("Attacks")
@export var light_combo: Array[AttackData] = [] ## Played in order while the player keeps the rhythm.
@export var up_attack: AttackData            ## Attack while holding up (anti-air).
@export var air_attack: AttackData
@export var dodge_attack: AttackData         ## Attack pressed at the end of a dodge.
@export var heavy_attack: AttackData
@export var charged_attack: AttackData           ## Heavy attack held past `charge_time`.
@export var counter_attack: AttackData           ## Riposte right after a successful parry.
@export var heavy_min_windup: float = 0.35       ## A tapped heavy still winds up this long.
@export var charge_time: float = 0.9             ## Hold this long for the charged version.
@export var max_charge_time: float = 1.4         ## Released automatically after this.

@export_group("Defence")
@export_range(0.0, 1.0) var block_reduction: float = 0.75 ## Share of damage a block absorbs.
@export var parry_window: float = 0.16           ## Seconds after pressing guard where a hit is parried.
@export var failed_parry_recovery: float = 0.32  ## Vulnerable time after a parry attempt that caught nothing.

@export_group("Look")
@export var trail_color: Color = Color(0.85, 0.81, 0.72)
@export var heavy_trail_color: Color = Color(0.94, 0.78, 0.38)
@export var upgrade_level: int = 0
