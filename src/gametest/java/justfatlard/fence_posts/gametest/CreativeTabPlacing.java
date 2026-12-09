package justfatlard.fence_posts.gametest;

import java.util.List;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;

/**
 * Every post slab sits in Building Blocks straight after the vanilla fence or wall it is cut from,
 * and the mod has no creative tab of its own. The retired crafted posts have no entry at all.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "fence-posts";

	private static final List<String> FENCES = List.of("oak", "spruce", "birch", "jungle", "acacia", "dark_oak",
		"mangrove", "cherry", "pale_oak", "poplar", "bamboo", "crimson", "warped", "nether_brick");
	private static final List<String> WALLS = List.of("cobblestone", "mossy_cobblestone", "stone_brick",
		"mossy_stone_brick", "granite", "diorite", "andesite", "cobbled_deepslate", "polished_deepslate",
		"deepslate_brick", "deepslate_tile", "tuff", "polished_tuff", "tuff_brick", "brick", "mud_brick",
		"resin_brick", "sandstone", "red_sandstone", "cinnabar", "polished_cinnabar", "cinnabar_brick", "sulfur",
		"polished_sulfur", "sulfur_brick", "prismarine", "nether_brick", "red_nether_brick", "blackstone",
		"polished_blackstone", "polished_blackstone_brick", "end_stone_brick", "packed_ice_brick", "snow_brick",
		"calcite", "polished_calcite", "polished_calcite_brick");

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> {
			CreativePlacing placing = CreativePlacing.check(session, MOD_ID);
			for (String fence : FENCES) {
				placing.after(CreativeModeTabs.BUILDING_BLOCKS, vanilla(fence + "_fence"), ours(fence + "_fence_post_slab"));
			}
			for (String wall : WALLS) {
				placing.after(CreativeModeTabs.BUILDING_BLOCKS, vanilla(wall + "_wall"), ours(wall + "_wall_post_slab"));
			}
			placing.verify();
		});
		System.out.println("[fence-posts test] PASSED CreativeTabPlacing");
	}

	private static Item vanilla(String path) {
		return BuiltInRegistries.ITEM.getValue(Identifier.withDefaultNamespace(path));
	}

	private static Item ours(String path) {
		Identifier id = Identifier.fromNamespaceAndPath(MOD_ID, path);
		if (!BuiltInRegistries.ITEM.containsKey(id)) throw new AssertionError(id + " is not registered");
		return BuiltInRegistries.ITEM.getValue(id);
	}
}
