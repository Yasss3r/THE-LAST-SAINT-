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

## Placeholder rule
Any visual that is not final art is either inside `assets/_placeholder/` or in a node whose name starts with `Placeholder`.
