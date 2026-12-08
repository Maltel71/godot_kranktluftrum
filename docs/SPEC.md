# KränktLuftRum: game spec (v1, Steam release)

From the interview on 2026-12-08. Code gets rewritten from scratch; the old component code and Malte's test level go to `old/`.

## Core
- 2D vertical shooter, Godot 4.6, GL Compatibility. Portrait play area 1080x1920, letterboxed on 16:9 with HUD in the side bars.
- Player: Saab 21 (Tre Kronor decal). Easy solo game: HP bar, repair pickups, checkpoint halfway through each level and before the boss. Dying restarts from the last checkpoint. Unlimited retries.
- Controls: keyboard (WASD/arrows move, Space shoot, F flare, Q bomb, Esc pause) and gamepad/Steam Deck (stick/dpad, A shoot, X flare, B bomb, Start pause). Rebind not needed for v1.
- Systems: weapon upgrades (power level 1 to 4, drop one level on death), enemy homing missiles + player flares (missiles chase the nearest flare first), bombs on ground targets, score + combo, best score per level, level select once a level is unlocked.
- Tone: Sweden defends its airspace from a made-up enemy, a bit funny. No real countries named.
- Languages: English + Swedish, switched in Options.
- Level length about 4 min with the boss. Whole game about 20-25 min.

## Levels
| # | Map | Enemies | End |
|---|-----|---------|-----|
| 1 | Village/countryside (houses, church, silo) | planes diving from the top, a few helicopters | Boss: KV-2 tank column (ground, bombs work best) |
| 2 | Coast/sea | more helis that hover and spray bullet patterns, missile trucks on the shore | Boss: giant attack helicopter, bullet storms |
| 3 | Air base (hangars, berg hangar) | planes, helis, missile trucks, AA | Boss: armored blimp, turrets shot off one by one, then the core |
| 4 | Nuclear plant | everything, denser | Boss: huge bomber with several gun stations |
| 5 | Enemy capital at night | none | Calm cutscene flight, player flies the nuke plane, drops the nuke, flash, cartoon mushroom cloud, ending + credits |

## Art and audio
- Sprites rendered top-down from the FBX models in `Desktop/saker/Kränktluftrum` with a Blender script (scripts stay in the repo so they can be re-run).
- SFX generated with earshot. Music: empty slots for now (one per level + menu + boss).

## Steam
- Achievements through GodotSteam (test App ID 480 until the real one exists) with a local fallback, so the game runs without Steam.

## Achievements (16)
| ID | Name | How |
|----|------|-----|
| ACH_LEVEL_1 | Tanks, But No Tanks | Beat the KV-2 tank column |
| ACH_LEVEL_2 | Chopped | Beat the giant helicopter |
| ACH_LEVEL_3 | Pop Goes the Blimp | Beat the armored blimp |
| ACH_LEVEL_4 | Bomber Down | Beat the huge bomber |
| ACH_FINISH | Airspace Restored | Finish the game |
| ACH_FLAWLESS | Untouchable | Finish any level without taking damage |
| ACH_NO_REPAIR | Duct Tape Only | Finish a level without picking up a repair |
| ACH_CLOSE_CALL | Running on Fumes | Beat a boss with under 10% HP |
| ACH_MAX_POWER | Fully Armed | Reach weapon power 4 |
| ACH_FLARES | Fireworks Show | 25 missiles fooled by your flares |
| ACH_BOMBS | Bombs Away | Destroy 50 ground targets with bombs |
| ACH_HELIS | Rotor Collector | Shoot down 100 helicopters |
| ACH_ACE | Ace of the North | Shoot down 1000 enemies in total |
| ACH_TURRETS | Turret Surgeon | Destroy every blimp turret before its core |
| ACH_SCORE | Show-Off | 100 000 points in one level |
| ACH_FIKA | Fika Break | Pause during a boss fight |

## Done means
- All 5 levels playable start to end with no errors in the log.
- Headless tests: player move/shoot/damage/death/checkpoint, wave spawner, each boss dies and the level ends, missile-flare priority, save file (unlocks, best scores, settings, achievement counters), achievements unlock once.
- Windows export builds and runs.
- [[App launch checklist]] items that apply to a game run before release.
