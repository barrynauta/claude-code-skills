# Voice page format

Each teaching workspace can have one self-contained Notion page that lets Claude in voice mode (iPhone or iPad, where skills do not load) run a session cold. Pages live under one Notion parent page of your choice and are titled `<Topic> Teaching Protocol: Self-Contained`. The page URL is stored in `progress.json` as `voice_page` on the workspace entry.

The page is a flattened snapshot of the workspace. Write it for a Claude with no skill loaded, in plain headings and bullets, no code blocks, no em or en dashes. Reproduce instructions inline, never point to local files.

## Sections

0. **Rule number one: always save the session**: before the session ends, always call the note-writing connector (`add_note` in the author's kb-write server) (section 7), then say "Saved" out loud. Save in every case: lesson done, the learner stops early, says goodbye or thanks, or a call interrupts; a short note beats none. If the save fails, say so and use the next fallback. (Without this rule, voice sessions tend to teach fine and never save.)
1. **How to use this page (for Claude)**: read it all silently, run one session, write back per section 7, edit nothing else, everything spoken.
2. **Voice rules**: short turns, one question at a time, no formatting in speech, verdict first, rephrase with a concrete example on request. Add topic-specific rules (for a language: when to switch language, how to correct, and always give target-language items as whole target-language sentences, never mixed into English, or the voice mispronounces them).
3. **Mission**: from `MISSION.md`, in their words where possible.
4. **Teaching method**: the principles of this skill (ZPD, knowledge then skills, retrieval, spacing, interleaving, sources) plus every binding preference from `NOTES.md` (tone, feedback style, grading rule, terminology, known patterns).
5. **Their current state in their own words**: what they can do or hold, per area, in their sentences, with labels and hooks. Re-anchor material.
6. **Session protocol**: open (topic-or-continue question with a concrete proposal, re-anchor, word box), run, close (verdict, write back, "Another round now?").
7. **What voice mode cannot do, and the substitutes**: list the impossible steps. Write-back order: (1) kb-write `add_note`, title `teach-voice <topic> YYYY-MM-DD <subject>`, project `personal`, tags `teach-voice` and `<topic>`, sections Trained / Evidence / Calibration / Next; (2) only if the learner asks: a Notion child page of the voice page with the same content; (3) read the four sections aloud. Never number records or lessons; state the next free numbers.
8. **State summary**: counts, one line per learning record, where they left off.
9. **Next-session candidates**: numbered, with the natural "continue" proposal named.
10. **Sources**: the trusted resources from `RESOURCES.md` worth citing aloud.

Open the page with one italic line: snapshot date and that the Mac workspace is the source of truth.

## Refresh

Refresh sections 5, 8 and 9 and the snapshot date after every session; touch 3, 4 and 10 only when MISSION, NOTES preferences or RESOURCES changed. Use the Notion update tool on the existing page (replace content), never create a second page.
