#!/usr/bin/env python3
import json
import os

MOD_ID = "fence-posts"
BASE_PATH = "src/main/resources"

# Display transforms for 3D item rendering
DISPLAY_TRANSFORMS = {
    "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}
}


def create_parent_model(inset, y_from, y_to):
    """Create a parent model with given inset (from edge) and Y range.
    Inset 6 = 4x4 centered (fence posts), inset 4 = 8x8 centered (wall posts)."""
    far = 16 - inset
    # Side UV: map the Y range onto the texture. Bottom of texture = Y=0, top = Y=16.
    side_uv_top = 16 - y_to
    side_uv_bottom = 16 - y_from
    return {
        "textures": {"particle": "#texture"},
        "display": DISPLAY_TRANSFORMS,
        "elements": [{
            "from": [inset, y_from, inset], "to": [far, y_to, far],
            "faces": {
                "down":  {"uv": [inset, inset, far, far], "texture": "#texture"},
                "up":    {"uv": [inset, inset, far, far], "texture": "#texture"},
                "north": {"uv": [inset, side_uv_top, far, side_uv_bottom], "texture": "#texture"},
                "south": {"uv": [inset, side_uv_top, far, side_uv_bottom], "texture": "#texture"},
                "west":  {"uv": [inset, side_uv_top, far, side_uv_bottom], "texture": "#texture"},
                "east":  {"uv": [inset, side_uv_top, far, side_uv_bottom], "texture": "#texture"}
            }
        }]
    }


# Fence types: (base_name, texture, is_burnable, mineable_tool)
# mineable_tool: "axe" or "pickaxe"
FENCE_TYPES = [
    ("oak", "minecraft:block/oak_planks", True, "axe"),
    ("spruce", "minecraft:block/spruce_planks", True, "axe"),
    ("birch", "minecraft:block/birch_planks", True, "axe"),
    ("jungle", "minecraft:block/jungle_planks", True, "axe"),
    ("acacia", "minecraft:block/acacia_planks", True, "axe"),
    ("dark_oak", "minecraft:block/dark_oak_planks", True, "axe"),
    ("mangrove", "minecraft:block/mangrove_planks", True, "axe"),
    ("cherry", "minecraft:block/cherry_planks", True, "axe"),
    ("bamboo", "minecraft:block/bamboo_planks", True, "axe"),
    ("crimson", "minecraft:block/crimson_planks", False, "axe"),
    ("warped", "minecraft:block/warped_planks", False, "axe"),
    ("pale_oak", "minecraft:block/pale_oak_planks", True, "axe"),
    ("nether_brick", "minecraft:block/nether_bricks", False, "pickaxe"),
    ("poplar", "minecraft:block/poplar_planks", True, "axe"),
]

# Wall types: (base_name, texture[, mineable_tool]) -- pickaxe-mineable unless a tool is named.
# Snow bricks drop only to a shovel in vanilla, so their post slab is a shovel's too.
WALL_TYPES = [
    ("cobblestone", "minecraft:block/cobblestone"),
    ("mossy_cobblestone", "minecraft:block/mossy_cobblestone"),
    ("stone_brick", "minecraft:block/stone_bricks"),
    ("mossy_stone_brick", "minecraft:block/mossy_stone_bricks"),
    ("brick", "minecraft:block/bricks"),
    ("mud_brick", "minecraft:block/mud_bricks"),
    ("sandstone", "minecraft:block/sandstone"),
    ("red_sandstone", "minecraft:block/red_sandstone"),
    ("granite", "minecraft:block/granite"),
    ("diorite", "minecraft:block/diorite"),
    ("andesite", "minecraft:block/andesite"),
    ("prismarine", "minecraft:block/prismarine"),
    ("nether_brick", "minecraft:block/nether_bricks"),
    ("red_nether_brick", "minecraft:block/red_nether_bricks"),
    ("end_stone_brick", "minecraft:block/end_stone_bricks"),
    ("blackstone", "minecraft:block/blackstone"),
    ("polished_blackstone", "minecraft:block/polished_blackstone"),
    ("polished_blackstone_brick", "minecraft:block/polished_blackstone_bricks"),
    ("cobbled_deepslate", "minecraft:block/cobbled_deepslate"),
    ("polished_deepslate", "minecraft:block/polished_deepslate"),
    ("deepslate_brick", "minecraft:block/deepslate_bricks"),
    ("deepslate_tile", "minecraft:block/deepslate_tiles"),
    ("tuff", "minecraft:block/tuff"),
    ("polished_tuff", "minecraft:block/polished_tuff"),
    ("tuff_brick", "minecraft:block/tuff_bricks"),
    ("resin_brick", "minecraft:block/resin_bricks"),
    ("cinnabar", "minecraft:block/cinnabar"),
    ("cinnabar_brick", "minecraft:block/cinnabar_bricks"),
    ("polished_cinnabar", "minecraft:block/polished_cinnabar"),
    ("sulfur", "minecraft:block/sulfur"),
    ("sulfur_brick", "minecraft:block/sulfur_bricks"),
    ("polished_sulfur", "minecraft:block/polished_sulfur"),
    ("packed_ice_brick", "minecraft:block/packed_ice_bricks"),
    ("snow_brick", "minecraft:block/snow_bricks", "shovel"),
    ("calcite", "minecraft:block/calcite"),
    ("polished_calcite", "minecraft:block/polished_calcite"),
    ("polished_calcite_brick", "minecraft:block/polished_calcite_bricks"),
]

# Materials that had a crafted post before 3.0. Those blocks stay registered, with no recipe, so
# worlds holding one keep it; materials added since get the slab alone.
LEGACY_POSTS = {
    "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo",
    "crimson", "warped", "pale_oak", "nether_brick",
    "cobblestone", "mossy_cobblestone", "stone_brick", "mossy_stone_brick", "brick", "mud_brick",
    "sandstone", "red_sandstone", "granite", "diorite", "andesite", "prismarine", "red_nether_brick",
    "end_stone_brick", "blackstone", "polished_blackstone", "polished_blackstone_brick",
    "cobbled_deepslate", "polished_deepslate", "deepslate_brick", "deepslate_tile", "tuff",
    "polished_tuff", "tuff_brick",
}


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def create_child_model(parent, texture):
    """Child model referencing a parent, only overriding the texture."""
    return {
        "parent": f"{MOD_ID}:block/parent/{parent}",
        "textures": {"texture": texture}
    }


def create_simple_blockstate(name):
    """Blockstate for full posts (waterlogged only)."""
    return {
        "variants": {
            "waterlogged=false": {"model": f"{MOD_ID}:block/{name}"},
            "waterlogged=true": {"model": f"{MOD_ID}:block/{name}"}
        }
    }


def create_slab_blockstate(name):
    """Blockstate for slabs (type + waterlogged)."""
    return {
        "variants": {
            "type=bottom,waterlogged=false": {"model": f"{MOD_ID}:block/{name}_bottom"},
            "type=bottom,waterlogged=true": {"model": f"{MOD_ID}:block/{name}_bottom"},
            "type=top,waterlogged=false": {"model": f"{MOD_ID}:block/{name}_top"},
            "type=top,waterlogged=true": {"model": f"{MOD_ID}:block/{name}_top"},
            "type=double,waterlogged=false": {"model": f"{MOD_ID}:block/{name}_double"},
            "type=double,waterlogged=true": {"model": f"{MOD_ID}:block/{name}_double"}
        }
    }


def create_item_model(name):
    return {"parent": f"{MOD_ID}:block/{name}"}


def create_item_definition(name):
    return {"model": {"type": "minecraft:model", "model": f"{MOD_ID}:item/{name}"}}


def create_slab_recipe(name, source):
    """Recipe: 1 fence or wall -> 2 slabs."""
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "building",
        "ingredients": [source],
        "result": {"id": f"{MOD_ID}:{name}", "count": 2}
    }


def create_slab_advancement(name, source):
    """Unlocks the slab recipe on first holding its fence or wall."""
    return {
        "parent": "minecraft:recipes/root",
        "criteria": {
            "has_ingredient": {
                "conditions": {"items": [{"items": source}]},
                "trigger": "minecraft:inventory_changed"
            },
            "has_the_recipe": {
                "conditions": {"recipes": f"{MOD_ID}:{name}"},
                "trigger": "minecraft:recipe_unlocked"
            }
        },
        "requirements": [["has_the_recipe", "has_ingredient"]],
        "rewards": {"recipes": [f"{MOD_ID}:{name}"]}
    }


def create_loot_table(name):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "entries": [{"type": "minecraft:item", "name": f"{MOD_ID}:{name}"}],
            "condition": {"type": "minecraft:survives_explosion"}
        }]
    }


def create_slab_loot_table(name):
    """Slab drops 1 normally, 2 when double. The game's current loot shape: one condition object,
    the state read with match_block, functions under "modifier"; the older list shape loads and
    does nothing."""
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "entries": [{
                "type": "minecraft:item",
                "name": f"{MOD_ID}:{name}",
                "modifier": [{
                    "type": "minecraft:set_count",
                    "count": 2,
                    "condition": {
                        "type": "minecraft:match_block",
                        "blocks": f"{MOD_ID}:{name}",
                        "state": {"type": "double"}
                    }
                }]
            }],
            "condition": {"type": "minecraft:survives_explosion"}
        }]
    }


def create_tag(values):
    """Create a block/item tag file."""
    return {
        "replace": False,
        "values": values
    }


def write_json(path, data, indent='\t', newline=False):
    ensure_dir(os.path.dirname(path))
    with open(path, 'w') as f:
        json.dump(data, f, indent=indent)
        if newline:
            f.write('\n')


def main():
    assets_path = f"{BASE_PATH}/assets/{MOD_ID}"
    data_path = f"{BASE_PATH}/data/{MOD_ID}"
    mc_tags_path = f"{BASE_PATH}/data/minecraft/tags/block"

    lang = {}
    stats = {"fence_posts": 0, "fence_slabs": 0, "wall_posts": 0, "wall_slabs": 0}

    # Collect block IDs for tags
    mineable = {"axe": [], "pickaxe": [], "shovel": []}
    fence_tag_entries = []
    wall_tag_entries = []

    # Generate parent models (6 total: fence post/slab + wall post/slab)
    parents = {
        "fence_post":             (6, 0, 16),
        "fence_post_slab_bottom": (6, 0, 8),
        "fence_post_slab_top":    (6, 8, 16),
        "wall_post":              (4, 0, 16),
        "wall_post_slab_bottom":  (4, 0, 8),
        "wall_post_slab_top":     (4, 8, 16),
    }
    for name, (inset, y_from, y_to) in parents.items():
        write_json(f"{assets_path}/models/block/parent/{name}.json",
                   create_parent_model(inset, y_from, y_to))
    print(f"Generated {len(parents)} parent models")

    kinds = [(base, texture, tool, "fence") for base, texture, _, tool in FENCE_TYPES]
    kinds += [(wall[0], wall[1], wall[2] if len(wall) > 2 else "pickaxe", "wall") for wall in WALL_TYPES]
    for base, texture, tool, kind in kinds:
        post_name = f"{base}_{kind}_post"
        slab_name = f"{base}_{kind}_post_slab"
        source = f"minecraft:{base}_{kind}"
        ids = [f"{MOD_ID}:{slab_name}"]

        if base in LEGACY_POSTS:
            ids.insert(0, f"{MOD_ID}:{post_name}")
            write_json(f"{assets_path}/models/block/{post_name}.json",
                       create_child_model(f"{kind}_post", texture))
            write_json(f"{assets_path}/blockstates/{post_name}.json",
                       create_simple_blockstate(post_name))
            write_json(f"{assets_path}/models/item/{post_name}.json",
                       create_item_model(post_name))
            write_json(f"{assets_path}/items/{post_name}.json",
                       create_item_definition(post_name))
            write_json(f"{data_path}/loot_table/blocks/{post_name}.json",
                       create_loot_table(post_name), indent=2, newline=True)
            lang[f"block.{MOD_ID}.{post_name}"] = post_name.replace("_", " ").title()
            stats[f"{kind}_posts"] += 1

        write_json(f"{assets_path}/models/block/{slab_name}_bottom.json",
                   create_child_model(f"{kind}_post_slab_bottom", texture))
        write_json(f"{assets_path}/models/block/{slab_name}_top.json",
                   create_child_model(f"{kind}_post_slab_top", texture))
        write_json(f"{assets_path}/models/block/{slab_name}_double.json",
                   create_child_model(f"{kind}_post", texture))
        write_json(f"{assets_path}/blockstates/{slab_name}.json",
                   create_slab_blockstate(slab_name))
        write_json(f"{assets_path}/models/item/{slab_name}.json",
                   {"parent": f"{MOD_ID}:block/{slab_name}_bottom"})
        write_json(f"{assets_path}/items/{slab_name}.json",
                   create_item_definition(slab_name))
        write_json(f"{data_path}/recipe/{slab_name}.json",
                   create_slab_recipe(slab_name, source), newline=True)
        write_json(f"{data_path}/advancement/recipes/building/{slab_name}.json",
                   create_slab_advancement(slab_name, source), indent=2, newline=True)
        write_json(f"{data_path}/loot_table/blocks/{slab_name}.json",
                   create_slab_loot_table(slab_name), indent=2, newline=True)
        lang[f"block.{MOD_ID}.{slab_name}"] = slab_name.replace("_", " ").title()
        stats[f"{kind}_slabs"] += 1

        mineable[tool].extend(ids)
        (fence_tag_entries if kind == "fence" else wall_tag_entries).extend(ids)

    # Write language file
    write_json(f"{assets_path}/lang/en_us.json", lang)

    # Write mineable tags
    for tool, ids in mineable.items():
        write_json(f"{mc_tags_path}/mineable/{tool}.json", create_tag(ids))

    # Write block type tags
    write_json(f"{mc_tags_path}/fences.json", create_tag(fence_tag_entries))
    write_json(f"{mc_tags_path}/walls.json", create_tag(wall_tag_entries))

    total = sum(stats.values())
    print(f"Generated resources for {total} blocks:")
    print(f"  {stats['fence_posts']} fence posts")
    print(f"  {stats['fence_slabs']} fence post slabs")
    print(f"  {stats['wall_posts']} wall posts")
    print(f"  {stats['wall_slabs']} wall post slabs")
    for tool, ids in mineable.items():
        print(f"  {len(ids)} blocks in mineable/{tool} tag")
    print(f"  {len(fence_tag_entries)} blocks in fences tag")
    print(f"  {len(wall_tag_entries)} blocks in walls tag")


if __name__ == "__main__":
    main()
