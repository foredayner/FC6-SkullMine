console.info("[FC6-SkullMine] skullmine_command.js loaded");

// /skullmine        enter the Skull Cavern above where you stand (until midnight)
// /skullmine leave  go back to your bed / world spawn
// Test entrance: anyone may use it. Later this can become an NPC or a block (see README).
ServerEvents.commandRegistry((e) => {
  const { commands: Commands } = e;
  e.register(
    Commands.literal("skullmine")
      .requires((source) => source.hasPermission(0))
      .executes((ctx) => {
        let player = ctx.source.getPlayerOrException();
        return global.enterSkullMine(player, ctx.source.server) ? 1 : 0;
      })
      .then(
        Commands.literal("leave").executes((ctx) => {
          let player = ctx.source.getPlayerOrException();
          return global.leaveSkullMine(player, ctx.source.server) ? 1 : 0;
        })
      )
  );
});
