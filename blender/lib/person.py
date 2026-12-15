"""A lifelike person from MakeHuman's CC0 parts (via the MPFB add-on)."""
from pathlib import Path

import bpy
from mathutils import Vector

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

from . import materials

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "makehuman"
SOUTH_ASIAN_TINT = (0.80, 0.66, 0.55)  # multiplied over the skin texture; stronger values turn orange


def _first(folder, suffix):
    return str(next(folder.glob(f"*{suffix}")))


class Person:
    def __init__(self, *, gender=1.0, age=0.45, muscle=0.55, weight=0.45, skin="young_asian_male",
                 hair="short02", clothes=("male_casualsuit01", "shoes01"), tint=SOUTH_ASIAN_TINT):
        macro = TargetService.get_default_macro_info_dict()
        macro.update(gender=gender, age=age, muscle=muscle, weight=weight)
        macro["race"] = {"asian": 0.55, "caucasian": 0.45, "african": 0.0}
        self.body = HumanService.create_human(macro_detail_dict=macro)
        HumanService.set_character_skin(_first(ASSETS / "skins" / skin, ".mhmat"), self.body, skin_type="ENHANCED_SSS")
        self.rig = HumanService.add_builtin_rig(self.body, "default")
        parts = [("eyes", "high-poly", "Eyes"), ("eyebrows", "eyebrow001", "Eyebrows"),
                 ("eyelashes", "eyelashes01", "Eyelashes"), ("teeth", "teeth_base", "Teeth"), ("hair", hair, "Hair")]
        parts += [("clothes", name, "Clothes") for name in clothes]
        for kind, folder, asset_type in parts:
            HumanService.add_mhclo_asset(_first(ASSETS / kind / folder, ".mhclo"), self.body, asset_type=asset_type,
                                         material_type="MAKESKIN")
        smooth = self.body.modifiers.new("smooth", "SUBSURF")  # macro shots show the base mesh's corners
        smooth.levels = smooth.render_levels = 2
        if tint:
            self.tint_skin(tint)
        bpy.context.view_layer.update()

    def tint_skin(self, tint):
        done = set()
        for slot in self.body.material_slots:
            for tree, bsdf in materials.principled(slot.material.node_tree):
                if tree not in done:
                    materials.patch_color(tree, bsdf, tint)
                    done.add(tree)

    def bone(self, name, tail=False):
        """World position of a bone's head (or tail) in the current pose."""
        pose = self.rig.pose.bones[name]
        return self.rig.matrix_world @ Vector(pose.tail if tail else pose.head)
