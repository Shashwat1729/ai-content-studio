"""Rules for titles, descriptions and tags, checked as plain functions so they can be tested.

Where the rules come from: docs/AUDIENCE_AND_SEO.md (measured from the reference channel's 192 titles, plus creator
guidance that is anecdotal and marked as such there)."""
import re
import unicodedata

EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
TITLE_WORDS = 8  # the reference channel averages 6.2; Hindi runs a little longer
CAPTION_FRONT = 125  # what Instagram shows before "more"


def words(text):
    return len(EMOJI.sub("", text).split())


def squash(text):
    """Lower case, no punctuation or symbols, one space: so that 'Why does it?' matches 'why does it'.
    Vowel signs of Devanagari are letters here, not punctuation (a plain \\w would strip them and mangle Hindi)."""
    kept = (" " if unicodedata.category(c)[0] in "PSZC" else c for c in text.lower() if c != "\ufe0f")
    return " ".join("".join(kept).split())


def problems(spec, lang):
    """Everything wrong with one language's titles and descriptions; an empty list means fine."""
    y, ig = spec["youtube"][lang], spec["instagram"][lang]
    phrase = squash(spec.get("search_phrase", {}).get(lang, ""))
    title = y["title"]
    found = []
    if not phrase:
        found.append("search_phrase missing: the words a person types to find this topic")
    if words(title) > TITLE_WORDS:
        found.append(f"title has {words(title)} words (limit {TITLE_WORDS})")
    plain = title.replace("\ufe0f", "")  # the invisible selector that turns a symbol into an emoji
    if len(EMOJI.findall(plain)) != 1 or not plain or not EMOJI.match(plain[-1]):
        found.append("title needs exactly one emoji, at the end")
    if phrase and not squash(y["description"]).startswith(phrase):
        found.append("description should open with the search phrase")
    if phrase and phrase not in squash(ig["caption"][:CAPTION_FRONT]):
        found.append(f"Instagram caption should carry the search phrase in its first {CAPTION_FRONT} characters")
    shorts = [t for t in y["hashtags"] if t.lower() == "#shorts"]
    if not shorts or not 2 <= len(y["hashtags"]) <= 5:
        found.append("YouTube needs #Shorts and 2-5 hashtags in all")
    if not 3 <= len(ig["hashtags"]) <= 8:
        found.append("Instagram needs 3-8 hashtags")
    if len(y["tags"]) < 3:
        found.append("YouTube needs at least 3 tags")
    has_dev = bool(DEVANAGARI.search(title))
    if lang == "hi" and not has_dev:
        found.append("Hindi title should be in Devanagari")
    if lang == "en" and has_dev:
        found.append("English title must not contain Devanagari")
    return found
