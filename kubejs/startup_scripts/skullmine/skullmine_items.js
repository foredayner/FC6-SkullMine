console.info("[FC6-SkullMine] skullmine_items.js loaded");

// Items of the Skull Cavern (from the Sunlit Valley registerItems.js). The textures are vanilla placeholders,
// set in kubejs/assets/minecraft/atlases/blocks.json.
// Keep these lists in sync with GEODE / FROZEN / MAGMA in tools/build_from_fork.py.
const skullMineGeodeMinerals = [
  "allanite", "calcite_gem", "celestine", "granite_slate", "jagoite", "jamborite", "limestone_pebble", "malachite",
  "mudstone", "nekoite", "orpiment", "petrified_slime", "sandstone_slate", "slate", "thunder_egg",
];
const skullMineFrozenMinerals = [
  "aerinite", "esperite", "fairy_stone", "fluorapatite", "geminite", "ghost_crystal", "hematite", "kyanite",
  "lunarite", "marble", "ocean_stone", "opal", "pyrite", "soapstone", "frozen_tear",
];
const skullMineMagmaMinerals = [
  "baryte", "basalt_shard", "bixbyite", "dolomite", "fire_opal", "helvite", "jasper", "lemon_stone", "neptunite",
  "pure_obsidian", "star_shards", "tigerseye",
];

StartupEvents.registry("item", (e) => {
  e.create("society:magic_rope").texture("society:item/magic_rope");
  e.create("society:magic_tunnel").texture("society:item/magic_tunnel");
  e.create("society:prismatic_shard").texture("society:item/prismatic_shard");
  e.create("society:sparkstone").texture("society:item/sparkstone");
  e.create("society:geode_buster").texture("society:item/geode_buster").maxStackSize(16);

  e.create("society:geode").texture("society:item/geode/geode");
  e.create("society:frozen_geode").texture("society:item/frozen_geode/frozen_geode");
  e.create("society:magma_geode").texture("society:item/magma_geode/magma_geode");
  e.create("society:omni_geode").texture("society:item/omni_geode");

  skullMineGeodeMinerals.forEach((id) => e.create(`society:${id}`).texture(`society:item/geode/${id}`));
  skullMineFrozenMinerals.forEach((id) => e.create(`society:${id}`).texture(`society:item/frozen_geode/${id}`));
  skullMineMagmaMinerals.forEach((id) => e.create(`society:${id}`).texture(`society:item/magma_geode/${id}`));
});
