package justfatlard.fence_posts.gametest;

import java.util.ArrayList;
import java.util.List;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Every wall the game has crafts into post slabs (the README's promise), and each new wall's post
 * slab breaks to the tool its block does: a shovel for snow bricks, a pickaxe for the rest.
 */
public final class EveryWallHasASlab implements FabricClientGameTest {
	private static final String MOD_ID = "fence-posts";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> {
			List<String> wrong = new ArrayList<>();
			session.onServer(server -> {
				ServerLevel level = server.overworld();
				for (Block wall : BuiltInRegistries.BLOCK) {
					if (!(wall instanceof WallBlock)) continue;
					Identifier id = BuiltInRegistries.BLOCK.getKey(wall);
					if (!id.getNamespace().equals("minecraft")) continue;
					String slabName = id.getPath() + "_post_slab";
					Identifier slabId = Identifier.fromNamespaceAndPath(MOD_ID, slabName);
					if (!BuiltInRegistries.BLOCK.containsKey(slabId)) {
						wrong.add(id + " has no post slab");
						continue;
					}
					CraftingInput input = CraftingInput.of(1, 1, List.of(new ItemStack(wall.asItem())));
					boolean crafts = server.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, input, level)
						.map(holder -> holder.id().identifier().equals(slabId)).orElse(false);
					if (!crafts) wrong.add(id + " does not craft into " + slabId);
				}

				dropsTo(level, "snow_brick_wall_post_slab", new ItemStack(Items.IRON_SHOVEL), new ItemStack(Items.IRON_PICKAXE), wrong);
				for (String name : List.of("packed_ice_brick", "calcite", "polished_calcite", "polished_calcite_brick")) {
					dropsTo(level, name + "_wall_post_slab", new ItemStack(Items.IRON_PICKAXE), new ItemStack(Items.IRON_SHOVEL), wrong);
				}
			});
			if (!wrong.isEmpty()) throw new AssertionError(String.join("; ", wrong));
			System.out.println("[fence-posts test] PASSED EveryWallHasASlab");
		});
	}

	/** The slab drops itself to {@code right}, digs fast with it, and gives nothing to {@code other}. */
	private static void dropsTo(ServerLevel level, String name, ItemStack right, ItemStack other, List<String> wrong) {
		Block block = BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(MOD_ID, name));
		BlockState state = block.defaultBlockState();
		if (!state.requiresCorrectToolForDrops()) wrong.add(name + " drops to a bare hand");
		if (!right.isCorrectToolForDrops(state)) wrong.add(name + " does not drop to a " + right.getItem());
		if (right.getDestroySpeed(state) <= 1.0f) wrong.add(name + " is not dug any faster by a " + right.getItem());
		if (other.isCorrectToolForDrops(state)) wrong.add(name + " drops to a " + other.getItem() + ", which its block does not");
		List<ItemStack> drops = Block.getDrops(state, level, BlockPos.ZERO, null, null, right);
		if (drops.size() != 1 || drops.get(0).getItem() != block.asItem()) wrong.add(name + " drops " + drops + " rather than itself");
	}
}
