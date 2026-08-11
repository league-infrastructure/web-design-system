# The LEAGUE Design System v1.0 — rules and reasoning

Version 1.0 · 2026-08-11 · Status: draft, awaiting review

`design-system.html` shows the system. This file explains why each value is what it is, so
a future revision argues with the reasoning rather than re-deriving it.

Ambition level: **refine, not redesign.** Nothing here abandons the League's existing look.
Most changes exist because something measurably failed.

---

## 1. What this supersedes

| Source | Status |
|---|---|
| League Style Guide: Branding (2014) | Logo rules authoritative, with one amendment. Colour and type superseded. |
| League Colors: Blue Yellow Green (2020) | Fully superseded. |
| League Style Guide: 2025 Colors and Web Design (2024) | Fully superseded. |
| Live site CSS (jointheleague.org, Astro build) | Basis for the new tokens. |
| images.jointheleague.org (292 images, 22 logo files) | Canonical asset source. |

All three PDFs should be archived in Drive rather than left findable.

---

## 2. Colour

### Two oranges, two jobs

White on `#F37121` measures **2.92:1**. WCAG AA requires 4.5:1 for normal text and 3:1 for
large text and UI components. The live Donate and Volunteer buttons fail both readings.

The fix is not to abandon the brand orange. It is to stop asking it to do a job it cannot
do. `#F37121` remains the identity colour — logo, fills, large graphics. A darker
**`#B94C0A`** carries every interactive element: 5.12:1 on white, 4.66:1 on peach.

The two read as the same brand colour at a glance. Nothing about the site's warmth changes.

### The peach-strong exception

The hero gradient terminates at `#FCDAC5`. Action orange measures **3.90:1** there — a
fail, and one that only appears at the bottom of the gradient, which is exactly where the
hero's call-to-action link sits. `--color-action-hover` (#A34309) measures 4.75:1 and is
mandatory on that surface. `league.css` enforces it via selector, not documentation.

### Indigo as secondary

Chosen from four rendered directions (indigo, teal, navy, neutrals-only). It retires the
2020 teal-plus-chartreuse palette, which had no presence on the live site anyway.

`#5D5FEF` is the identity value. As **text** it needs one step darker — `#5457ED` — because
brand indigo measures only 4.48:1 on `--color-surface-alt`, and the site puts indigo text
on that surface.

### Muted text

`#85888C` measures 3.56:1 on white. It is used for dates, meta lines and hints — small text
that most needs the contrast. Replaced by `#6B6E73`: 5.12:1 on white, 4.75:1 on
surface-alt, 4.66:1 on peach. It reads as the same grey.

### Live failures this package fixes

| Element | Was | Now |
|---|---|---|
| Donate / Volunteer buttons | 2.92:1 | 5.12:1 |
| Orange link on peach hero | 2.66:1 | 4.75:1 |
| Muted text `#85888C` | 3.56:1 | 5.12:1 |
| Program pill `#F89820` | 2.21:1 | ≥ 4.5:1 (retired; see §5) |
| Program pill `#2ECC71` | 2.10:1 | ≥ 4.5:1 (retired; see §5) |

---

## 3. Type

**Barlow Semi Condensed** for display and h1–h3. **Inter** for body.

Trade Gothic was specified in the 2014 and 2024 guides — a decade of documentation for a
face that was never licensed for web use. The rule was unfollowable, so it was not followed,
and the site has been running Inter alone. Barlow Semi Condensed is the closest freely
licensed equivalent to Trade Gothic Condensed and gives headlines the compression the
brand always wanted.

Both fonts are vendored in `fonts/` as latin-subset woff2 under the SIL Open Font License.
No CDN, no third-party request.

**Body line height is 1.55.** The 2024 guide specified 20/24 (1.2) and 14/16 (1.14). Those
are display line heights applied to body copy; at paragraph length they are hard to read.

Body copy is capped at 68 characters (`--layout-measure`).

---

## 4. Space and shape

8pt grid for layout. 4pt and 12pt permitted **inside components only** — a button's
vertical padding, a tag's gap. The live site's stray 88px value is dropped; it fits no
system and appeared once.

Radii carry over from the live site unchanged: 12 / 24 / 40, plus a 6px for small controls
and a pill value for buttons and tags.

---

## 5. Class tags

The full system is documented in `data/class-tags.json` and rendered in
`design-system.html`. The reasoning:

The site lists 36 classes. These are **29 distinct classes** plus variants (Meetup, year,
location). Several are siblings a parent must tell apart at a glance — Robot Riot, Robot
Garage Projects, Robot Garage Apprentice, Motors Clinic and Soldering Clinic all live in
the Robot Garage.

**Colour cannot carry this.** People reliably distinguish about seven categorical hues, and
fewer at text-readable contrast. Twenty-nine colours would be twenty-nine near-identical
pastels.

So the tag uses two channels:

- **Colour = subject family.** Seven of them. Groups.
- **Icon = the specific class.** Twenty-nine unique. Identifies.

The consequence worth stating plainly: tags survive greyscale printing and colour-vision
deficiency (roughly 1 in 12 men), because the identity channel is not colour.

Icons are **Lucide v1.31.0** (ISC), chosen over hand-drawing so the set shares a grid,
weight and corner treatment, and so future classes have icons already waiting. Rendered at
15px from a 24×24 grid, stroke 2.25, `currentColor` — an icon can never drift from its
tag's text colour.

### Rules

- Every tag shows its icon. The icon is the identity channel, not ornament.
- A variant inherits its parent's colour and icon and appends a plain-text qualifier. It
  never gets its own colour or icon.
- Adding a class means picking an existing family and an unused Lucide icon. No new colours.
- **Never an eighth family.** A class that doesn't fit is Seasonal & camps.
- Icon-only tags are allowed in dense tables, but require a tooltip and an `aria-label`.

### What it replaces

Six flat-UI defaults — `#306998`, `#E74C3C`, `#2ECC71`, `#9B59B6`, `#3498DB`, `#F89820` —
none drawn from the brand, two failing contrast badly, with a Robotics red close enough to
brand orange to read as a rendering fault. They covered six of 29 classes.

---

## 6. Logo

The 2014 Branding guide remains authoritative on the mark, with one amendment.

**Two primary lockups, chosen by available space, not preference.** Horizontal in a
constrained row — site header, email signature, letterhead. Stacked everywhere else. No
single file does both jobs, and asking one to is how the current inconsistency started.

**The single-figure mark is a small-space exception.** This amends the 2014 "always a group
of people" rule. `logo_girl_flag.png` may be used as an icon or spot illustration, never as
a logo — five figures become a smudge at 24px.

**Never use a fragment alone.** `bolt.png` is part of the mark, not a mark.

### The horizontal lockup was rebuilt

`logo_JTL_horiz.png` shipped at 816 × 232 in an 8-bit palette. No usable resolution above
1×, so it softened on every retina display.

It was reconstructed by compositing the figures cropped from the 2889px `logo_white.png`
(recoloured via the alpha channel) with the 2887px `wordmark.png`, at the original's
measured proportions — wordmark height 0.573 × figures height, gap 0.172 × figures height.

Figure artwork was verified identical across `logo_JTL_horiz`, `logo_white` and
`figures_text_boy`: aspect ratios 1.220 / 1.221 / 1.217, same five figures, same poses.
This is a faithful reconstruction, not a substitution.

Result: a 4958 × 1400 master in orange, white and black, plus 1×/2×/3× exports — twelve
files, delivered previously as `league-logo-horizontal.zip`.

### Files to retire from `logos/`

| File | Why |
|---|---|
| `logo4.png` | 252px duplicate of the badge |
| `logo_JTL_horiz.png` | replaced by the rebuild |
| `logo_square_1000.png` | near-duplicate |
| `logo_blackbg.jpg` | JPEG artifacts, no alpha |
| `flag-sunburst.png` | only asset still using the retired yellow |
| `bolt.png` | logo fragment used alone, forbidden by the 2014 rules |
| `t-shirt image final.png` | merch, not a logo |
| `clearRobot3Color1.png`, `clearRobotRing4.png` | program marks — belong in their own folder |

Logo binaries are **not** vendored in this package; they live at images.jointheleague.org.

---

## 7. Still open

1. **Two token systems.** The live site runs hand-written `--color-*` and a shadcn/Tailwind
   HSL layer simultaneously. They disagree about orange (`#F37121` vs `#F97316`), and which
   one wins depends on selector order. One must be deleted. This package supplies the
   hand-written layer plus a Tailwind v4 `@theme` translation of it, so either survival path
   works — but the choice has not been made.
2. **Rename `figures_text_boy.png`.** The canonical primary asset should not be called "boy".
3. **Vector masters.** No SVG or EPS exists for the mark. Deferred, not resolved.
4. **Archive the three superseded PDFs** in Drive.

---

## 8. Verification

`tools/build.py` recomputes every contrast pairing this system claims — 54 of them — and
exits non-zero if any falls below 4.5:1. It also checks that the 29 class icons are unique,
that every class maps to a real family, that every referenced icon file exists, and that
there are exactly seven families.

Run `python3 tools/build.py --check` in CI. Nothing in this package asserts an
accessibility number by hand.

---

## 9. Process note

Eric wants to **see** options, not read hex codes or filenames. Multiple-choice questions
that describe colours or images in prose have failed repeatedly. Render comparisons as
images first, deliver them, then ask.

Earlier work produced `directions.html` (four palette directions, five headline faces) and
`logos_review.html` (all 22 logo files with proposed roles). Those were review artifacts and
are not part of this package; the decisions they produced are recorded above.
