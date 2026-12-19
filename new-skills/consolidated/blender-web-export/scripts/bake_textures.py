#!/usr/bin/env python3
"""
Bake a mesh's materials to a single texture (web-ready).

Usage:
    blender --background model.blend --python bake_textures.py -- --resolution 1024 --type COMBINED
    blender --background model.blend --python bake_textures.py -- --object MyMesh --resolution 2048

Why this ordering matters:
    Blender bakes into the *active image node of the object's currently assigned
    material*. If you swap in a fresh blank material before baking (a common
    mistake), there is nothing to bake and you get a black image. The correct
    order is: create the image -> add an Image Texture node to the EXISTING
    material and make it active -> bake -> save. Only then (optionally) rewire
    the baked image into a Principled BSDF Base Color socket.
"""

import argparse
import sys

import bpy


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", help="Object name (default: all meshes)")
    parser.add_argument("--resolution", type=int, default=1024,
                        help="Bake texture resolution (default: 1024)")
    parser.add_argument("--type", default="COMBINED",
                        choices=["COMBINED", "DIFFUSE", "NORMAL", "ROUGHNESS",
                                 "METALLIC", "EMIT", "AO"],
                        help="Bake type (default: COMBINED)")
    parser.add_argument("--output-dir", default="/tmp", help="Where to write PNGs")
    parser.add_argument("--wire-into-principled", action="store_true",
                        help="After baking, connect the image to Principled BSDF Base Color")
    return parser.parse_args(argv)


def bake_object(obj, resolution, bake_type, output_dir, wire_into_principled):
    if obj.type != 'MESH' or not obj.data.materials:
        print(f"Skipping {obj.name}: no materials")
        return

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.bake_type = bake_type

    bake_image = bpy.data.images.new(
        name=f"{obj.name}_{bake_type.lower()}_bake",
        width=resolution, height=resolution, alpha=False,
    )

    mat = obj.data.materials[0]
    mat.use_nodes = True
    nodes = mat.node_tree.nodes

    # The critical step: add the image node to the EXISTING material and make
    # it the active one -- the bake writes into this node's image.
    tex_node = nodes.new(type='ShaderNodeTexImage')
    tex_node.image = bake_image
    tex_node.select = True
    nodes.active = tex_node

    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)

    bpy.ops.object.bake(type=bake_type)

    out_path = f"{output_dir}/{obj.name}_{bake_type.lower()}_bake.png"
    bake_image.filepath_raw = out_path
    bake_image.file_format = 'PNG'
    bake_image.save()

    if wire_into_principled:
        principled = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
        output = next((n for n in nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if principled is not None and output is not None:
            mat.node_tree.links.new(tex_node.outputs['Color'],
                                    principled.inputs['Base Color'])
            mat.node_tree.links.new(principled.outputs['BSDF'], output.inputs['Surface'])

    print(f"Baked {obj.name} ({bake_type}) -> {out_path}")


def main():
    args = parse_args()
    targets = ([bpy.data.objects[args.object]] if args.object
               else [o for o in bpy.data.objects if o.type == 'MESH'])
    for obj in targets:
        bake_object(obj, args.resolution, args.type, args.output_dir,
                    args.wire_into_principled)
    print("Baking complete")


if __name__ == "__main__":
    main()
