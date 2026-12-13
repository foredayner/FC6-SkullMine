console.info("[FC6-SkullMine] skullmine_recipes.js loaded");

// Test recipes. In Sunlit Valley these were bought from the Blacksmith (geode buster) or found in the cavern
// (magic rope, magic tunnel). Change or remove them when the cavern gets its real place in the pack.
ServerEvents.recipes((e) => {
  e.shaped("society:geode_buster", [" I ", " SI", "S  "], {
    I: "minecraft:iron_ingot",
    S: "minecraft:stick",
  }).id("society:skullmine/geode_buster");
  e.shapeless("2x society:magic_rope", ["minecraft:string", "minecraft:string", "minecraft:string", "minecraft:ender_pearl"])
    .id("society:skullmine/magic_rope");
  e.shapeless("society:magic_tunnel", ["society:magic_rope", "minecraft:ender_pearl"]).id("society:skullmine/magic_tunnel");
});
