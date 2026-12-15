# THE LAST SAINT — Development Record

This file is our project memory. Update it whenever a task is completed or a decision is made.

## Current position
- **Stage:** 3 — Visual identity (with parts of Stages 6–7 pulled forward at your request)
- **Current task:** Playtest the five connected levels (atmosphere and travel)
- **Next:** finish Stage 3 (attack, hurt and death animations), then Stage 4 combat.
- **Roadmap note:** level art and transitions were built early because they don't depend on combat. Stage 6 will still give the Mass Grave hand-built rooms (TileMaps, secrets, storytelling).
- **Working mode (since 2026-12-15):** Claude writes the code and explains it; you playtest, tune and review.

## Completed
| Date | Task | Notes |
|---|---|---|
| 2026-12-15 | Task 1: Install Godot | Godot **4.8 stable** (standard edition, not .NET), installed to `C:\Tools\Godot\`. Download checked against the official SHA-512 and signature. |
| 2026-12-15 | Task 2: Create the project | `C:\Dev\TheLastSaint` (moved out of Downloads). Renderer: Forward+. |
| 2026-12-15 | Task 3: Project settings | See "Architectural decisions" below. |
| 2026-12-15 | Task 4: Folder structure + Git | Folder layout below; own Git repository on `main`. |
| 2026-12-15 | Task 6: First scene | `scenes/levels/test_room.tscn`, set as the main scene. |
| 2026-12-15 | Stage 2: Player controller | Run, gravity, jump, variable jump height, coyote time, jump buffer, ground dodge, following camera. Automated headless test passed (see below). **Playtested by you: "movement feels good".** |
| 2026-12-15 | Stage 3 (part 1): The Wanderer | Character design "samurai with a gothic aura" (see ART_DIRECTION.md). First-pass sprite sheet with idle 6f, run 8f, jump 2f, fall 2f, dodge 4f, built by `tools/sprite_gen/wanderer.py`. `AnimatedSprite2D` wired to the controller; crimson ash aura. Tests still pass; in-game captures in `docs/previews/`. |

| 2026-12-15 | Five connected levels | The Mass Grave → Hall of Embers → Chapel of the Coloured Saints → Ossuary Hollow → Withered Altar, inspired by your reference sheet. Each has 4 parallax layers + terrain, lighting (`CanvasModulate` + `PointLight2D`), and particles. `SceneManager` autoload: fade transitions, spawn points, title cards. Automated test walked right through all five and back. |

### Stage 2 test results (headless, 60 fps)
Run reaches 120 px/s and stops cleanly · full jump ≈ 58 px, 0.68 s airtime · quick tap ≈ 32 px · coyote jump 0.067 s after the edge works, 0.167 s fails (correct) · buffered jump on landing works · dodge 260 px/s, ≈ 62 px, returns to NORMAL · 72 px platform unreachable from the floor.

## Architectural decisions
1. **Engine:** Godot 4.8 stable. Don't upgrade in the middle of a stage; upgrade only on purpose, after a Git commit.
2. **Renderer:** Forward+ (Vulkan). On this laptop Godot currently uses the Intel iGPU, which is fine for 2D. The RTX 3050 can be selected later.
3. **Base resolution:** 640×360. It scales by whole numbers to 1280×720 (×2), 1920×1080 (×3) and 2560×1440 (×4). All pixel art is drawn for this resolution.
4. **Stretch:** mode `viewport`, scale mode `integer`. Every art pixel stays an exact square of screen pixels, so there is no blurring or uneven pixels.
5. **Texture filter:** Nearest. Pixel art stays sharp instead of being smoothed.
6. **Window size while testing:** 1280×720.
7. **Input actions** (physical key positions, so WASD stays in the same place on AZERTY keyboards, where it becomes ZQSD):
   - `move_left` A / ←, `move_right` D / →, `move_up` W / ↑, `move_down` S / ↓
   - `jump` Space, `attack` J, `dodge` K / Shift, `interact` E
   - Controller bindings: Stage 11.
8. **2D physics layers:** 1 world · 2 player · 3 enemies · 4 player_hitbox · 5 enemy_hitbox · 6 interactables · 7 hazards
9. **File organization:** scenes are grouped by feature. A script attached to a scene lives **next to that scene**. `scripts/` only holds shared code (`autoload/` for global singletons, `components/` for reusable pieces).
10. **Placeholders vs final art:** temporary art goes in `assets/_placeholder/` or in nodes named `Placeholder*`. Anything there must be replaced before the vertical slice.
11. **Player controller:** a single `CharacterBody2D` script with a small `enum State { NORMAL, DODGE }`. A full state-machine (one node per state) is postponed to Stage 3/4, when animations and attacks make the extra structure worth it.
12. **Jump tuning by design values:** gravity and jump velocity are computed from `jump_height`, `time_to_peak` and `time_to_land` (g = 2h/t², v = −2h/t). Falling uses stronger gravity than rising.
13. **Timers as float countdowns** in the script (coyote, buffer, dodge), not `Timer` nodes: frame-exact and easy to read.
14. **Origin at the feet:** the player's origin is at the bottom center of the collision box, so `position.y` = the floor height he stands on.
15. **Input device:** Godot 4.8 stores keyboard events with `device = 16` (`InputEvent.DEVICE_ID_KEYBOARD`). That's normal; don't "fix" it.
16. **Art pipeline (Stage 3):** the Wanderer's frames come from a Python "rig" that draws the character from parts, so proportions and palette stay identical across animations. It writes the PNG sheet **and** the Godot `SpriteFrames` resource. Status: **first pass**. Hand-refined frames may replace it later; once they do, the generator is retired for that character.
17. **Animation is chosen from state, never set by movement code:** `_update_animation()` runs after `move_and_slide()` and reads `state`, `is_on_floor()` and `velocity`. Run animation speed follows horizontal speed.
18. **`tools/` has a `.gdignore`**, so Godot doesn't import the generator scripts.
19. **Levels:** every level scene uses `scenes/levels/level.gd` (`class_name Level`), which sets camera limits from `level_size`, places the player at the spawn the SceneManager asks for, and shows the title. Level size 1600×360, floor at y=320.
20. **Travel between levels:** `LevelExit` (an `Area2D`, layer 6 interactables, mask 2 player) at each edge calls `SceneManager.change_level(path, spawn)`. Spawn markers are named `left` / `right`. Arriving at `right` means facing left.
21. **SceneManager autoload** (`scripts/autoload/scene_manager.gd`): a `CanvasLayer` (layer 100) with the fade rectangle and the title label. It is the *only* global so far. Don't add globals without a clear reason.
22. **Depth:** `Parallax2D` layers. Sky scroll 0 (fixed), Far 0.25, Mid 0.55, Terrain 1.0, Foreground 1.2 (in front of the player). Layer image width = 640 + (1600 − 640) × scale.
23. **Lighting:** each level darkens itself with `CanvasModulate`; `PointLight2D` lights (radial `GradientTexture2D`) add fire, glass and holy glows; `FlickerLight` (`scripts/components/flicker_light.gd`) animates them. The Wanderer carries a gold `VowLight`.
24. **Level art is generated** by `tools/level_gen/build_levels.py` (+ `pix.py`). The level's block list is the single source for art **and** collision. Don't hand-edit the generated `.tscn`: change the generator and rebuild. Once a level is hand-built with TileMaps (Stage 6), it leaves the generator.

## Folder structure
```
assets/
  art/characters/player  art/enemies  art/bosses  art/ui  art/vfx
  art/environments/{tilesets, backgrounds, props}
  audio/{music, sfx, ambience}
  fonts/
  _placeholder/          <- temporary art only
scenes/
  actors/{player, enemies, bosses}
  levels/  objects/  ui/
scripts/{autoload, components}
resources/               <- custom data (.tres): stats, items, dialogue...
docs/                    <- this log, art direction
```

## Scenes and scripts
| Path | Purpose | Status |
|---|---|---|
| `scenes/levels/test_room.tscn` | Movement test room, 1280×360: floor, walls, 48 px / 72 px platforms, 64 px coyote gap; contains a Player instance with camera limits | Placeholder visuals |
| `scenes/actors/player/player.tscn` | Player: `CharacterBody2D` (layer 2 player, mask 1 world), 14×40 collision box, `Visual` (flipped by facing), `Camera2D` with smoothing | Placeholder visuals (ivory body, crimson "eye" shows facing) |
| `scenes/actors/player/player.gd` | Movement controller + animation selection (`class_name Player`) | Working |
| `scenes/levels/<id>/<id>.tscn` ×5 | mass_grave (main scene), hall_of_embers, chapel_of_saints, ossuary_hollow, withered_altar | **Generated**, first-pass art |
| `scenes/levels/level.gd` | Shared level script (`class_name Level`) | Working |
| `scenes/objects/level_exit.tscn/.gd` | Edge-of-level exit (`class_name LevelExit`) | Working |
| `scripts/autoload/scene_manager.gd` | Global: fades, spawns, title cards | Working |
| `scripts/components/flicker_light.gd` | Flicker / pulse for `PointLight2D` (`class_name FlickerLight`) | Working |
| `assets/art/environments/<id>/` | 5 PNG layers per level (sky, far, mid, terrain, fore) | **Generated**, first pass |
| `tools/level_gen/` | Level generator (`build_levels.py`, `pix.py`) | Run: `python tools/level_gen/build_levels.py [level_id]` |
| `assets/art/characters/player/wanderer_sheet.png` | Sprite sheet: one row per animation, 64×64 frames | **First pass**: generated, to be refined by hand |
| `assets/art/characters/player/wanderer_frames.tres` | `SpriteFrames`: animation names, frame order, fps, loop | Generated together with the sheet; don't hand-edit |
| `tools/sprite_gen/wanderer.py` | Generator ("rig") that draws every frame from parts | Run: `python tools/sprite_gen/wanderer.py` |

## Known bugs
- None.

## Future improvements / notes
- Pixel-art tool for hand refinement: Aseprite (recommended) or Pixelorama (free). Not decided yet.
- Levels: add pits, secrets and vertical rooms (they're flat corridors for now); hand-build the Mass Grave with TileMaps in Stage 6; give area names a gothic pixel font; give each area its own ambient sound (Stage 11).
- The test room is no longer reachable from the game (it's the main scene no more). Open it in the editor and press F6 to test movement.
- Sprite polish ideas: dodge afterimages, scarf/mantle secondary motion, a landing squash frame, a turnaround frame.
- Air dodge / dash: keep it out of the base moveset and make it an **unlockable ability** later (Metroidvania progression).
- Dodge invincibility frames: add in Stage 4, when there is damage to avoid.
- Turnaround: reversing direction currently uses normal acceleration; a faster "skid" turn is a possible tuning tweak.
- Pixel jitter: if sprites shimmer while the camera moves in Stage 3, try *Project Settings → Rendering → 2D → Snap 2D Transforms to Pixel*.
- Optional: make Godot use the RTX 3050 (Windows Settings → System → Display → Graphics).
