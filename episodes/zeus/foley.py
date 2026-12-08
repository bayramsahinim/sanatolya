"""Extra sound effects laid over each part's own design: a soft whoosh on every scene change, and events for the
scenes that had little or nothing to hear (Metis turning into water, Athena's armour, the knots, the eagle...).

Rows are (scene, seconds after the scene starts, library clip, peak dB, max seconds or None, playback rate).
"""
import numpy as np

EXTRA = {
    "level2": [("father", 0.6, "goat_bleat", -27, None, 0.95), ("father", 2.6, "heartbeat", -30, 2.0, 1.0),
               ("truth", 0.4, "magic_spell", -30, None, 0.8), ("plan", 0.3, "cinematic_boom", -27, None, 1.0)],
    "level3": [("metis", 0.4, "magic_spell", -28, None, 1.1), ("sneak", 0.2, "door_creak_3", -26, None, 1.0),
               ("sneak", 1.6, "door_creak_1", -30, None, 0.9), ("brew", 2.5, "magic_spell", -31, None, 0.7)],
    "level4": [("gaia", 0.3, "magic_spell", -28, None, 0.75), ("cyclopes", 0.5, "hammer_anvil", -27, 1.2, 1.0),
               ("handers", 0.3, "monster_roar_low", -24, 2.2, 0.9), ("handers", 2.2, "heavy_impact", -24, None, 0.8),
               ("aegis2", 0.6, "shield_hit", -24, None, 1.0), ("aegis2", 1.4, "shield_hit", -27, None, 1.15),
               ("throne", 0.5, "door_creak_8", -30, None, 0.8)],
    "level5": [("lots", 0.3, "shield_hit", -28, 0.5, 1.6), ("lots", 0.8, "shield_hit", -29, 0.5, 1.8),
               ("lots", 1.3, "shield_hit", -28, 0.5, 1.5), ("marriage", 0.4, "magic_spell", -31, None, 1.2)],
    "level6": [("alone", 0.3, "thunder_clap", -28, 3.0, 0.9), ("cave", 0.2, "heavy_impact", -22, None, 0.9),
               ("floor", 0.4, "rock_break_small", -26, None, 0.9), ("floor", 1.5, "heartbeat", -29, 2.5, 0.9),
               ("erupt", 0.2, "cinematic_boom", -20, None, 0.9), ("erupt", 1.0, "rock_break_small", -24, None, 0.8),
               ("erupt", 3.5, "rock_break_small", -26, None, 0.7), ("erupt", 6.0, "heavy_impact", -25, None, 0.8)],
    "level7": [("metis", 1.0, "magic_spell", -31, None, 1.2), ("trick", 0.6, "magic_spell", -27, None, 1.0),
               ("drop", 0.3, "magic_spell", -26, None, 1.5), ("drop", 1.6, "cave_drips", -24, 0.7, 1.0),
               ("headache", 0.2, "heartbeat", -24, 3.0, 1.2), ("athena", 0.2, "shield_hit", -22, None, 1.0),
               ("athena", 0.5, "sword_clash", -26, None, 1.0), ("athena", 1.0, "magic_spell", -27, None, 0.9),
               ("lost", 1.0, "heartbeat", -31, 3.0, 0.85)],
    "level8": [("clay", 0.5, "magic_spell", -27, None, 0.9), ("justice", 0.4, "eagle_screech", -27, None, 0.9),
               ("secret", 0.5, "magic_spell", -30, None, 0.7), ("thetis", 0.2, "whoosh_cinematic", -27, None, 0.8),
               ("fall", 0.4, "heavy_impact", -24, None, 0.8), ("wedding", 0.5, "magic_spell", -28, None, 1.3),
               ("achilles", 0.6, "sword_clash", -27, None, 0.9)],
    "level9": [("knots", 0.4, "metal_door_chains", -25, 2.5, 1.0), ("knots", 3.0, "metal_door_chains", -28, 2.0, 0.9),
               ("sits", 0.4, "heavy_impact", -21, None, 0.75), ("ends", 0.3, "magic_spell", -30, None, 0.8),
               ("bond", 3.0, "monster_roar_low", -30, 2.5, 0.7), ("bond", 6.5, "metal_door_chains", -31, 2.0, 0.8)],
    "final": [("beside", 0.4, "magic_spell", -29, None, 1.1), ("descend", 0.2, "whoosh_cinematic", -25, None, 0.7),
              ("descend", 1.2, "door_creak_3", -29, None, 0.8), ("old", 0.5, "heartbeat", -30, 2.5, 0.85),
              ("isles", 0.5, "magic_spell", -27, None, 0.8), ("decide", 0.3, "cinematic_boom", -27, None, 0.9)],
}


def cues(part, T0, end, seed=5):
    """[(clip, t, peak, max_s, rate)]: the scene-change whooshes plus the part's extra events."""
    rng = np.random.default_rng(seed + len(part))
    scenes = sorted(T0.items(), key=lambda kv: kv[1])
    out = []
    for i, (nm, t) in enumerate(scenes):
        if t < 1.0 or nm == "card":                 # no whoosh on the part's own opening
            continue
        out.append(("whoosh_cinematic", t - 0.3, -31 + rng.uniform(-1.5, 1.5), 1.2, rng.uniform(0.9, 1.3)))
    for scene, dt, clip, pk, mx, rate in EXTRA.get(part, []):
        if scene in T0:
            out.append((clip, T0[scene] + dt, pk, mx, rate))
    return [c for c in out if 0 <= c[1] < end]
