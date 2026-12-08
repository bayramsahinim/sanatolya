"""The ambience map: which room each scene of every part happens in, as stereo beds (cinecode.ambience).

Rows are (kind, from scene, to scene, level dB RMS): scenes are the part's T0 names, "END" is the part's end.
The main bed of a scene sits around -38..-40 dB RMS (speech is -18), layers around -44..-48.
"""
MAIN, LAYER, FAINT = -38, -44, -48
XF = 1.2                     # beds overlap by this much at a scene change

# shorthands for recurring places
HALL = [("room", MAIN + 1), ("fire", LAYER - 2)]          # Kronos' / Olympus' stone hall with torches
CAVE = [("room", MAIN + 1), ("drips", LAYER)]
DEEP = [("rumble", MAIN), ("room", LAYER), ("drips", FAINT)]   # Tartarus, the underworld
NIGHT = [("crickets", MAIN + 2), ("wind", LAYER)]
DAY = [("wind", MAIN + 1), ("birds", LAYER)]
SKY = [("air", MAIN), ("wind", FAINT)]                     # Olympus, the cosmos
STORM = [("storm", MAIN), ("thunder", LAYER + 2)]
BATTLE = [("crowd", MAIN + 1), ("wind", LAYER)]


def _rows(place, a, b):
    return [(k, a, b, lvl) for k, lvl in place]


MAP = {
    "hook": _rows(HALL, "A", "E") + _rows(STORM, "E", "F") + _rows(HALL, "F", "H")
    + _rows(NIGHT, "H", "I") + _rows(SKY, "I", "END"),
    "level1": _rows(SKY, "cosmos", "lovers") + _rows(NIGHT, "lovers", "buried") + _rows(DEEP, "buried", "forge")
    + [("fire", "forge", "brothers", MAIN)] + _rows(DEEP, "brothers", "ambush") + _rows(NIGHT, "ambush", "fled")
    + _rows(STORM, "fled", "throne") + _rows(HALL, "throne", "run") + _rows(NIGHT, "run", "swap")
    + _rows(HALL, "swap", "END"),
    "level2": [("sea", "crete", "nursery", MAIN), ("wind", "crete", "nursery", LAYER), ("birds", "crete", "nursery", LAYER)]
    + _rows(CAVE, "nursery", "kouretes") + [("wind", "kouretes", "grow", MAIN + 1), ("crowd", "kouretes", "grow", LAYER)]
    + _rows(DAY, "grow", "father") + _rows(NIGHT, "father", "autumn") + [("wind", "autumn", "dig", MAIN)]
    + [("rain", "dig", "skin", MAIN), ("wind", "dig", "skin", LAYER), ("rain", "skin", "truth", LAYER)]
    + _rows(NIGHT, "skin", "truth") + _rows(CAVE, "truth", "END") + [("fire", "truth", "END", LAYER)],
    "level3": _rows(CAVE, "plan", "brew") + _rows(HALL, "sneak", "family") + _rows(DAY, "delphi", "war")
    + _rows(STORM, "war", "END"),
    "level4": _rows(BATTLE, "war", "gaia") + [("wind", "gaia", "prison", MAIN)] + _rows(DEEP, "prison", "forge")
    + [("forge", "forge", "aegis", LAYER), ("room", "forge", "aegis", LAYER)] + _rows(BATTLE, "aegis", "firstbolt")
    + [("fire", "firstbolt", "rocks", MAIN - 2), ("storm", "firstbolt", "rocks", MAIN), ("rumble", "firstbolt", "rocks", LAYER)]
    + _rows(BATTLE, "rocks", "fall") + _rows(STORM, "rocks", "fall") + _rows(DEEP, "fall", "atlas")
    + [("air", "atlas", "throne", MAIN), ("rumble", "atlas", "throne", MAIN)] + _rows(HALL, "throne", "END"),
    "level5": _rows(SKY, "rule", "draw") + [("sea", "draw", "king", LAYER), ("rumble", "draw", "king", LAYER),
                                            ("air", "draw", "king", LAYER)]
    + _rows(SKY, "king", "palace") + [("air", "palace", "shake", MAIN), ("birds", "palace", "shake", LAYER)]
    + [("rumble", "shake", "END", MAIN)],
    "level6": [("rumble", "gaia", "typhon", MAIN), ("wind", "gaia", "typhon", LAYER)] + _rows(STORM, "typhon", "flee")
    + [("rumble", "typhon", "flee", LAYER)] + [("wind", "flee", "bolts", MAIN)] + _rows(STORM, "bolts", "cave")
    + _rows(CAVE, "cave", "rise") + [("wind", "low", "hermes", FAINT)] + _rows(STORM, "rise", "erupt")
    + [("lava", "erupt", "END", MAIN), ("thunder", "erupt", "END", LAYER), ("fire", "erupt", "END", LAYER)],
    "level7": _rows(HALL, "metis", "whisper") + [("rumble", "whisper", "vision", MAIN)] + _rows(SKY, "vision", "familiar")
    + _rows(HALL, "familiar", "athena") + [("air", "athena", "lost", MAIN)] + _rows(NIGHT, "lost", "END"),
    "level8": [("crowd", "feast", "fire", LAYER), ("fire", "feast", "fire", LAYER)] + _rows(NIGHT, "fire", "chain")
    + [("fire", "fire", "chain", LAYER)] + [("storm", "chain", "thetis", MAIN)]
    + [("sea", "thetis", "fall", MAIN), ("wind", "thetis", "fall", LAYER)] + [("wind", "fall", "choose", MAIN)]
    + _rows(SKY, "choose", "wedding") + [("crowd", "wedding", "achilles", FAINT), ("birds", "wedding", "achilles", LAYER),
                                          ("wind", "wedding", "achilles", LAYER)]
    + [("sea", "achilles", "END", LAYER)] + _rows(NIGHT, "achilles", "END"),
    "level9": _rows(SKY, "unrest", "knots") + _rows(NIGHT, "knots", "wake") + _rows(HALL, "knots", "thetis")
    + [("sea", "thetis", "hander", MAIN)] + [("rumble", "hander", "sits", MAIN)] + _rows(HALL, "sits", "bond")
    + _rows(DEEP, "bond", "END"),
    "final": _rows(SKY, "court", "legend") + [("birds", "court", "legend", FAINT)] + _rows(DEEP, "legend", "isles")
    + [("sea", "isles", "three", MAIN), ("birds", "isles", "three", LAYER)] + [("air", "three", "capella", MAIN)]
    + _rows(NIGHT, "capella", "END"),
}


def cues(part, T0, end):
    """[(kind, t0, t1, rms_db)] in the part's video time."""
    t = dict(T0) if not isinstance(T0, dict) else T0
    out = []
    for kind, a, b, lvl in MAP.get(part, []):
        t0 = t[a]
        t1 = end if b == "END" else t[b]
        out.append((kind, max(0.0, t0 - XF / 2), min(end + 1.0, t1 + XF / 2), lvl))   # overlap: crossfades
    return out
