# THE LAST SAINT — Art Direction (living document)

## Technical rules
- Base resolution **640×360**. Draw everything at 1×; never scale sprites by fractional amounts.
- Texture filter: Nearest. No anti-aliased edges from the engine. Any anti-aliasing is drawn by hand.
- File format: PNG (lossless). Source files (.aseprite or similar) go next to the exported PNG.

## Palette (starting proposal; refine it in Stage 3)
| Role | Hex | Use |
|---|---|---|
| Charcoal black | `#141316` | Deepest shadows, background clear color |
| Desaturated gray | `#5C5A5E` | Stone, mid-tones |
| Dirty ivory | `#D9CFB8` | Bone, candle wax, highlights, UI text |
| Dark crimson | `#6B1A1F` | Blood, cloth, danger |
| Muted gold | `#A8894A` | Reliquaries, holy metal, the Last Vow |
| Cold blue-gray | `#4A5763` | Distant architecture, fog, night air |

Each base color will be expanded into a small ramp (3–5 shades) when we start Stage 3.

## The Wanderer: "a samurai with a gothic aura"
Decided 2026-12-15. References: a ronin with a straw hat (main character); an armored knight on horseback and a winged cherub (enemy ideas). These were mood references only, never shipped assets.

**Story hook:** he came from a distant land beyond the sea. In Velmora he was condemned as a heretic because he knelt to no saint of the Church. He survived his execution with the Last Vow fused into his chest.

| Element | Design | Palette |
|---|---|---|
| Kasa (conical straw hat) | Wide, weathered, a torn notch in the brim; hides the eyes (he has no name, so we don't see his face) | straw ramp (gold pushed toward charcoal) |
| Face | Almost entirely in the hat's shadow; one pale eye glint | ivory (dark) |
| Haori jacket | Dark, cold blue-gray, rim-lit at the shoulders | cold blue-gray ramp |
| Torn mantle | Ragged strips over the back. The **gothic layer** over the samurai; streams behind when moving | cold blue-gray (darkest) + rim |
| Scarf + obi sash | Tattered crimson; the scarf trail shows speed and direction | dark crimson ramp |
| **The Last Vow** | Cross-shaped gold relic in the chest; pulses in the idle animation and shines through the sleeve | muted gold ramp → glow |
| Hakama | Wide trousers, charcoal, rim light on the back edge so he never merges with dark backgrounds | charcoal ramp + rim |
| Katana | Worn sheathed on the far hip: crimson-wrapped hilt forward, lacquered scabbard behind, gold fittings | crimson, gold |
| Aura | A few crimson ash particles drifting up and fading to blue-gray (`AshAura` node) | crimson → blue-gray |

**Sprite specs:** 64×64 frames, character ~46 px tall, feet on the bottom row, facing right (the game flips him). Light from the top-left. 1 px dark outline.

**Readability rule learned:** on our near-black backgrounds, dark clothing disappears. Every dark area needs a **rim light** (`rim` / `cloth_3`) on at least one edge.

### Future enemy concepts (from the references)
- **Choir Cherub** (later, Cathedral areas): a corrupted cherub with a cracked porcelain baby face and too many wings. Flying ranged attacker using a shrieking hymn or a censer dripping holy fire. **No firearms in Velmora.**
- **Knight of the Eternal Flame, mounted** (later): mini-boss for a wide arena. A four-legged gait is expensive to animate, so it needs a dedicated pass.

## Areas (decided 2026-12-15, from your environment reference sheet)
The base palette stays the backbone: charcoal for the darkest values, desaturated stone, dirty ivory bone. Each area adds **one or two accent colours** of its own, so you always know where you are while the whole game still reads as one world.

| # | Area | Mood | Accent |
|---|---|---|---|
| 1 | **The Mass Grave** | Misty graveyard, dead trees, autumn grass, candles at the graves | teal mist + orange grass |
| 2 | **Hall of Embers** | Ruined colonnade, braziers, cold windows onto a dead forest | ember orange vs cold blue |
| 3 | **Chapel of the Coloured Saints** | Four stained-glass saints, a golden sigil over the altar, hooded statues | amber / crimson / blue / green glass + gold |
| 4 | **The Ossuary Hollow** | Crypt cave opening onto an amber dead forest, skull piles, candles | amber backlight |
| 5 | **The Withered Altar** | Burning sky, ruined columns, a twisted tree holding a carved sigil stone | orange sky + gold |

**Depth recipe for every area:** fixed sky → far silhouettes washed in the area's fog colour → mid silhouettes, darker → detailed terrain → near-black foreground in front of the player. The further away something is, the closer its colour is to the fog.

## Placeholder rule
Any visual that is not final art is either inside `assets/_placeholder/` or in a node whose name starts with `Placeholder`.
