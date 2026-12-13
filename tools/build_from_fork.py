#!/usr/bin/env python3
"""Builds the FC6-SkullMine data and assets from the Sunlit Valley Idle fork (1.21.1 NeoForge port).

Usage:  python3 tools/build_from_fork.py <path to sunlit-valley-idle checkout>

Writes kubejs/data/society/** and kubejs/assets/** in this repository. The scripts in
kubejs/startup_scripts/skullmine and kubejs/server_scripts/skullmine are hand-written and are not touched.

What it changes on the way:
- 9 floors: the cavern surface (cavern_top) plus one 16-block floor per cave biome, 144 blocks high.
- No mobs: every spawner list is emptied, monster rooms and the mob structures are left out.
- Only vanilla blocks and the society blocks this pack registers are used in worldgen.
- Loot tables and tags only keep items this pack registers or vanilla items.
- Rope columns get a torch on top of the rock that covers the rope, so ropes can be found.
"""
import json
import os
import re
import shutil
import sys

FORK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
if not FORK or not os.path.isdir(os.path.join(FORK, "kubejs")):
    sys.exit("usage: build_from_fork.py <sunlit-valley-idle checkout>")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(FORK, "kubejs")
OUT = os.path.join(REPO, "kubejs")
SRC_DATA = os.path.join(SRC, "data", "society")
OUT_DATA = os.path.join(OUT, "data", "society")

# ---------------------------------------------------------------- layout
HEIGHT = 144  # build height of the cavern (was 512)
TOP = HEIGHT - 8  # the surface band starts at the last solid slab (y 136)
DEPTH_MAX = 1.8  # depth value at TOP (cavern_top is 1.8..2)
# Floors from the top (2nd floor) to the bottom (9th floor). The 1st floor is cavern_top.
FLOORS = [
    "skull_caves",
    "lush_caverns",
    "frozen_caves",
    "frozen_maelstrom",
    "desert_caves",
    "desert_fault",
    "blackstone_caves",
    "umbra_barrens",
]
# Solid slabs sit at y = 8 + 16k; floor k (from the bottom) is between slab k and slab k+1.
def floor_range(biome):
    k = len(FLOORS) - 1 - FLOORS.index(biome)
    return 8 + 16 * k, 24 + 16 * k


def depth_at(y):
    return round(y / TOP * DEPTH_MAX, 4)


# ---------------------------------------------------------------- id rules
REPLACE = {
    "atmospheric:arid_sand": "minecraft:sand",
    "atmospheric:red_arid_sand": "minecraft:red_sand",
    "atmospheric:red_arid_sandstone": "minecraft:red_sandstone",
    "atmospheric:arid_sandstone": "minecraft:sandstone",
    "create:zinc_ore": "minecraft:copper_ore",
    "create:deepslate_zinc_ore": "minecraft:deepslate_copper_ore",
    "oreganized:lead_ore": "minecraft:iron_ore",
    "oreganized:deepslate_lead_ore": "minecraft:deepslate_iron_ore",
    "oreganized:silver_ore": "minecraft:gold_ore",
    "oreganized:deepslate_silver_ore": "minecraft:deepslate_gold_ore",
    "oreganized:glance": "minecraft:tuff",
    "oreganized:glance_bricks": "minecraft:tuff_bricks",
    "oreganized:polished_glance": "minecraft:polished_tuff",
    "oreganized:spotted_glance": "minecraft:chiseled_tuff",
    "oreganized:red_crystal_glass": "minecraft:red_stained_glass",
    "oreganized:red_crystal_glass_pane": "minecraft:red_stained_glass_pane",
    "quark:blue_corundum_cluster": "minecraft:amethyst_cluster",
    "quark:red_corundum_cluster": "minecraft:amethyst_cluster",
    "quark:waxed_blue_corundum": "minecraft:amethyst_block",
    "quark:waxed_red_corundum": "minecraft:amethyst_block",
    "quark:glow_shroom": "minecraft:brown_mushroom",
    "vintagedelight:salt": "minecraft:calcite",
    "minecraft:pale_moss_block": "minecraft:moss_block",
    "minecraft:pale_moss_carpet": "minecraft:moss_carpet",
    "farmersdelight:rope": "society:cavern_rope",  # our own rope, see skullmine_blocks.js
}
# Features that are left out of every biome.
DROP_FEATURES = {
    "minecraft:monster_room",
    "minecraft:monster_room_deep",
    "minecraft:pale_garden_vegetation",
    "minecraft:pale_garden_flowers",
    "minecraft:flower_pale_garden",
    "society:lush_caverns/bee_hive",
    "society:blackstone_caves/dino_den",
    "society:frozen_maelstrom/spectralibur_chamber",
    "society:umbra_barrens/end_room",
    "society:umbra_barrens/end_room_2",
    "society:umbra_barrens/uni_geode",
    "society:glow_shrooms_extra",
}
OK_NAMESPACES = ("minecraft:", "society:")

# Items this pack registers (keep in sync with startup_scripts/skullmine/skullmine_items.js).
GEODE = ["allanite", "calcite_gem", "celestine", "granite_slate", "jagoite", "jamborite", "limestone_pebble",
         "malachite", "mudstone", "nekoite", "orpiment", "petrified_slime", "sandstone_slate", "slate", "thunder_egg"]
FROZEN = ["aerinite", "esperite", "fairy_stone", "fluorapatite", "geminite", "ghost_crystal", "hematite", "kyanite",
          "lunarite", "marble", "ocean_stone", "opal", "pyrite", "soapstone", "frozen_tear"]
MAGMA = ["baryte", "basalt_shard", "bixbyite", "dolomite", "fire_opal", "helvite", "jasper", "lemon_stone",
         "neptunite", "pure_obsidian", "star_shards", "tigerseye"]
ITEMS = ["magic_rope", "magic_tunnel", "geode", "frozen_geode", "magma_geode", "omni_geode", "geode_buster",
         "prismatic_shard", "sparkstone"] + GEODE + FROZEN + MAGMA
BLOCKS = ["skull_cavern_teleporter", "cavern_air", "cavern_rope", "iridium_ore", "deepslate_iridium_ore", "sparkstone_ore",
          "deepslate_sparkstone_ore", "geode_node", "magma_geode_node", "omni_geode_node", "earth_crystal", "fire_quartz"]
BLOCKS += [f"{t}_boulder" for t in ["stone", "ice", "sandstone", "blackstone", "end_stone"]]
BLOCKS += [f"skull_{t}" for t in ["stone", "permafrost", "sandstone", "arid_sandstone", "blackstone", "end_stone"]]
BLOCKS += [f"{t}_supply_crate" for t in ["oak", "spruce", "palm", "grimwood"]]
BLOCK_ITEMS = [b for b in BLOCKS if b not in ("cavern_air", "cavern_rope")]
SOCIETY_IDS = {f"society:{i}" for i in ITEMS + BLOCKS}


def item_ok(i):
    i = i.lstrip("#")
    return i.startswith("minecraft:") or i in SOCIETY_IDS


# ---------------------------------------------------------------- helpers
def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


# Block states whose properties differ from their replacement.
STATE_REPLACE = {
    "windswept:icicles": {"Name": "minecraft:pointed_dripstone",
                          "Properties": {"thickness": "tip", "vertical_direction": "down", "waterlogged": "false"}},
}


def replace_ids(obj):
    if isinstance(obj, dict):
        if obj.get("Name") in STATE_REPLACE:
            return dict(STATE_REPLACE[obj["Name"]])
        return {k: replace_ids(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [replace_ids(v) for v in obj]
    if isinstance(obj, str):
        return REPLACE.get(obj, obj)
    return obj


def foreign_ids(obj, found):
    if isinstance(obj, dict):
        for v in obj.values():
            foreign_ids(v, found)
    elif isinstance(obj, list):
        for v in obj:
            foreign_ids(v, found)
    elif isinstance(obj, str) and re.fullmatch(r"#?[a-z0-9_.-]+:[a-z0-9_/.-]+", obj):
        if not obj.lstrip("#").startswith(OK_NAMESPACES):
            found.add(obj)
    return found


def feature_ids(placed):
    """Placed feature id -> its file under worldgen/placed_feature."""
    ns, path = placed.split(":", 1)
    return os.path.join(SRC_DATA, "worldgen", "placed_feature", path + ".json")


# ---------------------------------------------------------------- clean
if os.path.isdir(os.path.join(OUT, "data")):
    shutil.rmtree(os.path.join(OUT, "data"))
for sub in ["assets/society", "assets/minecraft"]:
    if os.path.isdir(os.path.join(OUT, sub)):
        shutil.rmtree(os.path.join(OUT, sub))

problems = []

# ---------------------------------------------------------------- dimension type
dt = load(os.path.join(SRC_DATA, "dimension_type", "skull_cavern.json"))
dt["height"] = HEIGHT
dt["logical_height"] = HEIGHT
dt["monster_spawn_light_level"] = 0
dt["monster_spawn_block_light_limit"] = 0
save(os.path.join(OUT_DATA, "dimension_type", "skull_cavern.json"), dt)

# ---------------------------------------------------------------- dimension (biome per floor)
dim = load(os.path.join(SRC_DATA, "dimension", "skull_cavern.json"))
biomes = []
for entry in dim["generator"]["biome_source"]["biomes"]:
    name = entry["biome"].split(":")[1]
    p = dict(entry["parameters"])
    p["temperature"] = [-1, 1]
    if name == "cavern_top":
        p["depth"] = [DEPTH_MAX, 2]
    else:
        lo, hi = floor_range(name)
        p["depth"] = [0 if lo == 8 else depth_at(lo), DEPTH_MAX if hi == TOP else depth_at(hi)]
    biomes.append({"biome": entry["biome"], "parameters": p})
dim["generator"]["biome_source"]["biomes"] = biomes
save(os.path.join(OUT_DATA, "dimension", "skull_cavern.json"), dim)

# ---------------------------------------------------------------- noise settings and density functions
ns = replace_ids(load(os.path.join(SRC_DATA, "worldgen", "noise_settings", "skull_cavern.json")))
ns["noise"]["height"] = HEIGHT
ns["disable_mob_generation"] = True
save(os.path.join(OUT_DATA, "worldgen", "noise_settings", "skull_cavern.json"), ns)
for f in ["noise/cave.json", "noise/stripe.json"]:
    save(os.path.join(OUT_DATA, "worldgen", f), load(os.path.join(SRC_DATA, "worldgen", f)))

for name in ["base", "test", "x", "y", "z"]:
    save(os.path.join(OUT_DATA, "worldgen", "density_function", name + ".json"),
         load(os.path.join(SRC_DATA, "worldgen", "density_function", name + ".json")))
# depth: 0 at the bottom, 1.8 at the top slab, 2 on the surface band
bdf = load(os.path.join(SRC_DATA, "worldgen", "density_function", "biomedf.json"))
bdf["to_y"] = TOP
save(os.path.join(OUT_DATA, "worldgen", "density_function", "biomedf.json"), bdf)
tdf = load(os.path.join(SRC_DATA, "worldgen", "density_function", "toplayerdf.json"))
tdf["min_inclusive"], tdf["max_exclusive"] = TOP, HEIGHT + 4
save(os.path.join(OUT_DATA, "worldgen", "density_function", "toplayerdf.json"), tdf)
cdf = load(os.path.join(SRC_DATA, "worldgen", "density_function", "chakyldf.json"))
cdf["min_inclusive"], cdf["max_exclusive"] = TOP, HEIGHT
cdf["when_in_range"]["argument2"]["from_y"] = TOP
cdf["when_in_range"]["argument2"]["to_y"] = HEIGHT
save(os.path.join(OUT_DATA, "worldgen", "density_function", "chakyldf.json"), cdf)

# ---------------------------------------------------------------- biomes and features
placed_ranges = {}  # society placed feature -> (lo, hi) over every biome that uses it
for b in ["cavern_top"] + FLOORS:
    data = load(os.path.join(SRC_DATA, "worldgen", "biome", b + ".json"))
    for group in data["spawners"]:
        data["spawners"][group] = []
    data["spawn_costs"] = {}
    steps = []
    for step in data["features"]:
        kept = []
        for f in step:
            if f in DROP_FEATURES or not f.startswith(("minecraft:", "society:")):
                continue
            if f in kept:
                continue
            kept.append(f)
            if f.startswith("society:"):
                rng = (TOP, HEIGHT - 1) if b == "cavern_top" else floor_range(b)
                old = placed_ranges.get(f)
                placed_ranges[f] = rng if not old else (min(old[0], rng[0]), max(old[1], rng[1]))
        steps.append(kept)
    data["features"] = steps
    save(os.path.join(OUT_DATA, "worldgen", "biome", b + ".json"), data)

copied_configured = set()


def copy_configured(cid):
    if cid in copied_configured or not cid.startswith("society:"):
        return
    copied_configured.add(cid)
    path = cid.split(":", 1)[1]
    src = os.path.join(SRC_DATA, "worldgen", "configured_feature", path + ".json")
    data = replace_ids(load(src))
    if os.path.basename(path).endswith("ladder") or os.path.basename(path) == "ladder_top":
        # torch (marker) -> rock -> rope, placed downwards from the floor
        data["config"]["layers"].insert(0, {"height": 1, "provider": {
            "type": "minecraft:simple_state_provider", "state": {"Name": "minecraft:torch"}}})
    bad = foreign_ids(data, set())
    if bad:
        problems.append(f"configured_feature {cid}: {sorted(bad)}")
    save(os.path.join(OUT_DATA, "worldgen", "configured_feature", path + ".json"), data)
    # nested configured features (random_patch, simple_random_selector, ...)
    for ref in re.findall(r'"(society:[a-z0-9_/]+)"', json.dumps(data)):
        p = os.path.join(SRC_DATA, "worldgen", "configured_feature", ref.split(":", 1)[1] + ".json")
        if os.path.isfile(p):
            copy_configured(ref)
        pp = os.path.join(SRC_DATA, "worldgen", "placed_feature", ref.split(":", 1)[1] + ".json")
        if os.path.isfile(pp) and ref not in placed_ranges:
            copy_placed(ref, None)


def copy_placed(pid, rng):
    path = pid.split(":", 1)[1]
    data = replace_ids(load(feature_ids(pid)))
    for mod in data.get("placement", []):
        if mod.get("type") == "minecraft:height_range" and rng:
            mod["height"] = {"type": "minecraft:uniform", "min_inclusive": {"absolute": rng[0]},
                             "max_inclusive": {"absolute": rng[1]}}
    feat = data["feature"]
    if isinstance(feat, str):
        copy_configured(feat)
    else:
        for ref in re.findall(r'"(society:[a-z0-9_/]+)"', json.dumps(feat)):
            copy_configured(ref)
    bad = foreign_ids(data, set())
    if bad:
        problems.append(f"placed_feature {pid}: {sorted(bad)}")
    save(os.path.join(OUT_DATA, "worldgen", "placed_feature", path + ".json"), data)


for pid, rng in sorted(placed_ranges.items()):
    copy_placed(pid, rng)

# ---------------------------------------------------------------- loot tables
def clean_entries(entries):
    out = []
    for e in entries:
        t = e.get("type", "")
        if "children" in e:
            e["children"] = clean_entries(e["children"])
            if not e["children"]:
                continue
        if t == "minecraft:item" and not item_ok(e["name"]):
            continue
        if t == "minecraft:tag" and not item_ok("#" + e["name"]):
            continue
        if t == "minecraft:loot_table":
            continue
        out.append(e)
    return out


for b in BLOCKS:
    src = os.path.join(SRC_DATA, "loot_table", "blocks", b + ".json")
    if not os.path.isfile(src):
        continue
    data = replace_ids(load(src))
    pools = []
    for pool in data.get("pools", []):
        pool["entries"] = clean_entries(pool["entries"])
        if pool["entries"]:
            pools.append(pool)
    data["pools"] = pools
    data.pop("forge:conditions", None)
    data.setdefault("type", "minecraft:block")
    save(os.path.join(OUT_DATA, "loot_table", "blocks", b + ".json"), data)

# ---------------------------------------------------------------- tags
def clean_tag(values, check):
    out = []
    for v in values:
        vid = v["id"] if isinstance(v, dict) else v
        vid = REPLACE.get(vid, vid)
        if check(vid) and vid not in [o if isinstance(o, str) else o["id"] for o in out]:
            out.append(vid)
    return out


block_ok = lambda i: i.startswith("minecraft:") or i in SOCIETY_IDS
for t in ["skull_cavern_bomb_denied", "skull_cavern_regens", "skull_cavern_unplacable"]:
    data = load(os.path.join(SRC_DATA, "tags", "block", t + ".json"))
    save(os.path.join(OUT_DATA, "tags", "block", t + ".json"), {"values": clean_tag(data["values"], block_ok)})
for t in ["geodes", "geode_junk", "geode_bonus", "geode_treasure", "frozen_geode_bonus", "frozen_geode_treasure",
          "magma_geode_bonus", "magma_geode_treasure", "omni_geode_bonus", "omni_geode_treasure", "omni_geode_special"]:
    data = load(os.path.join(SRC_DATA, "tags", "item", t + ".json"))
    item_check = lambda i: i.startswith("#society:") or i.startswith("minecraft:") or i in SOCIETY_IDS
    save(os.path.join(OUT_DATA, "tags", "item", t + ".json"), {"values": clean_tag(data["values"], item_check)})
save(os.path.join(OUT, "data", "society", "tags", "worldgen", "biome", "is_skull_cavern.json"),
     {"values": [f"society:{b}" for b in ["cavern_top"] + FLOORS]})
save(os.path.join(OUT, "data", "society", "tags", "worldgen", "biome", "is_cold_floor.json"),
     {"values": ["society:frozen_caves", "society:frozen_maelstrom"]})

# ---------------------------------------------------------------- assets
SRC_ASSETS = os.path.join(SRC, "assets")
for m in ["earth_crystal", "fire_quartz"]:
    save(os.path.join(OUT, "assets", "society", "models", "block", "kubejs", m + ".json"),
         load(os.path.join(SRC_ASSETS, "society", "models", "block", "kubejs", m + ".json")))

# placeholder sprites (vanilla textures) for every society texture the scripts use
startup = open(os.path.join(REPO, "kubejs", "startup_scripts", "skullmine", "skullmine_blocks.js"), encoding="utf-8").read()
startup += open(os.path.join(REPO, "kubejs", "startup_scripts", "skullmine", "skullmine_items.js"), encoding="utf-8").read()
atlas_src = load(os.path.join(SRC_ASSETS, "minecraft", "atlases", "blocks.json"))["sources"]
by_sprite = {s["sprite"]: s for s in atlas_src if s.get("type") == "single"}
wanted = set(re.findall(r'"(society:(?:block|item)/[a-z0-9_/]+)"', startup))
for t in ["stone", "ice", "sandstone", "blackstone", "end_stone"]:
    wanted |= {f"society:block/{t}_boulder", f"society:block/{t}_boulder_top"}
for t in ["oak", "spruce", "palm", "grimwood"]:
    wanted |= {f"society:block/{t}_supply_crate", f"society:block/{t}_supply_crate_top"}
wanted |= {f"society:block/{b}" for b in ["iridium_ore", "deepslate_iridium_ore", "sparkstone_ore",
                                         "deepslate_sparkstone_ore", "geode_node", "magma_geode_node", "omni_geode_node"]}
for g, folder in [(GEODE, "geode"), (FROZEN, "frozen_geode"), (MAGMA, "magma_geode")]:
    wanted |= {f"society:item/{folder}/{i}" for i in g}
wanted |= {"society:item/geode/geode", "society:item/frozen_geode/frozen_geode", "society:item/magma_geode/magma_geode",
           "society:item/geode/earth_crystal", "society:item/magma_geode/fire_quartz"}
sources = []
for w in sorted(wanted):
    if "${" in w:
        continue
    if w in by_sprite:
        sources.append(by_sprite[w])
    else:
        problems.append(f"no placeholder sprite for {w}")
save(os.path.join(OUT, "assets", "minecraft", "atlases", "blocks.json"), {"sources": sources})

# lang
def lang_subset(code):
    p = os.path.join(SRC_ASSETS, "society", "lang", code + ".json")
    if not os.path.isfile(p):
        return {}
    full = load(p)
    keep = {}
    for k, v in full.items():
        if k.startswith("biome.society.") or k.startswith("society.skull_cavern.") or \
                k.startswith("item.society.magic_rope") or k.startswith("item.society.magic_tunnel") or \
                k in ("item.society.geode_buster.description", "item.society.geode.description"):
            keep[k] = v
        else:
            m = re.fullmatch(r"(block|item)\.society\.([a-z0-9_]+)", k)
            if m and f"society:{m.group(2)}" in SOCIETY_IDS:
                keep[k] = v
    return keep


for code in ["en_us", "ko_kr"]:
    data = lang_subset(code)
    extra_path = os.path.join(REPO, "tools", "lang_extra", code + ".json")
    if os.path.isfile(extra_path):
        data.update(load(extra_path))
    save(os.path.join(OUT, "assets", "society", "lang", code + ".json"), dict(sorted(data.items())))

print("built into", OUT)
if problems:
    print("PROBLEMS:")
    for p in problems:
        print("  -", p)
    sys.exit(1)
