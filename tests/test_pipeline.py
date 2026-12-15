import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
sys.path.append(str(Path(__file__).resolve().parent.parent / "blender/lib"))  # after: it has a studio.py too
import audio
import build
import geometry
import studio
import subtitles
import validate
from common import normalize, write_json


class Captions(unittest.TestCase):
    EN = "You step out of the bath, and your fingers look like raisins. Why?"
    HI = "नहाकर निकलो, तो उंगलियाँ किशमिश जैसी दिखती हैं। क्यों?"

    def test_captions_are_short_groups_that_keep_every_word(self):
        for text, lang in ((self.EN, "en"), (self.HI, "hi")):
            parts = subtitles.chunks(text, lang)
            self.assertEqual(" ".join(parts), text)
            for part in parts:
                self.assertLessEqual(len(part.split()), subtitles.MAX_WORDS, part)
                self.assertLessEqual(len(part), subtitles.MAX_CHARS, part)

    def test_captions_do_not_break_after_a_function_word_or_before_a_hindi_postposition(self):
        self.assertEqual(subtitles.chunks("out of a long bath.", "en"), ["out", "of a long", "bath."])
        self.assertEqual(subtitles.chunks("नहाने के बाद उंगलियाँ", "hi"), ["नहाने के बाद", "उंगलियाँ"])

    def test_a_group_ends_at_punctuation(self):
        self.assertEqual(subtitles.chunks("Stop. Now go on", "en"), ["Stop.", "Now go on"])

    def test_cues_cover_the_spoken_time_of_their_own_language(self):
        lines = [{"en": self.EN, "hi": self.HI, "start": 2.0, "dur": 6.0, "voiced": {"en": 4.0, "hi": 5.5}}]
        for lang in ("en", "hi"):
            cues = subtitles.cues(lines, lang)
            self.assertEqual(cues[0]["start"], 2.0)
            self.assertAlmostEqual(cues[-1]["end"], 2.0 + lines[0]["voiced"][lang], places=2)
            for a, b in zip(cues, cues[1:]):
                self.assertLessEqual(a["end"], b["start"] + 1e-9)

    def test_srt_format(self):
        srt = subtitles.to_srt([{"start": 0, "end": 61.5, "text": "Hi"}])
        self.assertEqual(srt, "1\n00:00:00,000 --> 00:01:01,500\nHi\n")

    def test_ass_times_and_font_follow_the_language(self):
        ass = subtitles.to_ass([{"start": 1.0, "end": 61.5, "text": "नमस्ते"}], "hi")
        self.assertIn("Dialogue: 0,0:00:01.00,0:01:01.50,cap,", ass)
        self.assertIn("Kohinoor Devanagari", ass)


class Beats(unittest.TestCase):
    def test_each_beat_fits_the_longer_narration_and_both_tracks_stay_aligned(self):
        sr = build.SR
        clips = {"hi": [np.ones(sr), np.ones(sr)], "en": [np.ones(2 * sr), np.ones(sr // 2)]}
        lines, tracks, duration = build.beats([{"hi": "a", "en": "a"}, {"hi": "b", "en": "b"}], clips)
        self.assertEqual(len(tracks["hi"]), len(tracks["en"]))
        self.assertAlmostEqual(lines[0]["dur"], 2 + build.GAP, places=2)
        self.assertEqual(lines[1]["start"], lines[0]["dur"])
        self.assertEqual(lines[1]["voiced"], {"hi": 1.0, "en": 0.5})
        self.assertGreaterEqual(duration, lines[1]["start"] + lines[1]["dur"])
        self.assertAlmostEqual(duration * build.FPS, round(duration * build.FPS), places=6)


class History(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = studio.connect(Path(self.tmp.name) / "h.db")
        self.meta = {"topic": "Why shooting stars are tiny pebbles", "main_subject": "Geminid meteor shower",
                     "premise": "A shooting star is a tiny pebble burning up, and the Geminids come from an asteroid",
                     "category": "space"}

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_slots_count_up_and_only_validated_videos_count(self):
        a = studio.claim(self.db, "2026-12-15", "a", self.meta, "out/a")
        b = studio.claim(self.db, "2026-12-15", "b", dict(self.meta, topic="Why octopuses have three hearts"), "out/b")
        self.assertEqual((a, b), (1, 2))
        self.assertEqual(studio.completed_count(self.db, "2026-12-15"), 0)
        studio.set_status(self.db, "a", "completed")
        self.assertEqual(studio.completed_count(self.db, "2026-12-15"), 1)

    def test_claiming_same_slug_again_keeps_its_slot(self):
        self.assertEqual(studio.claim(self.db, "2026-12-15", "a", self.meta, "o"), 1)
        self.assertEqual(studio.claim(self.db, "2026-12-15", "a", self.meta, "o"), 1)

    def test_same_premise_with_new_title_is_flagged_but_new_subject_is_not(self):
        studio.claim(self.db, "2026-12-15", "a", self.meta, "o")
        rehash = {"topic": "The secret of falling stars", "main_subject": "Geminid meteors",
                  "premise": "A shooting star is really a tiny pebble burning up; Geminids come from an asteroid"}
        other = {"topic": "Why octopuses have three hearts", "main_subject": "Octopus",
                 "premise": "Two hearts feed the gills and one feeds the body"}
        self.assertEqual([h["slug"] for h in studio.similar(self.db, rehash)], ["a"])
        self.assertEqual(studio.similar(self.db, other), [])

    def test_only_one_political_video_a_day(self):
        political = dict(self.meta, category="politics")
        studio.claim(self.db, "2026-12-15", "p1", political, "o1")
        with self.assertRaises(ValueError):
            studio.claim(self.db, "2026-12-15", "p2", political, "o2")
        self.assertEqual(studio.claim(self.db, "2026-12-16", "p2", political, "o2"), 1)
        self.assertEqual(studio.claim(self.db, "2026-12-15", "s", self.meta, "o3"), 2)

    def test_search_needs_every_word_and_reads_hindi_scripts(self):
        studio.claim(self.db, "2026-12-15", "a", self.meta, "o")
        studio.set_status(self.db, "a", "completed", script="टूटता तारा तारा नहीं है")
        self.assertEqual([r["slug"] for r in studio.search(self.db, ["PEBBLE", "asteroid"])], ["a"])
        self.assertEqual([r["slug"] for r in studio.search(self.db, ["तारा"])], ["a"])
        self.assertEqual(studio.search(self.db, ["pebble", "octopus"]), [])


class Sound(unittest.TestCase):
    def test_effects_sit_on_cuts_and_fractions(self):
        lines = [{"start": 0.0, "dur": 2.0, "sfx": ["boom", "riser@1"]},
                 {"start": 2.0, "dur": 4.0, "sfx": ["whoosh", "impact@0.5"]}]
        self.assertEqual([(round(t, 2), n) for t, n in audio.events(lines)],
                         [(0.0, "boom"), (0.7, "riser"), (1.78, "whoosh"), (4.0, "impact")])


class Mix(unittest.TestCase):
    def test_twist_on_a_line_at_the_very_end_does_not_overrun_the_track(self):
        out = audio.mix(np.zeros(100, np.float32), [{"start": 1.0, "dur": 0.01, "twist": True}], 1.02)
        self.assertEqual(len(out), int(1.02 * audio.SR))


class Stale(unittest.TestCase):
    def test_edited_line_is_detected_and_timing_fields_are_ignored(self):
        line = {"hi": "a", "en": "b", "visual": "v"}
        timeline = {"lines": [{**line, "start": 0, "dur": 1, "voiced": {"hi": 1, "en": 1}}]}
        self.assertFalse(build.stale_lines({"lines": [line]}, timeline))
        self.assertTrue(build.stale_lines({"lines": [{**line, "en": "c"}]}, timeline))


class KeptBeats(unittest.TestCase):
    def test_new_wording_keeps_the_rendered_beats_or_says_which_line_does_not_fit(self):
        sr, spec = build.SR, [{"hi": "a", "en": "a"}]
        lines, tracks, _ = build.beats(spec, {"hi": [np.ones(sr)], "en": [np.ones(sr)]}, fixed=[2.5])
        self.assertEqual((lines[0]["dur"], len(tracks["hi"])), (2.5, int(2.5 * sr)))
        with self.assertRaisesRegex(ValueError, "line 0"):
            build.beats(spec, {"hi": [np.ones(3 * sr)], "en": [np.ones(sr)]}, fixed=[2.5])


class Freeze(unittest.TestCase):
    def test_grain_is_averaged_away_but_movement_is_not(self):
        rng = np.random.default_rng(0)
        base = np.tile(np.arange(0, 160, 2), (128, 1)).astype(np.int16)
        grain = base + rng.integers(-3, 4, base.shape)
        moved = np.roll(base, 12, axis=1)
        self.assertLess(np.abs(validate.block_mean(base) - validate.block_mean(grain)).max(), 3)
        self.assertGreater(np.abs(validate.block_mean(base) - validate.block_mean(moved)).max(), 3)


class Normalise(unittest.TestCase):
    def test_normalize_folds_punctuation_and_nukta(self):
        self.assertEqual(normalize("रफ़्तार, से!"), normalize("रफ्तार से।"))


class FilmKeys(unittest.TestCase):
    def test_library_edits_trigger_a_rerender_but_do_not_disown_a_finished_film(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, lib = Path(tmp) / "video", Path(tmp) / "blender"
            (folder / "assets").mkdir(parents=True)
            lib.mkdir()
            (folder / "assets/scene.py").write_text("a = 1")
            write_json(folder / "assets/timeline.json", {"duration": 1.0, "lines": [{"start": 0.0, "dur": 1.0}]})
            (lib / "x.py").write_text("v = 1")
            with mock.patch.object(build, "BLENDER_DIR", lib):
                own, film = build.scene_key(folder), build.picture_key(folder)
                (lib / "x.py").write_text("v = 2")
                self.assertEqual(build.scene_key(folder), own)
                self.assertNotEqual(build.picture_key(folder), film)
                (folder / "assets/scene.py").write_text("a = 2")
                self.assertNotEqual(build.scene_key(folder), own)


class Lathe(unittest.TestCase):
    CYLINDER = [(0, 0), (1, 0), (1, 2), (0, 2)]  # (radius, height), counter-clockwise

    def check(self, sweep, share):
        verts, faces, cut = geometry.lathe(self.CYLINDER, 0.0, sweep, segments=96)
        edges = Counter(frozenset(pair) for f in faces for pair in zip(f, f[1:] + f[:1]))
        self.assertEqual(set(edges.values()), {2}, "the solid must be closed, including across the cut")
        volume = sum(np.dot(verts[f[0]], np.cross(verts[a], verts[b])) / 6 for f in faces for a, b in zip(f[1:], f[2:]))
        self.assertAlmostEqual(volume, np.pi * 2 * share, delta=0.01)  # positive: faces point outwards
        return cut

    def test_a_full_turn_is_a_closed_solid_without_cut_faces(self):
        self.assertFalse(any(self.check(2 * np.pi, 1.0)))

    def test_a_cutaway_stays_closed_and_marks_its_two_cut_faces(self):
        self.assertEqual(sum(self.check(1.5 * np.pi, 0.75)), 2)


class Intelligible(unittest.TestCase):
    def test_one_buried_line_fails_even_when_the_average_is_high(self):
        self.assertTrue(validate.intelligible([0.9, 0.85, 0.8])[0])
        ok, detail = validate.intelligible([0.95, 0.95, 0.2])
        self.assertFalse(ok)
        self.assertEqual(detail["weakest_line"], 2)


class ShortCues(unittest.TestCase):
    def test_a_cue_too_short_to_read_joins_the_next_one(self):
        lines = [{"hi": "जब, भाप का ज़ोर भारी पड़ता है", "start": 0.0, "dur": 3.0, "voiced": {"hi": 2.0}}]
        cues = subtitles.cues(lines, "hi")
        self.assertTrue(cues[0]["text"].startswith("जब, भाप"))
        self.assertTrue(all(c["end"] - c["start"] >= subtitles.MIN_CUE for c in cues))
        self.assertEqual(" ".join(c["text"] for c in cues), lines[0]["hi"])


class Sources(unittest.TestCase):
    def test_the_same_page_cited_twice_counts_once(self):
        claims = [{"claim": "a", "url": "https://x.org/page"}, {"claim": "b", "url": "https://x.org/page#part"}]
        self.assertEqual(validate.distinct_sources(claims), 1)
        self.assertEqual(validate.distinct_sources(claims + [{"claim": "c", "url": "https://y.org/"}]), 2)


class Seo(unittest.TestCase):
    def spec(self, **over):
        y = {"title": "Why Does A Cooker Whistle? 🍲", "description": "Why does a cooker whistle? Steam lifts a weight.",
             "hashtags": ["#Shorts", "#Science"], "tags": ["a", "b", "c"]}
        i = {"caption": "Why does a cooker whistle? 🍲 Steam fights a weight.", "hashtags": ["#a", "#b", "#c"]}
        spec = {"search_phrase": {"en": "why does a cooker whistle"}, "youtube": {"en": {**y, **over}}, "instagram": {"en": i}}
        return spec

    def test_a_good_spec_passes(self):
        import seo
        self.assertEqual(seo.problems(self.spec(), "en"), [])

    def test_each_rule_catches_its_own_fault(self):
        import seo
        text = lambda **o: " ".join(seo.problems(self.spec(**o), "en"))
        self.assertIn("emoji", text(title="Why Does A Cooker Whistle"))
        self.assertIn("emoji", text(title="Why 🍲 Does A Cooker Whistle? 🍲"))
        self.assertIn("words", text(title="Why Does A Pressure Cooker Make That Loud Noise Every Time? 🍲"))
        self.assertIn("open with the search phrase", text(description="Steam lifts a weight. Why does a cooker whistle?"))
        self.assertIn("#Shorts", text(hashtags=["#Science", "#Facts"]))
        self.assertIn("tags", text(tags=["a"]))

    def test_hindi_is_compared_with_its_vowel_signs_intact(self):
        import seo
        self.assertEqual(seo.squash("कुकर सीटी क्यों मारता है?"), "कुकर सीटी क्यों मारता है")

    def test_empty_title_and_emoji_selector_are_handled(self):
        import seo
        self.assertIn("emoji", " ".join(seo.problems(self.spec(title=""), "en")))
        self.assertNotIn("emoji", " ".join(seo.problems(self.spec(title="Why Does A Cooker Whistle? ☀\ufe0f"), "en")))

    def test_language_signal_and_missing_phrase(self):
        import seo
        spec = self.spec(title="कुकर क्यों? 🍲")
        self.assertIn("Devanagari", " ".join(seo.problems(spec, "en")))
        del spec["search_phrase"]
        self.assertIn("search_phrase missing", " ".join(seo.problems(spec, "en")))


class Engines(unittest.TestCase):
    def test_the_voice_name_picks_the_engine_and_speed_becomes_that_engines_setting(self):
        import voice
        self.assertEqual(voice.engine_of("hf_alpha"), "kokoro")
        self.assertEqual(voice.engine_of("hi-IN-SwaraNeural"), "edge")
        self.assertEqual(voice.engine_of("piper:hi_IN-priyamvada-medium"), "piper")
        self.assertEqual(voice.edge_rate(1.0), "+0%")
        self.assertEqual(voice.edge_rate(1.15), "+15%")
        self.assertEqual(voice.edge_rate(0.9), "-10%")


class Motion(unittest.TestCase):
    def test_a_long_slow_drift_is_reported_and_a_short_hold_is_not(self):
        import validate
        changes = [0.5] * 24 + [0.1] * 48 + [0.5] * 24 + [0.1] * 12 + [0.5] * 24
        self.assertEqual(validate.held_stretches(changes, 24), [(1.0, 3.0)])


if __name__ == "__main__":
    unittest.main()
