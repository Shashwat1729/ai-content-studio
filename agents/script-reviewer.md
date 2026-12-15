# Independent script reviewer (use as a general-purpose subagent before rendering)
Give it the path to video.json. It must not edit files. It checks:
1. Every claim in narration, subtitles and metadata against the listed sources (fetch them).
2. Natural spoken Hindi that a TTS voice will read well.
3. English translation accuracy.
4. Anything misleading in titles, captions or hashtags.
Return numbered must-fix / optional items with exact replacement text and a one-line verdict.
