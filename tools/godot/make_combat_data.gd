extends SceneTree
## ONE-TIME BOOTSTRAP for the combat data resources.
## After running it, the .tres files are the source of truth: tune them in the
## Inspector. Running this again OVERWRITES those tweaks.
##
##   Godot --headless --path <project> --script res://tools/godot/make_combat_data.gd

const WEAPON_PATH := "res://resources/weapons/penitent_blade.tres"
const PILGRIM_SMASH_PATH := "res://resources/enemies/hollow_pilgrim_smash.tres"


func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://resources/weapons")
	DirAccess.make_dir_recursive_absolute("res://resources/enemies")
	_save(_penitent_blade(), WEAPON_PATH)
	_save(_pilgrim_smash(), PILGRIM_SMASH_PATH)
	quit()


func _save(res: Resource, path: String) -> void:
	var err := ResourceSaver.save(res, path)
	print(path, " -> ", "OK" if err == OK else error_string(err))


func _attack(values: Dictionary) -> AttackData:
	var a := AttackData.new()
	for key in values:
		a.set(key, values[key])
	return a


func _penitent_blade() -> WeaponData:
	var w := WeaponData.new()
	w.display_name = "The Penitent Blade"
	w.description = "A sacred sword, chipped and blackened. It was carried to the pyre with its owner and came back with him."
	w.light_combo = [
		_attack({"display_name": "Horizontal Slash", "animation": &"attack_1",
			"damage": 10.0, "poise_damage": 8.0, "knockback": 70.0, "parry_stagger": 0.8,
			"startup": 0.09, "active": 0.07, "recovery": 0.26, "combo_ready": 0.06, "lunge_speed": 70.0,
			"hitbox_size": Vector2(36, 24), "hitbox_offset": Vector2(20, -24),
			"hit_stop": 0.045, "shake": 0.15, "slash_arc": Vector2(-70, 55), "slash_radius": 26.0, "slash_thickness": 7.0}),
		_attack({"display_name": "Reverse Slash", "animation": &"attack_2",
			"damage": 11.0, "poise_damage": 8.0, "knockback": 70.0, "parry_stagger": 0.8,
			"startup": 0.08, "active": 0.07, "recovery": 0.28, "combo_ready": 0.06, "lunge_speed": 70.0,
			"hitbox_size": Vector2(34, 32), "hitbox_offset": Vector2(20, -28),
			"hit_stop": 0.05, "shake": 0.15, "slash_arc": Vector2(60, -80), "slash_radius": 26.0, "slash_thickness": 7.0}),
		_attack({"display_name": "Penance", "animation": &"attack_3",
			"damage": 20.0, "poise_damage": 18.0, "knockback": 170.0, "parry_stagger": 1.0,
			"startup": 0.16, "active": 0.09, "recovery": 0.42, "combo_ready": 0.2, "lunge_speed": 120.0,
			"hitbox_size": Vector2(42, 30), "hitbox_offset": Vector2(24, -24),
			"hit_stop": 0.09, "shake": 0.35, "slash_arc": Vector2(-160, 60), "slash_radius": 30.0,
			"slash_thickness": 9.0, "heavy_feedback": true}),
	]
	w.up_attack = _attack({"display_name": "Rising Cut", "animation": &"attack_up",
		"damage": 11.0, "poise_damage": 8.0, "knockback": 50.0,
		"startup": 0.1, "active": 0.08, "recovery": 0.3, "combo_ready": 0.1, "lunge_speed": 20.0,
		"hitbox_size": Vector2(32, 40), "hitbox_offset": Vector2(8, -50),
		"hit_stop": 0.05, "shake": 0.15, "slash_arc": Vector2(20, -105), "slash_radius": 28.0, "slash_thickness": 7.0})
	w.air_attack = _attack({"display_name": "Falling Slash", "animation": &"air_attack",
		"damage": 10.0, "poise_damage": 6.0, "knockback": 60.0,
		"startup": 0.07, "active": 0.08, "recovery": 0.22, "combo_ready": 0.1, "lunge_speed": 0.0,
		"hitbox_size": Vector2(36, 28), "hitbox_offset": Vector2(20, -22),
		"hit_stop": 0.045, "shake": 0.12, "slash_arc": Vector2(-70, 55), "slash_radius": 26.0, "slash_thickness": 7.0})
	w.dodge_attack = _attack({"display_name": "Pilgrim's Thrust", "animation": &"thrust",
		"damage": 14.0, "poise_damage": 10.0, "knockback": 90.0,
		"startup": 0.05, "active": 0.08, "recovery": 0.32, "combo_ready": 0.2, "lunge_speed": 160.0,
		"hitbox_size": Vector2(44, 18), "hitbox_offset": Vector2(26, -26),
		"hit_stop": 0.06, "shake": 0.2, "slash_arc": Vector2(-8, -8), "slash_radius": 26.0, "slash_thickness": 6.0})
	w.heavy_attack = _attack({"display_name": "Execution Strike", "animation": &"heavy",
		"damage": 28.0, "poise_damage": 30.0, "knockback": 200.0, "parry_stagger": 1.2,
		"startup": 0.05, "active": 0.1, "recovery": 0.55, "combo_ready": 0.3, "can_dodge_cancel": false,
		"lunge_speed": 90.0, "hitbox_size": Vector2(40, 44), "hitbox_offset": Vector2(22, -26),
		"breaks_guard": true, "hit_stop": 0.11, "shake": 0.45, "slash_arc": Vector2(-120, 80),
		"slash_radius": 32.0, "slash_thickness": 10.0, "heavy_feedback": true})
	w.charged_attack = _attack({"display_name": "Ground-Breaker", "animation": &"heavy",
		"damage": 45.0, "poise_damage": 60.0, "knockback": 260.0, "parry_stagger": 1.5,
		"startup": 0.05, "active": 0.12, "recovery": 0.7, "combo_ready": 0.45, "can_dodge_cancel": false,
		"lunge_speed": 60.0, "hitbox_size": Vector2(96, 40), "hitbox_offset": Vector2(14, -18),
		"breaks_guard": true, "can_be_parried": false, "hit_stop": 0.16, "shake": 0.7,
		"slash_arc": Vector2(-120, 85), "slash_radius": 36.0, "slash_thickness": 12.0, "heavy_feedback": true})
	w.counter_attack = _attack({"display_name": "Riposte", "animation": &"thrust",
		"damage": 30.0, "poise_damage": 40.0, "knockback": 200.0,
		"startup": 0.05, "active": 0.08, "recovery": 0.3, "combo_ready": 0.2, "lunge_speed": 200.0,
		"hitbox_size": Vector2(46, 20), "hitbox_offset": Vector2(26, -26),
		"hit_stop": 0.12, "shake": 0.4, "slash_arc": Vector2(-8, -8), "slash_radius": 30.0,
		"slash_thickness": 8.0, "heavy_feedback": true})
	w.heavy_min_windup = 0.3
	w.charge_time = 0.85
	w.max_charge_time = 1.6
	w.block_reduction = 0.7
	w.parry_window = 0.18
	w.failed_parry_recovery = 0.35
	return w


func _pilgrim_smash() -> AttackData:
	return _attack({"display_name": "Pilgrim's Penance", "animation": &"attack",
		"damage": 20.0, "poise_damage": 20.0, "knockback": 170.0, "parry_stagger": 1.6,
		"startup": 0.7, "active": 0.12, "recovery": 0.75, "armor": true, "lunge_speed": 30.0,
		"hitbox_size": Vector2(46, 40), "hitbox_offset": Vector2(30, -22),
		"hit_stop": 0.07, "shake": 0.35, "slash_arc": Vector2(-150, 40), "slash_radius": 34.0,
		"slash_thickness": 6.0, "heavy_feedback": true})
