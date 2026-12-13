// priority: 10
console.info("[FC6-SkullMine] skullmine_globals.js loaded");

// Settings and small helpers for the Skull Cavern test port.
// The helpers had their own files in Sunlit Valley (globalGeneralUtils.js, globalBlockEntityHandlers.js, ...);
// only what the cavern needs is here, under the same names.
const $SkullMineRegistries = Java.loadClass("net.minecraft.core.registries.BuiltInRegistries");
const $SkullMineRL = Java.loadClass("net.minecraft.resources.ResourceLocation");

// ---- settings -------------------------------------------------------------------------------------------
global.skullCavernDimension = "society:skull_cavern";
global.skullMineHeight = 144; // build height of the cavern: surface + 8 floors of 16 blocks
global.skullMineLastEntryTime = 18000; // no entering after midnight (dayTime % 24000)
global.skullMineRope = "society:cavern_rope"; // rope block between floors
global.skullCavernHardmode = false; // true: blocks placed in the cavern break again after 10 seconds

// ---- helpers --------------------------------------------------------------------------------------------
global.isSkullCavern = (level) => String(level.dimension) === global.skullCavernDimension;

global.getDay = (level) => Math.floor(Number(level.dayTime()) / 24000) + 1;

global.getBlockProperty = (block, name) => String(block.getProperties().get(name));

global.itemExists = (id) => $SkullMineRegistries.ITEM.containsKey($SkullMineRL.parse(String(id)));

global.addItemCooldown = (player, item, ticks) => {
  if (!player || player.isFake()) return;
  const stack = typeof item === "string" ? Item.of(item) : item;
  player.addItemCooldown(stack.getItem(), ticks);
};
