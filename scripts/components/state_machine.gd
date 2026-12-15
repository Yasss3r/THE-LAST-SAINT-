class_name StateMachine
extends Node
## Holds State children and runs exactly one of them at a time.
## Used by the player and by every enemy.

signal state_changed(previous: StringName, current: StringName)

@export var initial_state: State

var current_state: State
var _states: Dictionary = {} # StringName -> State


## Called by the owner in its _ready() (children are ready before parents).
func setup() -> void:
	for child in get_children():
		if child is State:
			_states[child.name] = child
			child.state_machine = self
	current_state = initial_state
	current_state.enter(&"", {})


func physics_update(delta: float) -> void:
	current_state.physics_update(delta)


func transition_to(state_name: StringName, msg: Dictionary = {}) -> void:
	var next_state: State = _states.get(state_name)
	if next_state == null:
		push_error("StateMachine: no state named '%s'" % state_name)
		return
	var previous: StringName = current_state.name
	current_state.exit()
	current_state = next_state
	current_state.enter(previous, msg)
	state_changed.emit(previous, state_name)


func is_in(state_name: StringName) -> bool:
	return current_state != null and current_state.name == state_name
