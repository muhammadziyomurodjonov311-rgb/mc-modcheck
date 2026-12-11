#!/usr/bin/env python3
"""
mc-modcheck: Lightweight CLI tool to inspect Minecraft Fabric mods,
detect missing dependencies, and verify loader compatibility.
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path


def parse_fabric_mod(jar_path: Path) -> dict | None:
    try:
        with zipfile.ZipFile(jar_path, "r") as archive:
            if "fabric.mod.json" not in archive.namelist():
                return None
            with archive.open("fabric.mod.json") as f:
                data = json.load(f)
                return {
                    "file": jar_path.name,
                    "id": data.get("id", "unknown"),
                    "name": data.get("name", jar_path.stem),
                    "version": data.get("version", "unknown"),
                    "depends": data.get("depends", {}),
                    "breaks": data.get("breaks", {}),
                }
    except (zipfile.BadZipFile, json.JSONDecodeError, KeyError):
        return None


def analyze_mods(mods_dir: Path) -> None:
    if not mods_dir.exists() or not mods_dir.is_dir():
        print(f"[ERROR] Directory not found: {mods_dir}")
        sys.exit(1)

    jar_files = sorted(mods_dir.glob("*.jar"))
    if not jar_files:
        print(f"[INFO] No .jar files found in {mods_dir}")
        return

    installed_mods = {}
    non_fabric_jars = []

    for jar in jar_files:
        info = parse_fabric_mod(jar)
        if info:
            installed_mods[info["id"]] = info
        else:
            non_fabric_jars.append(jar.name)

    print(f"\n=== Found {len(installed_mods)} Fabric Mods ===\n")
    for mod_id, info in installed_mods.items():
        print(f"  - {info['name']} ({mod_id}) v{info['version']} [{info['file']}]")

    if non_fabric_jars:
        print(f"\n=== Non-Fabric / Unrecognized JARs ({len(non_fabric_jars)}) ===")
        for name in non_fabric_jars:
            print(f"  ? {name}")

    # Check dependencies and conflicts
    ignored_ids = {"fabricloader", "minecraft", "java", "fabric"}
    missing_deps = []
    conflicts = []

    for mod_id, info in installed_mods.items():
        for dep_id, req_ver in info["depends"].items():
            if dep_id not in ignored_ids and dep_id not in installed_mods:
                missing_deps.append((info["name"], dep_id, req_ver))

        for break_id, break_ver in info["breaks"].items():
            if break_id in installed_mods:
                conflicts.append((info["name"], installed_mods[break_id]["name"], break_ver))

    print("\n=== Dependency & Conflict Report ===\n")
    if not missing_deps and not conflicts:
        print("  [OK] All dependencies satisfied and no known conflicts detected.")
    else:
        for mod_name, dep_id, req_ver in missing_deps:
            print(f"  [MISSING] '{mod_name}' requires '{dep_id}' ({req_ver})")
        for mod_a, mod_b, ver in conflicts:
            print(f"  [CONFLICT] '{mod_a}' conflicts with '{mod_b}' ({ver})")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect Minecraft Fabric mods folder for missing dependencies and conflicts."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="./mods",
        help="Path to the Minecraft mods directory (default: ./mods)",
    )
    args = parser.parse_args()
    analyze_mods(Path(args.path).expanduser().resolve())


if __name__ == "__main__":
    main()
