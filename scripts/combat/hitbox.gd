class_name Hitbox
extends Area2D
## "This hurts." Off by default; an attack switches it on for its ACTIVE frames.
## While on, it checks overlapping hurtboxes every physics frame and hits each
## one at most once per activation.

signal hit_landed(result: HitData.Result, hurtbox: Hurtbox, hit: HitData)

var _attack: AttackData
var _attacker: Node2D
var _facing: int = 1
var _damage_multiplier: float = 1.0
var _already_hit: Array[Hurtbox] = []
var _active: bool = false

@onready var _shape: CollisionShape2D = $CollisionShape2D


func _ready() -> void:
	monitorable = false
	monitoring = true
	_shape.disabled = true


func activate(attack: AttackData, attacker: Node2D, facing: int, damage_multiplier := 1.0) -> void:
	_attack = attack
	_attacker = attacker
	_facing = facing
	_damage_multiplier = damage_multiplier
	_already_hit.clear()
	var rect := RectangleShape2D.new()
	rect.size = attack.hitbox_size
	_shape.shape = rect
	_shape.position = Vector2(attack.hitbox_offset.x * facing, attack.hitbox_offset.y)
	_shape.set_deferred("disabled", false)
	_active = true


func deactivate() -> void:
	_active = false
	_shape.set_deferred("disabled", true)


func _physics_process(_delta: float) -> void:
	if not _active:
		return
	for area in get_overlapping_areas():
		var hurtbox := area as Hurtbox
		if hurtbox == null or hurtbox in _already_hit or hurtbox.owner == _attacker:
			continue
		_already_hit.append(hurtbox)
		var hit := HitData.new(_attack, _attacker, _facing, _attack.damage * _damage_multiplier)
		var result := hurtbox.receive_hit(hit)
		hit_landed.emit(result, hurtbox, hit)
