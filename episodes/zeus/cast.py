"""Cast of "Your Life as Zeus": every character's look as a chibi Spec.

Zeus ages through four looks; his hair goes from gold to white as he goes from LVL 1 to LVL 99.
Colour logic: Zeus = white + electric blue + gold; Kronos = stone grey + blood red + orange glow;
mothers and allies = warm teal/purple; monsters = desaturated greens and night purples.
"""
from cinecode.chibi import Spec, Pose, prop_bolt, prop_sickle, prop_torch, prop_cup, prop_trident, prop_caduceus
from cinecode.core import hexc

SKIN = hexc("#f6c39d")
GOLD = hexc("#ffc93a")
ZEUS_BLUE = hexc("#2f6fdb")
ZEUS_GLOW = hexc("#43b8ff")

ZEUS_CHILD = Spec(
    name="Zeus (child)", head_r=72, eyes="big", iris=hexc("#2b6fd1"), skin=hexc("#ffd2b0"),
    hair=hexc("#ffcf4d"), brow=hexc("#d9a33a"), hair_style="curly_short",
    outfit="chiton", cloth=hexc("#f7f4ec"), cloth2=ZEUS_BLUE,
    torso_h=88, shoulder=44, waist=37, hem=46, leg_l=58, leg_w=20, arm_l=70, arm_w=17, hand_r=12)

ZEUS_YOUNG = Spec(
    name="Zeus (young warrior)", head_r=70, jaw=0.4, iris=ZEUS_BLUE, skin=SKIN,
    hair=hexc("#e0aa3e"), brow=hexc("#b9852a"), hair_style="wavy_long", beard="short",
    outfit="exomis", cloth=hexc("#f7f4ec"), cloth2=ZEUS_BLUE, extras=("armband", "aegis_arm", "bare_arms"),
    torso_h=128, shoulder=66, waist=50, hem=60, leg_l=88, arm_l=98, arm_w=24)

ZEUS_KING = Spec(
    name="Zeus (king)", head_r=74, jaw=0.6, iris=ZEUS_BLUE, eye_glow=ZEUS_GLOW, skin=SKIN,
    hair=hexc("#eef2ff"), brow=hexc("#ffffff"), hair_style="king", beard="full_long", crown="laurel",
    outfit="toga", cloth=hexc("#ffffff"), cloth2=GOLD, extras=("armband", "brooch", "bare_arms"),
    torso_h=138, shoulder=76, waist=58, hem=68, leg_l=92, arm_l=104, arm_w=27, hand_r=17)

KRONOS = Spec(
    name="Kronos", head_r=82, jaw=0.9, head_w=1.05, skin=hexc("#a39ca6"), eye_glow=hexc("#ff8a1f"),
    hair=hexc("#2b2530"), brow=hexc("#1f1a24"), hair_style="wild", beard="big_dark", crown="spikes",
    outfit="robe", cloth=hexc("#6b1f24"), cloth2=hexc("#3a3440"), extras=("bushy_brows", "wrinkles"),
    torso_h=150, shoulder=86, waist=70, hem=92, leg_l=95, arm_l=112, arm_w=30, hand_r=20, outline=6)

KRONOS_OLD = KRONOS.but(
    name="Kronos (old)", extras=("wrinkles",), head_r=72, skin=hexc("#9a929e"), eye_glow=None, iris=hexc("#8a8090"),
    hair=hexc("#e6e6ee"), brow=hexc("#e6e6ee"), hair_style="bald_sparse", beard="thin_long", crown="none",
    cloth=hexc("#6e6460"), cloth2=hexc("#4a4240"), torso_h=110, shoulder=60, waist=54, hem=70, leg_l=75,
    arm_l=88, arm_w=22, hand_r=15, outline=5)

KRONOS_YOUNG = KRONOS.but(
    name="Kronos (young)", head_r=74, jaw=0.6, skin=hexc("#b3a9b0"), eye_glow=None, iris=hexc("#c2621f"),
    hair=hexc("#2b2530"), brow=hexc("#1f1a24"), hair_style="wild", beard="short", crown="none",
    outfit="exomis", cloth=hexc("#6b1f24"), cloth2=hexc("#3a3440"), extras=("bare_arms", "bushy_brows"),
    torso_h=130, shoulder=70, waist=54, hem=62, leg_l=90, arm_l=100, arm_w=26, hand_r=18, outline=6)

GAIA = Spec(
    name="Gaia", head_r=72, iris=hexc("#3f8f4a"), skin=hexc("#c98e6a"), hair=hexc("#3f7f3a"),
    brow=hexc("#2f5f2a"), hair_style="wavy_long", crown="laurel", outfit="robe", cloth=hexc("#6b8f3a"),
    cloth2=hexc("#8a5a34"), extras=("lashes", "lips"), torso_h=126, shoulder=62, waist=52, hem=84, leg_l=86,
    arm_l=94, arm_w=21, hand_r=14)

RHEA = Spec(
    name="Rhea", head_r=68, iris=hexc("#2e8b57"), skin=hexc("#f2c09a"), hair=hexc("#8c3b22"),
    hair_style="long_straight", outfit="robe", cloth=hexc("#2a9d8f"), cloth2=hexc("#e9c46a"), extras=("lashes", "lips"),
    torso_h=118, shoulder=54, waist=42, hem=70, leg_l=85, arm_l=90, arm_w=19, hand_r=13)

NYMPH = Spec(
    name="Nymph", head_r=66, eyes="big", iris=hexc("#2a9d8f"), skin=hexc("#f6d0b8"), hair=hexc("#6fbf73"),
    brow=hexc("#4f9f53"), hair_style="long_straight", crown="laurel", outfit="robe", cloth=hexc("#b8e0d2"),
    cloth2=hexc("#f2a6c0"), extras=("lashes", "lips"), torso_h=110, shoulder=50, waist=40, hem=64, leg_l=80,
    arm_l=86, arm_w=18, hand_r=12)

KOURES = Spec(
    name="Kouretes warrior", head_r=68, jaw=0.5, iris=hexc("#6b3e1f"), skin=hexc("#d99a6c"), hair=hexc("#3a2416"),
    brow=hexc("#2a1a10"), hair_style="curly_short", beard="short", crown="helmet", outfit="exomis",
    cloth=hexc("#c0392b"), cloth2=hexc("#d9a33a"), extras=("bare_arms", "armband"), torso_h=120, shoulder=64,
    waist=50, hem=58, leg_l=84, arm_l=94, arm_w=23)

METIS = Spec(
    name="Metis", head_r=68, iris=hexc("#c98a1f"), skin=hexc("#e8b48f"), hair=hexc("#241a3a"),
    hair_style="bun", outfit="robe", cloth=hexc("#6a4c93"), cloth2=GOLD, extras=("owl_brooch", "lashes", "lips"),
    torso_h=118, shoulder=54, waist=42, hem=68, leg_l=85, arm_l=90, arm_w=19, hand_r=13)

DEMETER = Spec(
    name="Demeter", head_r=68, iris=hexc("#6a8a2a"), skin=hexc("#f0c29c"), hair=hexc("#d9a33a"),
    brow=hexc("#a8742a"), hair_style="long_straight", crown="laurel", outfit="robe", cloth=hexc("#7bab4a"),
    cloth2=hexc("#f4d35e"), extras=("lashes", "lips"), torso_h=118, shoulder=54, waist=42, hem=70, leg_l=85,
    arm_l=90, arm_w=19, hand_r=13)

HESTIA = Spec(
    name="Hestia", head_r=68, iris=hexc("#c0562a"), skin=hexc("#e9b48e"), hair=hexc("#6b3e1f"),
    hair_style="bun", outfit="robe", cloth=hexc("#e0703a"), cloth2=hexc("#ffd166"), extras=("brooch", "lashes", "lips"),
    torso_h=116, shoulder=52, waist=42, hem=70, leg_l=84, arm_l=88, arm_w=19, hand_r=13)

ATLAS = Spec(
    name="Atlas", head_r=78, jaw=0.8, iris=hexc("#c98a1f"), skin=hexc("#b88a6a"), hair=hexc("#3a2a20"),
    hair_style="wild", beard="full_long", outfit="exomis", cloth=hexc("#7a5a3a"), cloth2=hexc("#3a2a20"),
    extras=("bare_arms", "armband"), torso_h=150, shoulder=88, waist=68, hem=70, leg_l=96, arm_l=112, arm_w=32,
    hand_r=20, outline=6)

APOLLO = Spec(
    name="Apollo", head_r=68, iris=hexc("#e0a030"), skin=hexc("#f2c09a"), hair=hexc("#f4c430"),
    hair_style="curly_short", crown="laurel", outfit="chiton", cloth=hexc("#fff4dc"), cloth2=hexc("#f4a020"),
    torso_h=118, shoulder=58, waist=44, hem=56, leg_l=86, arm_l=92, arm_w=20)

ARTEMIS = Spec(
    name="Artemis", head_r=68, iris=hexc("#5a8aa8"), skin=hexc("#eec0a0"), hair=hexc("#5a3a2a"),
    hair_style="bun", crown="diadem", outfit="chiton", cloth=hexc("#dfe8ef"), cloth2=hexc("#4a7a5a"),
    extras=("lashes", "lips"), torso_h=114, shoulder=52, waist=40, hem=52, leg_l=86, arm_l=88, arm_w=18, hand_r=12)

HERA = Spec(
    name="Hera", head_r=68, iris=hexc("#1d3fa8"), skin=hexc("#f3c7a4"), hair=hexc("#1b1b2a"),
    hair_style="long_straight", crown="diadem", outfit="robe", cloth=hexc("#1d3fa8"), cloth2=GOLD,
    extras=("peacock", "lashes", "lips"), torso_h=120, shoulder=56, waist=42, hem=70, leg_l=86, arm_l=90, arm_w=19, hand_r=13)

PROMETHEUS = Spec(
    name="Prometheus", head_r=70, jaw=0.5, iris=hexc("#c98a1f"), skin=hexc("#e9ad84"), hair=hexc("#d9541e"),
    hair_style="wild", beard="short", outfit="exomis", cloth=hexc("#d9b26f"), cloth2=hexc("#7a3b1e"),
    extras=("bare_arms",), torso_h=128, shoulder=64, waist=50, hem=60, leg_l=88, arm_l=98, arm_w=24)

POSEIDON = Spec(
    name="Poseidon", head_r=72, jaw=0.6, iris=hexc("#2ec4b6"), skin=hexc("#e9b994"), hair=hexc("#1f5f7a"),
    hair_style="wavy_long", beard="full_long", outfit="exomis", cloth=hexc("#2ec4b6"), cloth2=hexc("#0f4c5c"),
    extras=("bare_arms",), torso_h=134, shoulder=72, waist=56, hem=66, leg_l=90, arm_l=102, arm_w=26)

HADES = Spec(
    name="Hades", head_r=70, jaw=0.5, iris=hexc("#9b5de5"), eye_glow=hexc("#9b5de5"), skin=hexc("#d9cfc6"),
    hair=hexc("#18121f"), hair_style="wild", beard="short", outfit="robe", cloth=hexc("#241a2e"),
    cloth2=hexc("#6f2dbd"), torso_h=128, shoulder=62, waist=50, hem=76, leg_l=88, arm_l=96, arm_w=22)

HERMES = Spec(
    name="Hermes", head_r=70, eyes="big", iris=hexc("#3a86ff"), skin=hexc("#f2c09a"), hair=hexc("#6b3e1f"),
    hair_style="curly_short", outfit="chiton", cloth=hexc("#ffd166"), cloth2=hexc("#ef8a17"),
    torso_h=100, shoulder=50, waist=40, hem=50, leg_l=72, arm_l=80, arm_w=19, hand_r=13)

ATHENA = Spec(
    name="Athena", head_r=68, iris=hexc("#7a8a9a"), skin=hexc("#f3c7a4"), hair=hexc("#4a2c1d"),
    hair_style="long_straight", crown="helmet", outfit="chiton", cloth=hexc("#f4f1ea"), cloth2=hexc("#6a7f3a"),
    extras=("owl_brooch", "lashes", "lips"), torso_h=118, shoulder=56, waist=44, hem=56, leg_l=86, arm_l=92, arm_w=20)

THETIS = Spec(
    name="Thetis", head_r=68, iris=hexc("#1a9fb0"), skin=hexc("#f6d0b8"), hair=hexc("#5ec8d8"),
    hair_style="sea", crown="shell", outfit="robe", cloth=hexc("#a8e6e2"), cloth2=hexc("#3a86ff"),
    extras=("lashes", "lips"),
    torso_h=116, shoulder=52, waist=40, hem=68, leg_l=84, arm_l=88, arm_w=18, hand_r=13)

# default poses + props for the sheet
SHEET_POSES = {
    "zeus_child": Pose(expr="grin", arm_l=(25, 10), arm_r=(150, 10), turn=0.15),
    "zeus_young": Pose(expr="determined", arm_l=(40, 70), arm_r=(160, -10), turn=-0.15,
                       hold_r=prop_bolt(150)),
    "zeus_king": Pose(expr="angry", arm_l=(20, 15), arm_r=(165, -15), hold_r=prop_bolt(190)),
    "kronos": Pose(expr="furious", arm_l=(30, 40), arm_r=(150, -30), hold_r=prop_sickle(150)),
    "kronos_old": Pose(expr="sad", arm_l=(10, 30), arm_r=(10, 30), lean=0, legs=4),
    "kronos_young": Pose(expr="determined", arm_l=(15, 15), arm_r=(40, 60), hold_r=prop_sickle(130)),
    "gaia": Pose(expr="sad", arm_l=(25, -110), arm_r=(25, -110)),
    "rhea": Pose(expr="kind", arm_l=(30, 100), arm_r=(30, 100), turn=0.1),
    "metis": Pose(expr="sly", arm_l=(15, 15), arm_r=(60, 70), turn=-0.2, hold_r=prop_cup()),
    "hera": Pose(expr="smug", arm_l=(25, -125), arm_r=(25, -125), turn=0.15),
    "prometheus": Pose(expr="smug", arm_l=(15, 10), arm_r=(150, 0), hold_r=prop_torch(110)),
    "poseidon": Pose(expr="determined", arm_l=(20, 15), arm_r=(75, 70), hold_r=prop_trident(240)),
    "hades": Pose(expr="smug", arm_l=(20, 20), arm_r=(20, 20), turn=-0.1),
    "hermes": Pose(expr="grin", arm_l=(150, 10), arm_r=(40, 60), hold_r=prop_caduceus(150), turn=0.2),
    "athena": Pose(expr="determined", arm_l=(15, 15), arm_r=(40, 60)),
    "thetis": Pose(expr="kind", arm_l=(30, 40), arm_r=(120, 30), turn=0.1),
}

CAST = {
    "zeus_child": ZEUS_CHILD, "zeus_young": ZEUS_YOUNG, "zeus_king": ZEUS_KING, "kronos": KRONOS,
    "kronos_old": KRONOS_OLD, "kronos_young": KRONOS_YOUNG, "gaia": GAIA, "nymph": NYMPH, "koures": KOURES, "rhea": RHEA, "metis": METIS, "hera": HERA, "demeter": DEMETER, "hestia": HESTIA, "atlas": ATLAS, "apollo": APOLLO, "artemis": ARTEMIS, "prometheus": PROMETHEUS,
    "poseidon": POSEIDON, "hades": HADES, "hermes": HERMES, "athena": ATHENA, "thetis": THETIS,
}
