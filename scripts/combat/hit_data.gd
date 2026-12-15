class_name HitData
extends RefCounted
## One hit in flight: created by a Hitbox, judged by the target's resolve_hit().

## Outcomes returned by resolve_hit():
enum Result { HIT, BLOCKED, PARRIED, IGNORED }

var attack: AttackData
var attacker: Node2D
var damage: float
var direction: int ## +1 = pushed right, -1 = pushed left.


func _init(p_attack: AttackData, p_attacker: Node2D, p_direction: int, p_damage: float) -> void:
	attack = p_attack
	attacker = p_attacker
	direction = p_direction
	damage = p_damage
