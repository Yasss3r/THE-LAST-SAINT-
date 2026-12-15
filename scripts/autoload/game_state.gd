extends Node
## GameState: everything that must survive a level change (autoload).
## Levels are separate scenes, so the Player node is destroyed and re-created at
## every transition - his health and Faith are kept here in between.
## Later this grows into the save data: inventory, currency, unlocks, bosses.

var player_health: float = -1.0 ## -1 = "start full".
var player_faith: float = -1.0  ## -1 = "use the starting value".
var respawning: bool = false    ## True while the level reloads after a death.


## Called by the Player in _ready(): restore what was carried over.
func apply_to_player(player: Player) -> void:
	if player_health > 0.0:
		player.health.current = minf(player_health, player.health.max_health)
	if player_faith >= 0.0:
		player.faith.current = minf(player_faith, player.faith.max_faith)
	player.health.health_changed.connect(func(cur: float, _max: float) -> void: player_health = cur)
	player.faith.faith_changed.connect(func(cur: float, _max: float) -> void: player_faith = cur)


## After death: come back with full health (Faith is kept).
func prepare_respawn() -> void:
	player_health = -1.0
	respawning = true
