"""Narration subtitles (closed captions, uploaded as SRT): caption phrases timed to the words a speech
recogniser found in the narration."""


class Captions:
    def __init__(self, timing, captions, order):
        self.chunks = []        # [t_show, t_hide, [(word, is_key, t0, t1)]]
        words = timing["words"]
        for lid in order:
            toks = []
            for ci, chunk in enumerate(captions[lid].split("|")):
                key = False
                for tk in chunk.split():
                    if tk.startswith("*"):
                        key = True
                    toks.append((ci, tk.replace("*", ""), key))
                    if tk.rstrip(",.!?:;").endswith("*"):
                        key = False
            tw = words[lid]
            for ci in range(toks[-1][0] + 1):
                idx = [k for k, x in enumerate(toks) if x[0] == ci]
                self.chunks.append([tw[idx[0]][0] - 0.08, None, [(toks[k][1], toks[k][2], *tw[k]) for k in idx]])
        for i, c in enumerate(self.chunks):
            nxt = self.chunks[i + 1][0] if i + 1 < len(self.chunks) else 1e9
            # stay up until the next phrase, but no longer than 0.7 s after its last word
            c[1] = min(nxt, c[2][-1][3] + 0.7)

    def srt_cues(self):
        cues, cur = [], None
        for t0, t1, ws in self.chunks:
            txt = " ".join(w for w, *_ in ws)
            if cur and len(cur[2]) + 1 + len(txt) <= 42 and t0 - cur[1] < 0.25:
                cur[1], cur[2] = t1, cur[2] + " " + txt
            else:
                if cur:
                    cues.append(cur)
                cur = [t0, t1, txt]
        cues.append(cur)
        return cues
