console.info("[FC6-SkullMine] skullmine_loot.js loaded");

// Extra drops in the Skull Cavern (needs LootJS). A trimmed version of miningLoot.js from Sunlit Valley Idle
// (github.com/blouflashdb/sunlit-valley-idle, GPL-3.0): the skill-stage rules are gone, only the cavern rules stay.
//   ores in the cavern:         4% omni geode, 10% frozen geode on the frozen floors
//   omni geode node:            5% prismatic shard (Sunlit: 30% with the Prismatic Prospector perk)
// The normal drops of every block are in kubejs/data/society/loot_table/blocks.
const $SkullLootParams = Java.loadClass("net.minecraft.world.level.storage.loot.parameters.LootContextParams");
const $SkullLootRegistries = Java.loadClass("net.minecraft.core.registries.BuiltInRegistries");
const $SkullLootRL = Java.loadClass("net.minecraft.resources.ResourceLocation");
const $SkullLootBlockPos = Java.loadClass("net.minecraft.core.BlockPos");
const $SkullLootComponents = Java.loadClass("net.minecraft.core.component.DataComponents");
const $SkullLootEnchantments = Java.loadClass("net.minecraft.world.item.enchantment.ItemEnchantments");

const skullLootBlocks = (ids) => ids.filter((id) => $SkullLootRegistries.BLOCK.containsKey($SkullLootRL.parse(id)));

const skullMineOres = skullLootBlocks([
  "minecraft:coal_ore",
  "minecraft:copper_ore",
  "minecraft:deepslate_copper_ore",
  "minecraft:iron_ore",
  "minecraft:deepslate_iron_ore",
  "minecraft:gold_ore",
  "minecraft:deepslate_gold_ore",
  "minecraft:redstone_ore",
  "minecraft:deepslate_redstone_ore",
  "minecraft:lapis_ore",
  "minecraft:deepslate_lapis_ore",
  "minecraft:diamond_ore",
  "minecraft:deepslate_diamond_ore",
  "minecraft:emerald_ore",
  "minecraft:deepslate_emerald_ore",
  "society:iridium_ore",
  "society:deepslate_iridium_ore",
  "society:sparkstone_ore",
  "society:deepslate_sparkstone_ore",
]);
const skullMineFrozenFloors = ["society:frozen_caves", "society:frozen_maelstrom"];

const skullLootSilk = (tool) => {
  if (!tool || tool.isEmpty()) return false;
  let found = false;
  tool.getOrDefault($SkullLootComponents.ENCHANTMENTS, $SkullLootEnchantments.EMPTY).keySet().forEach((holder) => {
    if (String(holder.unwrapKey().get().location()) === "minecraft:silk_touch") found = true;
  });
  return found;
};

// What a rule checks about one broken block: null outside the cavern.
const skullLootState = (context) => {
  let origin = context.getParamOrNull($SkullLootParams.ORIGIN);
  if (!origin) return null;
  let level = context.getLevel();
  if (!global.isSkullCavern(level)) return null;
  let pos = $SkullLootBlockPos.containing(origin);
  let entity = context.getParamOrNull($SkullLootParams.THIS_ENTITY);
  let biome = level.getBiome(pos).unwrapKey().get().location();
  return {
    player: entity && entity.isPlayer() ? entity : null,
    silk: skullLootSilk(context.getParamOrNull($SkullLootParams.TOOL)),
    biome: String(biome),
  };
};

// rule: { item, chance, player (a player broke it), silk: false (not with silk touch), biomes: [ids] }
const addSkullLootRule = (e, blocks, rule) => {
  if (blocks.length === 0 || !global.itemExists(rule.item)) return;
  e.addBlockModifier(blocks).customAction((context, loot) => {
    let state = skullLootState(context);
    if (!state) return;
    if (rule.player && !state.player) return;
    if (rule.silk === false && state.silk) return;
    if (rule.biomes && rule.biomes.indexOf(state.biome) === -1) return;
    if (Math.random() >= rule.chance) return;
    loot.addItem(Item.of(rule.item));
  });
};

LootJS.modifiers((e) => {
  addSkullLootRule(e, skullMineOres, { player: true, silk: false, chance: 0.04, item: "society:omni_geode" });
  addSkullLootRule(e, skullMineOres, {
    player: true,
    silk: false,
    chance: 0.1,
    biomes: skullMineFrozenFloors,
    item: "society:frozen_geode",
  });
  addSkullLootRule(e, skullLootBlocks(["society:omni_geode_node"]), { chance: 0.05, item: "society:prismatic_shard" });
});
