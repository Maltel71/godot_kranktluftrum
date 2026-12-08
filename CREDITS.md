# Credits and licences

Check this list before every Steam release. Nothing with a NonCommercial (NC) licence may ship.

## Art
- All 3D models and textures: Loke (`Desktop/saker/Kränktluftrum`, `Downloads/Kränkt.blend`), rendered to sprites by `tools/render_sprites.py`.
- Original 2D sprites from the first Godot version (`old/textures`, put back by `tools/use_originals.py`): player Saab, enemy MiG, heli, missile truck. Game icon: Malte's `saabforicon.png`.
- Pickup icons: Loke's RedCross.png, TreKronor_Decal.png and the bomb model.
- Heli rotor: Loke's `chopper-blades-spinning-400x400.png`. **Origin unknown: confirm it is self-made.**
- Missile, boat, bomber engine nacelles, heli stub wings, ground tiles, night tints: made procedurally.

## Sound (`godot-krankluftrum/audio/sfx/`)
| File | Source | Licence |
|------|--------|---------|
| player_shoot, enemy_shoot | pgi, "Machine Gun 002 - triple shot", freesound.org/s/212606 (via Downloads/MachineGun_Tempo.wav) | CC0 |
| boss_explosion, nuke_flash | SamsterBirdies, "Astronomical Explosion", freesound.org/s/760509 | CC0 |
| explosion_small | Airplane_Malte `MissileExplotionSound_01.wav` | **Unknown: ask Malte where it is from** |
| ui_move, ui_select, ui_back | Airplane_Malte `SFX_ButtonClick2.mp3` | **Unknown: ask Malte** |
| wind_loop | Airplane_Malte `Blåst miljöLjud.mp3` | **Unknown: ask Malte** |
| everything else | made with earshot (generated) | own |

Left out on purpose: `669617__gl1tchdotexe__explosion.mp3` is **CC BY-NC 4.0** (not allowed in a paid game), and `Temp_Explosion.wav` looks like an edit of it. `Cannon_Tempo.wav` and `machineGun2_Tempo.wav`: origin unknown, not used.
The original earshot versions of the replaced sounds are kept in `tools/sfx_earshot/`.

## Music (`godot-krankluftrum/audio/music/`)
- theme.ogg: "Big Band Swing Instrumental" (`big-band-swing-instrumental-1123-223354.mp3`), the track Malte used in every level of the Unity version (`Maltel71/Kr-nktLuftrum`, Assets/Audio). File name matches Pixabay's pattern (Pixabay Content License allows use in commercial games, no credit required). **Confirm with Malte it is from Pixabay and note the artist.** -3 dB.
- Not used: "Brummor och tas" (Bill made it for fun), "Ace of Base - The Sign" (copyrighted).

## Code and engine
- Code: Loke, Malte, Fredrik. 3D models: Loke. 2D sprite making, icons, music choice: Malte.
- Godot Engine (MIT). GodotSteam (MIT) once installed.
