# THE LAST SAINT — Development Record

This file is our project memory. Update it whenever a task is completed or a decision is made.

## Current position
- **Stage:** 4 — Combat (Stages 3, 6 and 7 partly pulled forward at your request)
- **Current task:** playtest **combat batch 1** (combo, heavy/charged, dodge, block, parry, riposte, the Hollow Pilgrim, HUD, death and respawn).
- **Next batch (2):** executions, Faith abilities (Divine Impulse first), the Penitent enemy (blocks frontal attacks).
- **Later batches:** weapon switching + more weapons, inventory, Ashen Marks currency, collectibles, save/load, the Ash Priest and the Bellkeeper.
- **Working mode:** you asked Claude to build it ("just do the job yourself"). Claude writes, tests and explains; you playtest and decide.
- **Roadmap note:** level art and transitions were built early. Stage 6 will still hand-build the Mass Grave (TileMaps, secrets, storytelling).

## Controls
| Action | Key (physical position: same place on AZERTY) |
|---|---|
| Move | A / D or ← / → (AZERTY: Q / D) |
| Jump | Space (hold = higher) |
| Light attack (3-hit combo) | J — hold ↑ for the Rising Cut; in the air: Falling Slash |
| Heavy attack | K — tap: Execution Strike; hold ~1 s until the gold flash: Ground-Breaker |
| Guard / Parry | L — tap just before a hit lands = parry; hold = block |
| Dodge | Shift — with a direction: dash; without: backstep |
| Riposte | J right after a successful parry |
| Dodge attack | J near the end of a dodge |

## Completed
| Date | Task | Notes |
|---|---|---|
| 2026-12-15 | Task 1: Install Godot | Godot **4.8 stable** (standard edition, not .NET), installed to `C:\Tools\Godot\`. Download checked against the official SHA-512 and signature. |
| 2026-12-15 | Task 2: Create the project | `C:\Dev\TheLastSaint` (moved out of Downloads). Renderer: Forward+. |
| 2026-12-15 | Task 3: Project settings | See "Architectural decisions" below. |
| 2026-12-15 | Task 4: Folder structure + Git | Folder layout below; own Git repository on `main`. |
| 2026-12-15 | Task 6: First scene | `scenes/levels/test_room.tscn`. |
| 2026-12-15 | Stage 2: Player controller | Run, gravity, jump, variable jump height, coyote time, jump buffer, ground dodge, following camera. **Playtested by you: "movement feels good".** |
| 2026-12-15 | Stage 3 (part 1): The Wanderer | "Samurai with a gothic aura". First-pass sheet: idle, run, jump, fall, dodge. Crimson ash aura. |
| 2026-12-15 | Five connected levels | Mass Grave → Hall of Embers → Chapel of the Coloured Saints → Ossuary Hollow → Withered Altar. Parallax, lighting, particles, `SceneManager` fades and title cards. |
| 2026-12-15 | **Combat batch 1** | Node state machine; health, Faith; hitboxes/hurtboxes; data-driven weapon (The Penitent Blade); 3-hit combo, up attack, air attack, heavy + charged attack, dodge with i-frames + backstep + dodge attack, block, parry, failed parry, riposte; poise and stagger; the **Hollow Pilgrim** with readable AI (patrol, alert, chase, telegraphed attack); `Fx` (hit-stop, shake, slash trails, sparks, blood, dust, flashes, 16 synthesized sounds); HUD; death (kneel + bell) and respawn. 14 new player animations, 6 Pilgrim animations. |

### Test results (headless, 60 fps) — after combat batch 1
- **Movement (unchanged by the refactor):** run 120 px/s · full jump 58.5 px, 0.68 s · tap 32 px · coyote 0.067 s works, 0.167 s refused · jump buffer works · dodge 260 px/s, 63 px · backstep 36 px, keeps facing · 72 px platform unreachable.
- **Combat:** combo Horizontal Slash → Reverse Slash → Penance deals 10 + 11 + 20 and the finisher breaks the Pilgrim's poise · a press 4 frames after a swing still continues the combo · mashing for 3 s gives ~9 swings (recovery limits it) · heavy 28 dmg, staggers · charged 45 dmg · Pilgrim's hit: 20 dmg after a 0.5 s alert + 0.7 s wind-up · **parry**: 0 dmg, +8 Faith, Pilgrim staggered · **riposte**: 45 dmg (30 × 1.5 on a staggered enemy) · **block**: 6 dmg (70 % absorbed) · tapping guard at nothing → ParryFail · dodging through the attack: 0 dmg · kill: +4 Faith, body fades and is removed · hit-stop always returns time to normal.
- **Death:** Dead → bell → level reloads after ~3.5 s → full health → Rise → Move. Health/Faith carry across level changes.
- **Travel:** still walks through all five levels and back (with the Pilgrims in place).

## Architectural decisions
1. **Engine:** Godot 4.8 stable. Upgrade only on purpose, after a Git commit.
2. **Renderer:** Forward+ (Vulkan).
3. **Base resolution:** 640×360, integer scaling.
4. **Stretch:** mode `viewport`, scale mode `integer`.
5. **Texture filter:** Nearest.
6. **Window size while testing:** 1280×720.
7. **Input actions** (physical keys): `move_*` WASD/arrows, `jump` Space, `attack` J, `heavy_attack` K, `guard` L, `dodge` Shift, `interact` E. (K moved from dodge to heavy attack in combat batch 1.)
8. **2D physics layers:** 1 world · 2 player · 3 enemies · **4 player_hurtbox · 5 enemy_hurtbox** (renamed from *_hitbox: hitboxes search, hurtboxes are searched, so hurtboxes need the layers) · 6 interactables · 7 hazards. Player hitbox masks layer 5; enemy hitboxes mask layer 4.
9. **File organization:** scenes grouped by feature; a scene's own scripts live next to it; `scripts/` holds shared code (`autoload/`, `components/`, `combat/`, `enemies/`, `vfx/`).
10. **Placeholders vs final art:** temporary art in `assets/_placeholder/` or nodes named `Placeholder*`.
11. **Player controller = body + states.** `player.gd` holds physics verbs, input buffers, animation helpers and `resolve_hit()`; *what he does* lives in one node per state under `StateMachine`: Move, Dodge, Attack, Charge, Guard, Parry, ParryFail, Hurt, Dead, Rise. Only the active state chooses animations. (Replaces the old `enum State`.)
12. **Jump tuning by design values:** g = 2h/t², v = −2h/t; stronger gravity when falling.
13. **Timers as float countdowns** decremented with the game's `delta` — never `Time.get_ticks_msec()` for gameplay (wall-clock time broke the hit-stop and parry cooldown in tests).
14. **Origin at the feet** for every character.
15. **Input device:** keyboard events are stored with `device = 16`. Normal.
16. **Art pipeline:** characters come from Python rigs (`tools/sprite_gen/`) that write the sheet **and** the `SpriteFrames`. First pass; hand refinement later.
17. **Attack frames follow timing data.** Every attack animation has 6 frames: 0-1 startup, 2-3 active, 4-5 recovery. The Attack state shows the frame that matches the current phase (`show_frame`), so the picture can never drift from the hitbox.
18. **`tools/` has a `.gdignore`.**
19. **Levels:** `scenes/levels/level.gd` sets camera limits, spawns, the title, adds the HUD, and triggers Rise after a respawn.
20. **Travel:** `LevelExit` → `SceneManager.change_level(path, spawn)`.
21. **Globals (autoloads), kept to three:** `GameState` (what survives level changes; later the save data), `SceneManager` (fades, spawns, titles, respawn), `Fx` (combat feedback). Don't add more without a clear reason.
22. **Depth:** `Parallax2D` layers (Sky 0, Far 0.25, Mid 0.55, Terrain 1.0, Foreground 1.2).
23. **Lighting:** `CanvasModulate` + `PointLight2D` + `FlickerLight`.
24. **Level art is generated** by `tools/level_gen/build_levels.py`; the block list is the source for art and collision; the `enemies` list places Hollow Pilgrims.
25. **Weapons and attacks are data.** `WeaponData` (`.tres`) lists `AttackData` entries: light combo (any length), up, air, dodge, heavy, charged, counter attacks + block/parry values. Each `AttackData` holds damage, poise damage, knockback, startup/active/recovery, combo window, cancel rules, armour, lunge, hitbox size/offset, block/parry rules, hit-stop, shake and slash-trail shape. A new weapon = a new `.tres` + animations; the player script doesn't change.
26. **Hits are judged by the target.** Hitbox finds a Hurtbox → `HitData` → owner's `resolve_hit()` returns HIT / BLOCKED / PARRIED / IGNORED. Player order: invulnerable → parry → block (guard-breakers break it) → hit. Each hitbox hits a target once per activation.
27. **Defence rules:** parry window 0.18 s from the press (held or not) · a new press within 0.45 s opens no window · released early with nothing parried = ParryFail (0.35 s vulnerable) · block absorbs 70 % from the front only · dodge invulnerable for the first 0.15 s of 0.22 s · 0.7 s mercy invulnerability (blinking) after being hit.
28. **Poise / stagger:** hidden stagger meter on enemies; refills after 1.5 s without hits. Breaking it (or a parry) → Stagger: stunned, takes ×1.5 damage. Enemy attacks marked `armor` can't be interrupted except by breaking poise.
29. **Attacks plant the feet:** the forward lunge stops when an enemy is within 24 px in front (the Wanderer used to slide through targets).
30. **Input buffers:** attack, heavy and dodge presses are remembered for 0.25 s; a light combo can continue up to 0.2 s after a swing ends; presses during the finisher are discarded (no infinite chains).
31. **Feedback goes through `Fx`.** Gameplay code asks `Fx` for hit-stop, shake, sounds and effects; effects are drawn in code (`SlashTrail`, `ImpactFlash`) or one-shot `CPUParticles2D`. Hit-stop slows `Engine.time_scale` to 0.03 and counts real time in `_process`.
32. **Hit flash shader** (`scripts/vfx/hit_flash.gdshader`): `flash` (white, hits), `tint` (gold charge/parry glow on the Wanderer, crimson telegraph on enemies). Materials are `resource_local_to_scene` so each enemy flashes on its own.
33. **Enemies = `Enemy` body + generic states** (`scripts/enemies/`): Idle (patrol), Alert, Chase, Attack, Hurt, Stagger, Dead. Telegraph = bell sound + building crimson glow + long wind-up. Enemies sense the player far in front and only close behind.
34. **Death:** no transition out of Dead; `SceneManager.respawn()` reloads the level at the edge the player entered from, with full health (Faith kept). Checkpoints replace this in Stage 7.

## Folder structure
```
assets/
  art/characters/player  art/enemies/hollow_pilgrim  art/environments/<level>/
  audio/sfx/             <- synthesized .wav (tools/sfx_gen/make_sfx.py)
resources/weapons/       <- penitent_blade.tres
resources/enemies/       <- hollow_pilgrim_smash.tres
scenes/
  actors/player/ (+ states/)   actors/enemies/hollow_pilgrim/
  levels/  objects/ (level_exit, combat/hitbox)  ui/ (hud)
scripts/
  autoload/ (game_state, scene_manager, fx)
  components/ (state, state_machine, health, faith, flicker_light)
  combat/ (attack_data, weapon_data, hit_data, hitbox, hurtbox)
  enemies/ (enemy + states/)
  vfx/ (slash_trail, impact_flash, shake_camera, hit_flash.gdshader)
tools/ sprite_gen/ level_gen/ sfx_gen/ godot/
docs/
```

## Scenes and scripts
| Path | Purpose | Status |
|---|---|---|
| `scenes/actors/player/player.tscn` + `player.gd` | The Wanderer: body, components, hitbox/hurtbox, 10 states | Working |
| `scenes/actors/player/states/*.gd` | Move, Dodge, Attack, Charge, Guard, Parry, ParryFail, Hurt, Dead, Rise | Working |
| `scenes/actors/enemies/hollow_pilgrim/hollow_pilgrim.tscn` | First enemy: 60 HP, poise 26, telegraphed staff smash (20 dmg) | Working |
| `scripts/enemies/enemy.gd` + `states/` | Shared enemy body + 7 generic AI states | Working |
| `scripts/combat/*` | AttackData, WeaponData, HitData, Hitbox, Hurtbox | Working |
| `scripts/components/*` | State, StateMachine, HealthComponent, FaithComponent, FlickerLight | Working |
| `scripts/autoload/*` | GameState, SceneManager, Fx | Working |
| `scripts/vfx/*` | SlashTrail, ImpactFlash, ShakeCamera, hit-flash shader | Working |
| `scenes/ui/hud.tscn` + `hud.gd` | Health (ghost bar, low-health pulse), Faith (notches every 25), Vow emblem | Working |
| `resources/weapons/penitent_blade.tres` | The Penitent Blade: 8 attacks + defence values | Tune in the Inspector |
| `resources/enemies/hollow_pilgrim_smash.tres` | The Pilgrim's attack | Tune in the Inspector |
| `scenes/levels/<id>/<id>.tscn` ×5 | The five levels, 2–3 Pilgrims each | **Generated** |
| `scenes/levels/test_room.tscn` | Movement test room (F6) | Placeholder visuals |
| `tools/sprite_gen/wanderer.py`, `hollow_pilgrim.py` | Sprite rigs | Run with Python |
| `tools/sfx_gen/make_sfx.py` | Sound synthesizer | Run with Python |
| `tools/godot/make_combat_data.gd` | One-time bootstrap of the combat `.tres` files — **running it again overwrites Inspector tweaks** | Done |

## Known bugs / limitations
- Player and enemies don't physically block each other (bodies pass through). Attacks stop at enemies, and enemies stop at attack range, so it rarely shows. Revisit if it feels wrong.
- Enemy hits always come "from the front" for block/parry purposes if the enemy is in front; being hit from behind can't be blocked (intended).
- Respawn is at the level edge you entered from, until checkpoints exist (Stage 7).

## Future improvements / notes
- Batch 2: executions (staggered + low health → contextual kill, Faith reward), Divine Impulse, the Penitent.
- Blood decals on the ground; dodge afterimages; a landing frame; a turnaround frame.
- Optional stamina: keep separate from Faith if ever added (the brief says optional).
- Pixel-art tool for hand refinement: Aseprite (recommended) or Pixelorama (free). Not decided yet.
- Levels: pits, secrets, vertical rooms; hand-build the Mass Grave with TileMaps in Stage 6.
- Air dodge: an unlockable ability later.
- Optional: make Godot use the RTX 3050 (Windows Settings → System → Display → Graphics).
