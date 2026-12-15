# Lessons (each proven by looking at a before and an after)

## Picture
- **Surface detail must be geometry.** A sub-millimetre shader bump was invisible; displacing a high-resolution
  mesh (subdivision 3, about 1 mm grooves) read clearly. -> `lib/hand.py`.
- **Exaggerate.** Anatomically sized features do not survive a phone screen.
- **Lights follow the camera** (`studio.relight`), otherwise whichever side faces away is mud.
- **Macro shots contain only the subject.** The rest of the body ends up between it and the camera.
- **Cut body parts cleanly and keep the cut out of frame:** bisect and fill, then hang the part so the cut is above
  the top edge. A ragged hole reads instantly as broken 3D.
- **Glass-like x-ray needs a deep colour and a wide edge falloff**, or it vanishes into a blue backdrop.
- **A pose baked from a hidden object comes out empty.** Copy the mesh instead of baking twice.
- **Per-object amounts on shared materials:** drive them from object custom properties (skin shaders live in
  node groups that material copies still share).
- **Particles need three independent random numbers** (angle, speed, phase); one gives a visible chain.

## Sound and script
- At equal speed Hindi Kokoro runs longer than English. Start at Hindi 1.25, English 1.05, then balance wording
  until `build.py voice` flags no line.

## Pipeline
- Render the picture once without captions and burn captions per language with libass (it shapes Devanagari).
- About 2-3.5 s per 1080x1920 frame on an M1 Pro: a 45 s video is about 45 minutes. Check stills first.

## Captions (before/after: text on screen 6 -> 8)
- Large captions (128 px) under the subject, grouped so none ends on a function word and no Hindi group starts
  with a postposition. -> `pipeline/subtitles.py`.

## Structure (cut 2 -> cut 3: visuals 4->5, motion 3->5, pacing 4->5, hook 5->6)
- Remove the weakest shot instead of rebuilding it.
- Start a transformation from zero on screen; a subject that begins half-changed reads as not changing.
- A frozen-frame test passes slow drifts. `validate.py` now measures held stretches; run `build.py preview`
  and clear them before any full render.
- A thumbnail taken from an x-ray frame does not say what the video is about (thumbnail 5->3).

## Water (before/after stills, same frames)
- Drops need full transmission, IOR 1.33 and a coat. Tinted alpha drops looked like matte pills to every critic.
  -> `props.water`.

## Tried, not yet proven
- Shots spanning several lines on one object: cut 2 did not score higher on pacing or visuals than cut 1.
- Parts cut off a body (loose fingers) read as placeholders, however they are extended.

## A place behind the subject (proven 2026-12-15, pressure cooker)
**Failed:** the cooker floated in a blue gradient; critic: "no kitchen", visuals 6.5, subject 6. **Fixed:** `blender/lib/sets.py`
`kitchen()` (counter, tiled wall, shelf, hanging tools) plus `studio.look(..., fstop=6)`. Critic on the next cut: visuals 7,
subject 7, text 7.5, metadata 7.5. **Apply:** every video gets a set; tile textures on a wall box need the mapping turned
into the wall's plane (a flat colour means the pattern is in the wrong plane).
**Side effect to remember:** depth of field blurs anything attached to the camera. Put HUD items on an object moved each frame
to 0.93 x the focus distance, or the readout becomes a smear (critic: "unreadable 9-27 s").
