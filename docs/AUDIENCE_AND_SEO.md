# Audience and discovery strategy

What we know, what we guess, and what to measure. Evidence grades: **[measured]** = observed directly on the reference
channel (see `research/zack_d_deep_study.md`); **[official]** = Google or Meta documentation; **[claimed]** = vendor or
creator blogs, no primary source (treat as a hypothesis to test); **[none]** = nobody has published it, so we test it.

## Who we are making this for
- **Primary: Hindi-first viewers in India on phones**, mostly 16-34, in metros and Tier 2-3 towns, watching Shorts and Reels in
  short bursts. [official] YouTube Shorts reaches 650 M+ monthly logged-in viewers in India (Google, Brandcast 2025).
  [claimed, older] Hindi was the most preferred video language in India (54% against English 16% in an older Google-reported
  survey); Hindi and regional languages were 85% of short-video consumption in 2022 (Statista summary).
- **Secondary: English-comfortable Indians and the diaspora** who want the same explainer in English.
- **Not targeted:** a US/UK audience. The English version is for India's English viewers, so it uses Indian examples (dal,
  chai, the pressure cooker) and no US-only references.
- **What they want from us:** one everyday mystery answered in under a minute, something to repeat to a friend, no jargon.
  Topics: body, kitchen and home objects, safety, how things work. These match the reference channel's reach categories [measured].
- **Sound off is likely**, so captions must carry the whole story. [none] We found no study of how many Indian viewers watch
  muted, so this is an assumption; it is cheap to honour because captions are already burned in.

## One video, two audiences: how we publish
1. **Two separate uploads**, one per language. Hindi (Devanagari title, Hindi voice and captions) is the main channel; English
   goes to its own channel or at least its own upload. [claimed] Guides advise keeping a clean language signal per video;
   mixing languages in metadata blurs which audience gets it. Hinglish can reach both but dilutes the Devanagari signal.
2. **Option to test later:** YouTube lets creators add several audio tracks to one video or Short, but only for creators
   with advanced features, rolled out gradually [official, `support.google.com/youtube/answer/13338784`]. That would need the
   caption-free picture plus uploaded subtitles instead of burned-in ones, so it is a pipeline change, not a setting. Not done.
3. **Instagram Reels:** the same two cuts, with their own captions (written to be searched, see below).

## Why people will watch (the part that decides reach)
[claimed, consistent across many sources, no official weights] The feed decides a Short's reach, by testing it on a small
audience first: if too many swipe away in the first seconds, distribution stops; replays and watching to the end help.
YouTube's own metric for this is "viewed vs swiped away" in Studio [official]. Instagram has said watch time, sends per reach
and likes per reach are its top signals; sends (DM shares) are described as the strongest for reaching new people, though the
"3-5 times a like" figure has no primary source [claimed].
What we do about it:
- **First second:** a question the viewer can answer wrongly, over a picture that is already doing something (`research/script_craft.md`).
- **Length:** the reference channel's median is 35 s [measured]; aim for 30-40 s, never padding.
- **New angle or change every ~3 s**; no held shot over ~1 s of no change (validated by `picture_keeps_moving`).
- **Loop:** the last line returns to the first image, so a replay feels natural.
- **Share trigger:** end on something a person wants to send to someone ("send this to whoever counts the whistles"); put it
  in the Instagram call to action, because sends are the signal that moves reach there.

## Titles, descriptions, tags (discovery through search and suggestions)
The reference channel uses **no description and no tags on any of 90 Shorts** [measured] and still reaches millions, because
the feed does the work and it is established. A new channel should not rely on that: metadata costs nothing and feeds search.
Rules (checked by `pipeline/seo.py`, run inside `validate.py` as `hi_seo` / `en_seo`):
- **Title: at most 8 words (the reference averages 6.2 [measured]), one emoji at the end, in the language of the video.**
  Front-load How / Why / What if. Hindi in Devanagari, English not mixed in.
- **`search_phrase` per language** (new field in `video.json`): the plain words a person types to find the topic, e.g.
  "why does a pressure cooker whistle". It must appear in the title or the first lines of the description, and open the
  description and the Instagram caption. YouTube itself shows such a phrase under every Short as a search chip [measured].
- **Description:** opens with the search phrase and one honest sentence; 2-5 hashtags in all, `#Shorts` first, in the description
  not the title [claimed; guides conflict on hashtags in titles]. Up to three show above the title [claimed].
- **Tags:** at least three; low weight [claimed], kept for spelling variants and Hinglish ("pressure cooker ki seeti").
- **Instagram:** keywords in the first ~125 characters (what shows before "more"), 3-8 hashtags [claimed: hashtags help
  search, not reach], and the topic said aloud in the voice-over, because Instagram transcribes speech [claimed].
- **Thumbnail:** one subject, 1-3 words, readable small. YouTube's feed rarely shows it for Shorts, so it matters most for the
  channel page, search and Instagram's grid.
- **Honesty:** titles never promise what the video does not show; the pinned comment is a question that invites an answer.

## When to post, and how often
- The reference posts **5 a day at fixed slots** [measured]. We cannot match that quality at that rate; the target stays 3 a
  day, at the same three times every day so that the audience and the system can learn the pattern.
- **Starting hypothesis for India (IST):** 07:30, 13:00, 20:00. [claimed] sources disagree (1-4 pm, 7-9 pm, late night). Treat
  them as three experiments: after two weeks compare views at 24 h per slot from Studio and keep the best two.
- Post the Hindi and English versions at different times, since they target different viewers.

## What we measure (a human fills `research/performance_log.md` from YouTube Studio and Instagram Insights)
We have no analytics access, so none of the above is proven for us. Per video: impressions, viewed (not swiped away) %,
average view duration %, likes / views, comments / views, shares or sends, subscribers gained, traffic source (Shorts feed,
search, suggested). Reference benchmarks [measured]: likes 2.4-4.6% of views; comments 0.015-0.06% of views.
Decision rules: if swipe-away is high, the first line and first frame are wrong; if viewed % is fine but shares are low, the
ending has no reason to send; if traffic is mostly search, the title and search phrase are carrying it.

## Honest limits
Everything marked [claimed] is a hypothesis. No one outside the platforms has published reliable weights, and this project
has not yet published a single video, so it has zero first-party evidence. The study improves the odds; it does not guarantee
reach. Never fabricate trends or numbers in a video.
