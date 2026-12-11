# mc-modcheck

A fast, zero-dependency CLI utility for inspecting Minecraft Fabric mod directories, detecting missing dependencies, and catching incompatible mod conflicts before launching the game.

## Why mc-modcheck?
When building custom Fabric modpacks (especially performance and shader setups), missing library mods or incompatible versions often lead to cryptic crash logs. `mc-modcheck` reads `fabric.mod.json` metadata directly from `.jar` archives and generates an instant compatibility report.

## Features
- **Zero external dependencies**: Uses only the Python 3.10+ standard library.
- **Metadata extraction**: Lists mod IDs, human-readable names, and versions.
- **Dependency verification**: Flags missing required libraries before launch.
- **Conflict detection**: Checks `breaks` fields across all installed mods.

## Usage

```bash
python3 modcheck.py
python3 modcheck.py ~/.minecraft/mods
