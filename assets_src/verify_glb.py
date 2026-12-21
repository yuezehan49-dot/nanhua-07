"""Read the binary asset itself; no Blender installation or third-party modules needed."""

import json
import struct
from pathlib import Path

MODELS = Path(__file__).resolve().parents[1] / "game/assets/models"
BUDGETS = {
    "npc_lin_apo": (14000, 18000),
    "npc_laoliang": (15000, 19000),
    "monster_water_ghost": (20000, 26000),
    "monster_paper_child": (6500, 9500),
    "fuse_box": (2800, 4000),
    "vintage_radio": (2200, 3200),
    "hiding_wardrobe": (3500, 5000),
    "opera_altar_403": (7500, 11000),
    "underground_shrine": (9000, 14000),
    "battery_pickup": (400, 700),
    "talisman_item": (300, 500),
}


def inspect(path):
    with path.open("rb") as stream:
        magic, version, size, length, chunk = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, version, chunk) == (b"glTF", 2, b"JSON") and path.stat().st_size == size > 5000, path
        gltf = json.loads(stream.read(length))
        blen, btag = struct.unpack("<I4s", stream.read(8))
        start = stream.tell()
        assert btag == b"BIN\0" and start + blen == size and "uri" not in gltf["buffers"][0], path
        for img in gltf["images"]:
            assert "uri" not in img and "bufferView" in img, path
            view = gltf["bufferViews"][img["bufferView"]]
            offset = view.get("byteOffset", 0)
            assert 0 < view["byteLength"] <= blen - offset, path
            stream.seek(start + offset)
            assert stream.read(8).startswith((b"\x89PNG", b"\xff\xd8\xff")), path
    pbr = 0
    triangles = 0
    for mesh in gltf["meshes"]:
        for prim in mesh["primitives"]:
            assert prim.get("mode", 4) == 4, path
            triangles += gltf["accessors"][prim["indices"]]["count"] // 3
            mat = gltf["materials"][prim["material"]]
            mr = mat["pbrMetallicRoughness"]
            if "normalTexture" not in mat:
                continue
            assert {"TANGENT", "NORMAL", "TEXCOORD_0"} <= prim["attributes"].keys(), (path, mat["name"])
            images = {
                gltf["textures"][t["index"]]["source"]
                for t in [mr["baseColorTexture"], mr["metallicRoughnessTexture"], mat["normalTexture"]]
            }
            assert len(images) == 3 and max(images) < len(gltf["images"]), path
            pbr += 1
    assert pbr > 0, path
    if path.stem in BUDGETS:
        lo, hi = BUDGETS[path.stem]
        assert lo <= triangles <= hi, (path, triangles)
    print(f"{path.stem:26} {triangles:6} tris {len(gltf['images']):3} images  {size:9} bytes")


if __name__ == "__main__":
    paths = sorted(MODELS.glob("*.glb"))
    assert len(paths) == 29 and BUDGETS.keys() <= {p.stem for p in paths}
    for path in paths:
        inspect(path)
    print("PASS: 29 self-contained GLBs, 11 new triangle budgets")
