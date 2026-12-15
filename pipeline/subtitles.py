"""Short captions (one to three words) in the language being spoken, burned in and written to SRT."""
MAX_WORDS = 3
MAX_CHARS = 18
STOPS = ",.;:?!।…"
FONTS = {"hi": "Kohinoor Devanagari", "en": "Avenir Next"}  # macOS system fonts
CAPTION_Y = 1500  # 78% down a 1920 frame: under the subject, above both apps' buttons
MIN_CUE = 0.4  # seconds
CAPTION_SIZE = 128


def _clauses(text):
    clause = []
    for word in text.split():
        clause.append(word)
        if word[-1] in STOPS:
            yield clause
            clause = []
    if clause:
        yield clause


# words a caption should not end on, and (Hindi) postpositions it should not start with
NOT_LAST = {"en": {"a", "an", "the", "of", "to", "in", "on", "and", "or", "so", "your", "its", "that", "like", "by", "at"},
            "hi": {"के", "की", "का", "और", "तो", "कि", "ये", "वो", "उन", "उस", "पर", "या", "एक"}}
NOT_FIRST = {"en": set(), "hi": {"के", "की", "का", "को", "से", "में", "पर", "ने", "तक", "वाली", "वाले"}}

def _balance(words, lang):
    """No awkward break if at all possible; then the fewest groups; then the most even."""
    best = [(0, 0, 0, [])]  # best[n]: (awkward breaks, group count, unevenness, groups) for the first n words
    for n in range(1, len(words) + 1):
        options = []
        for i in range(max(0, n - MAX_WORDS), n):
            part = " ".join(words[i:n])
            if len(part) > MAX_CHARS and n - i > 1:
                continue
            bad, count, cost, groups = best[i]
            awkward = (n < len(words) and words[n - 1].lower() in NOT_LAST[lang]) + (i > 0 and words[i] in NOT_FIRST[lang])
            options.append((bad + awkward, count + 1, cost + len(part) ** 2, groups + [part]))
        best.append(min(options))
    return best[-1][3]


def chunks(text, lang):
    """Group words into short captions that never run across punctuation."""
    return [group for clause in _clauses(text) for group in _balance(clause, lang)]


def cues(lines, lang):
    """[{start, end, text}], each line's spoken time shared among its chunks by length."""
    out = []
    for line in lines:
        parts = chunks(line[lang], lang)
        spoken = line["voiced"][lang]
        total = sum(len(p) for p in parts)
        i = 0
        while i < len(parts) - 1:  # too brief to read: show it together with what follows
            if spoken * len(parts[i]) / total < MIN_CUE:
                total += 1  # the joining space
                parts[i:i + 2] = [f"{parts[i]} {parts[i + 1]}"]
            else:
                i += 1
        if len(parts) > 1 and spoken * len(parts[-1]) / total < MIN_CUE:
            total += 1
            parts[-2:] = [" ".join(parts[-2:])]
        t = line["start"]
        for i, part in enumerate(parts):
            end = line["start"] + spoken if i == len(parts) - 1 else t + spoken * len(part) / total
            out.append({"start": round(t, 3), "end": round(end, 3), "text": part})
            t = round(end, 3)
    return out


def _stamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(cue_list):
    return "\n".join(f"{i}\n{_stamp(c['start'])} --> {_stamp(c['end'])}\n{c['text']}\n"
                     for i, c in enumerate(cue_list, 1))


def to_ass(cue_list, lang, size=CAPTION_SIZE, y=CAPTION_Y):
    """White bold text, thin dark edge, no box. libass shapes Devanagari correctly."""
    def stamp(seconds):
        return _stamp(seconds).replace(",", ".")[1:-1]

    events = "\n".join(
        f"Dialogue: 0,{stamp(c['start'])},{stamp(c['end'])},cap,"
        f"{{\\pos(540,{y})\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}}{c['text'].replace(chr(10), chr(92) + 'N')}"
        for c in cue_list)
    return ("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, BorderStyle\n"
            f"Style: cap,{FONTS[lang]},{size},&H00FFFFFF,&H00141414,&H64000000,1,{size // 22},2,5,70,70,0,1\n\n"
            f"[Events]\nFormat: Layer, Start, End, Style, Text\n{events}\n")
