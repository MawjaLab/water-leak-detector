# Flagship & Clip Structure — Proposal

**Status: proposal (Planned) — not yet decided.** Saved from the 2026-07-24 project review (report sections 7 and 8) for the project owner to apply. Nothing here is binding until the owner maps it into `00-series-overview.md`; published titles and teaching choices are owner decisions. Follows the brand content rules (formats, title rules, chapter cards, bilingual rules).

## 1. Educational Content Structure (recommendation)

- **Audience:** Arabic-speaking electronics beginners, students and makers (overview §Target Audience).
- **Assumed prior knowledge:** Ohm's law — nothing else.
- **Learning objectives:** LR-001…LR-004 as defined in `docs/01-requirements/requirements.md`.

**Format recommendation** (closes the gap that `00-series-overview.md` lists 11 planning rows without assigning formats):

- **One flagship** (60–120 min): the complete workflow — idea → fab-ready PCB — structured by the five brand chapter cards: `01 الفكرة — The Idea` · `02 LTspice` · `03 KiCad Schematic` · `04 PCB Layout` · `05 البناء والقياس — Build & Measure`.
- **6–8 standalone clips**, cut along the existing episode-plan rows, each mapped to one chapter card and given a question-shaped, searchable title (no episode numbers — brand rule). Example title shape already in the series overview: "how do you know 200 kΩ is the right threshold?" for the requirements clip.
- **Short-form hooks** from the most visual moments: buzzer triggering on real water, PCB 3D-render reveal, the hysteresis sweep.

**Strongest demonstrations, in teaching order:**

1. Water resistance measured live with a drifting DMM — the drift is *explained* (electrode polarization → electrolysis limitation), not hidden (LR-001).
2. LTspice divider sweep next to the same curve measured on the breadboard, side by side (LR-002).
3. Hysteresis shown empirically first (potentiometer sweep on camera), named second (didactic note in `00-series-overview.md`).
4. The resistor-by-resistor schematic walk — every fixed resistor gets a nameable role (LR-003).

**Common-mistake moments** (brand format, error-red only here):

- "Buzzer straight onto the divider — why it can't work" (loading, no threshold, no hysteresis).
- The DMM drift itself, if framed as "why does my meter not settle?".

## 2. Flagship Outline (proposal)

- **Working title (search-shaped, no numbers):** "جهاز إنذار تسرب الماء — من الفكرة إلى الـ PCB". English caption line: "Water Leak Alarm from Idea to PCB — No Microcontroller".
- **Hook (cold open, before the ≤ 3.5 s brand intro):** water creeping toward a running washing machine → buzzer screams → "no chip, no code — three transistors and the resistors you'll understand by the end" (spoken Arabic, English technical terms embedded).
- **Chapters = the five brand cards:**
  1. `01 الفكرة` — problem, commercial leak alarms, why build it ourselves; decisions D-001 (auto-reset) and D-002 (2×AA) explained on camera.
  2. `02 LTspice` — divider sweep, Schmitt transfer, standby budget (SIM-01…SIM-03 plots as screen recordings, dark theme).
  3. `03 KiCad Schematic` — every resistor named and justified (LR-003 core segment).
  4. `04 PCB Layout` — placement and routing reasoning, silkscreen logo, 3D-render reveal.
  5. `05 البناء والقياس` — breadboard, perfboard soldering, the bench sequence from the requirements' verification plan, simulation-vs-measurement comparison with deviations explained.
- **Honesty beats (mandatory):** electrolysis limitation stated openly; "simulated ≠ validated" said explicitly at the 3D render; temperature corners labeled simulated-only.
- **Key takeaway:** "a resistance you can't control becomes a voltage you can — that's the divider."
- **End:** 20 s endcard, verbal Arabic CTA, lead-magnet mention (e.g. resistor-roles cheat sheet: "الـ cheat sheet في الوصف").

## Open points

- Owner decision: adopt the flagship + clips mapping and add a format/chapter-card column to the episode table in `00-series-overview.md`.
- Clip titles: draft as standalone search queries per clip when the mapping is adopted (brand title rules; one English keyword chip each).
