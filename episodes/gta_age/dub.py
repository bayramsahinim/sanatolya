"""Dubbed versions of the GTA-age Short: same picture, same music/SFX, narration in another language.

The whole translated script is synthesised in one request (same Gemini voice as the English take), split
back into lines at the paragraph pauses, pauses tightened, and each line fitted into the English line's time slot (sped up with atempo when it runs long, carrying any
overflow into the next gap) so the stickers still land on their lines.

usage: python -m episodes.gta_age.dub de es fr pt ja     # voice + mix + mp4 (+ m4a track) per language
Outputs: output/Just_Needy_GTA6_Too_Young_Short_<LANG>.mp4 and ..._<LANG>_audio.m4a
(the .m4a is the track to add in YouTube Studio > Languages > Add audio).
"""
import json
import os
import subprocess
import sys

import numpy as np

from cinecode import tts
from episodes.gta_age import mix
from episodes.gta_age.voice import _tighten

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "gta_age")
CACHE = os.path.join(ROOT, "assets", "audio", "tts_gta")
MODEL, VOICE = "gemini-2.5-flash-preview-tts", "Fenrir"  # one request per language (free tier ~10/day)
BASE_TEMPO, MAX_TEMPO, HARD_TEMPO = 1.08, 1.45, 1.6
GAP = 0.08

# Numbers are written out so the TTS reads them the way a native speaker says them.
# "17" is the US (ESRB) rating, so the dubs say "in the US" where the local rating differs.
LINES = {
    "de": {
        "hook": "Kinder, die am Release-Tag von GTA fünf geboren wurden, dürfen GTA sechs immer noch nicht kaufen.",
        "math": "Ich hab's ausgerechnet und es tut echt weh: GTA fünf kam im September zweitausenddreizehn, "
                "und GTA sechs erst im November zweitausendsechsundzwanzig.",
        "years": "Das sind dreizehn Jahre. Ein Baby von damals geht heute schon in die siebte Klasse,",
        "rating": "und in den USA ist GTA sechs ab siebzehn, die meisten Läden verkaufen es also nicht an Jüngere.",
        "wait": "Das Kind muss also noch fast vier Jahre warten. Vier!",
        "europe": "Und in Europa ist es ab achtzehn, also fast fünf.",
        "beard": "Wir anderen haben so lange gewartet, mir ist ein Bart gewachsen.",
        "money": "Und warten konnte sonst auch keiner: Laut Rockstar hat GTA sechs am ersten Tag "
                 "drei Komma sieben neun Milliarden Dollar eingespielt, der größte Start der Unterhaltungsgeschichte.",
        "end": "Also sorry, Jahrgang zweitausenddreizehn. Aber jetzt wisst ihr wenigstens, warum...",
    },
    "es": {
        "hook": "Los niños que nacieron el día que salió GTA cinco todavía no pueden comprar GTA seis.",
        "math": "Hice las cuentas y de verdad dolió: GTA cinco salió en septiembre de dos mil trece, "
                "y GTA seis por fin llegó en noviembre de dos mil veintiséis.",
        "years": "Son trece años, o sea que un bebé que nació ese día ya va a la secundaria,",
        "rating": "y en Estados Unidos GTA seis es para mayores de diecisiete, así que casi ninguna tienda se lo vende.",
        "wait": "Ese niño tiene que esperar casi cuatro años más. ¡Cuatro!",
        "europe": "Y en Europa es para mayores de dieciocho, así que casi cinco.",
        "beard": "Mientras tanto, los demás esperamos tanto que creo que me salió barba.",
        "money": "Y está claro que nadie más pudo esperar, porque según Rockstar, GTA seis ganó "
                 "tres coma siete nueve mil millones de dólares el primer día, el mayor lanzamiento "
                 "de la historia del entretenimiento.",
        "end": "Así que perdón, generación dos mil trece. Pero al menos ahora saben por qué...",
    },
    "fr": {
        "hook": "Les enfants nés le jour de la sortie de GTA cinq ne peuvent toujours pas acheter GTA six.",
        "math": "J'ai fait le calcul et ça fait mal : GTA cinq est sorti en septembre deux mille treize, "
                "et GTA six est enfin arrivé en novembre deux mille vingt-six.",
        "years": "Ça fait treize ans, donc un bébé né ce jour-là est déjà au collège,",
        "rating": "et aux États-Unis, GTA six est interdit aux moins de dix-sept ans, donc la plupart des magasins "
                  "refusent de le lui vendre.",
        "wait": "Ce gamin doit donc attendre presque quatre ans. Quatre !",
        "europe": "Et en Europe, c'est dix-huit ans, donc presque cinq.",
        "beard": "Pendant ce temps, on a tellement attendu qu'il m'a poussé une barbe.",
        "money": "Et visiblement, personne d'autre ne pouvait attendre : selon Rockstar, GTA six a rapporté "
                 "trois virgule soixante-dix-neuf milliards de dollars le premier jour, le plus gros lancement "
                 "de l'histoire du divertissement.",
        "end": "Alors désolé, génération deux mille treize. Mais au moins, maintenant vous savez pourquoi...",
    },
    "pt": {
        "hook": "Quem nasceu no dia em que GTA cinco saiu ainda não pode comprar GTA seis.",
        "math": "Eu fiz as contas e doeu de verdade: GTA cinco saiu em setembro de dois mil e treze, "
                "e GTA seis finalmente chegou em novembro de dois mil e vinte e seis.",
        "years": "São treze anos, ou seja, um bebê que nasceu naquele dia já está no oitavo ano,",
        "rating": "e nos Estados Unidos GTA seis é para maiores de dezessete, então a maioria das lojas não vende "
                  "pra ele.",
        "wait": "Então essa criança ainda tem que esperar quase quatro anos. Quatro!",
        "europe": "E na Europa é dezoito, então quase cinco.",
        "beard": "Enquanto isso, o resto de nós esperou tanto que acho que eu fiquei barbudo.",
        "money": "E claramente ninguém mais conseguiu esperar, porque segundo a Rockstar, GTA seis faturou "
                 "três vírgula setenta e nove bilhões de dólares no primeiro dia, o maior lançamento da história "
                 "do entretenimento.",
        "end": "Então foi mal, geração dois mil e treze. Mas pelo menos agora vocês sabem por quê...",
    },
    "ja": {
        "hook": "GTAファイブの発売日に生まれた子どもは、いまだにGTAシックスを買えない。",
        "math": "計算してみたら、マジでショックだった。GTAファイブの発売は二千十三年の九月、"
                "GTAシックスがやっと出たのは二千二十六年の十一月。",
        "years": "つまり十三年。あの日に生まれた赤ちゃんは、もう中学生。",
        "rating": "しかもGTAシックスは、アメリカだと十七歳以上対象だから、ほとんどの店は売ってくれない。",
        "wait": "つまりその子は、あと四年近く待たなきゃいけない。四年！",
        "europe": "ヨーロッパだと十八歳以上だから、ほぼ五年。",
        "beard": "その間、俺たちも待ちすぎて、たぶんヒゲが伸びた。",
        "money": "しかも、誰も待てなかったみたいで、ロックスターによると、GTAシックスは初日に"
                 "三十七億九千万ドルを稼いで、エンタメ史上最大のローンチになった。",
        "end": "というわけで、二千十三年生まれのみんな、ごめん。でも、これで理由がわかったよね…",
    },
}


def _trim(a, sr, rel_db=35):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(db > db.max() - rel_db)[0]
    return a[max(0, on[0] - 2) * hop: min(n, on[-1] + 4) * hop]


def _atempo(a, tempo, sr):
    if abs(tempo - 1) < 0.005:
        return a
    p, q = os.path.join(BUILD, "dub", "_in.wav"), os.path.join(BUILD, "dub", "_out.wav")
    tts.write_wav(p, a.astype(np.float32), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", f"atempo={tempo:.4f}", "-ar", str(sr), q],
                   check=True)
    return tts.read_wav(q)


def _chars(t):
    import unicodedata
    return [ch for ch in unicodedata.normalize("NFKC", t.lower()) if ch.isalnum()]


def _split(a, texts, sr, lang):
    """Cut one take into its script lines. Whisper (multilingual) gives word times; its characters are
    aligned to the script's characters (works for Japanese too, tolerates '13' vs 'dreizehn'), each
    line's first spoken character gives its start, and the cut goes in the silence just before it."""
    import difflib
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    from cinecode.align import HOP, SR as ASR, find_pauses
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), language=lang, word_timestamps=True)
    hyp = [(ch, w.start) for sg in segs for w in sg.words for ch in _chars(w.word)]
    ref, first = [], []
    for t in texts:
        first.append(len(ref))
        ref += _chars(t)
    sm = difflib.SequenceMatcher(a=ref, b=[h[0] for h in hyp], autojunk=False)
    tmap = {}
    for blk in sm.get_matching_blocks():
        if blk.size < 4:  # tiny matches are often a common letter pair found in the wrong place
            continue
        for q in range(blk.size):
            tmap[blk.a + q] = hyp[blk.b + q][1]
    pauses, db, thr = find_pauses(a, min_len=0.06)
    voiced = np.where(db >= thr)[0]
    t0, t1 = voiced[0] * HOP / ASR, (voiced[-1] + 1) * HOP / ASR
    edges = [t0]
    for i in range(1, len(texts)):
        k = next((x for x in range(first[i], first[i] + 16) if x in tmap), None)
        if k is None:
            raise RuntimeError(f"line {i} start not found in the take")
        ts = tmap[k]
        near = [(y, x) for x, y in pauses if ts - 0.3 <= y <= ts + 0.2 and x > edges[-1]]
        cut = (lambda y, x: (x + y) / 2)(*max(near)) if near else ts - 0.05
        edges.append(cut)
    edges.append(t1)
    return [a[int(edges[i] * sr): int(edges[i + 1] * sr)] for i in range(len(texts))]


def build_voice(lang):
    timing = json.load(open(os.path.join(BUILD, "timing.json")))
    dur, lines = timing["duration"], timing["lines"]
    order = list(lines)
    sr = tts.SR
    out = np.zeros(int(dur * sr) + sr, np.float32)
    cursor = 0.0
    report = []
    texts = [LINES[lang][l] for l in order]
    full = "\n\n".join(texts)
    take = tts.synth(full, os.path.join(CACHE, f"dub_{lang}_{tts.text_hash(full, MODEL, VOICE)}.wav"), MODEL, VOICE)
    pieces = _split(take, texts, sr, lang)
    for i, l in enumerate(order):
        a = _tighten(_trim(pieces[i], sr), sr)
        start = max(lines[l]["start"], cursor + GAP if i else lines[l]["start"])
        end = (lines[order[i + 1]]["start"] - 0.1) if i + 1 < len(order) else dur - 0.1
        need = (len(a) / sr) / max(0.3, end - start)
        cap = HARD_TEMPO if i + 1 == len(order) else MAX_TEMPO  # the last line must end inside the video
        tempo = min(cap, max(BASE_TEMPO, need))
        a = _atempo(a, tempo, sr)
        k = int(start * sr)
        out[k:k + len(a)] += a[: len(out) - k]
        cursor = start + len(a) / sr
        report.append(f"  {l:7s} slot {lines[l]['start']:5.2f}-{end:5.2f}  placed {start:5.2f}-{cursor:5.2f}  "
                      f"tempo {tempo:.2f}" + ("  (runs over)" if cursor > end + 0.05 else ""))
    out = out[: int(dur * sr)]
    out = out / (np.abs(out).max() + 1e-9) * 0.7
    p = os.path.join(BUILD, "dub", f"voice_{lang}.wav")
    tts.write_wav(p, out, sr)
    print(lang, "\n".join(report), sep="\n")
    return p


def main(langs):
    os.makedirs(os.path.join(BUILD, "dub"), exist_ok=True)
    for lang in langs:
        v = build_voice(lang)
        m = mix.build_audio(voice=v, out=os.path.join(BUILD, "dub", f"mix_{lang}.wav"))
        tag = lang.upper()
        mp4 = os.path.join(mix.OUT_DIR, f"{mix.NAME}_{tag}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"), "-i", m,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-metadata:s:a:0", f"language={lang}", "-movflags", "+faststart", "-shortest", mp4],
                       check=True)
        m4a = os.path.join(mix.OUT_DIR, f"{mix.NAME}_{tag}_audio.m4a")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m, "-c:a", "aac", "-b:a", "192k", m4a], check=True)
        print(mp4)


if __name__ == "__main__":
    main(sys.argv[1:] or list(LINES))
