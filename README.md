# The LEAGUE Design System v1.0

One folder. Open `design-system.html` in a browser to see it; import from `css/` or
`tokens/` to use it.

```
web-design-system/
├── design-system.html      the rendered reference — start here
├── DESIGN-SYSTEM.md        the rules and the reasoning behind every value
├── tokens/
│   ├── tokens.json         source of truth (W3C design-tokens format)
│   ├── tokens.css          generated — CSS custom properties
│   └── tailwind.css        generated — Tailwind v4 @theme block
├── css/
│   ├── league.css          import this: reset, type, layout, components
│   ├── fonts.css           self-hosted @font-face declarations
│   └── class-tags.css      generated — the tag component + 7 families
├── data/
│   └── class-tags.json     source of truth — 29 classes, 7 families, 29 icons
├── icons/
│   ├── class-tags.svg      generated — <symbol> sprite of the 29 class icons
│   └── lucide/             the 29 source SVGs (Lucide v1.31.0, ISC)
├── fonts/                  Inter + Barlow Semi Condensed, latin woff2 (OFL)
└── tools/
    ├── build.py            regenerate + verify contrast
    └── build_docs.py       regenerate design-system.html
```

## Use it

Plain CSS — one import pulls in fonts, tokens, components and tags:

```css
@import "web-design-system/css/league.css";
```

```html
<a class="button button--primary" href="/donate">Donate</a>

<span class="tag tag--robotics">
  <svg class="tag__icon" aria-hidden="true"><use href="/icons/class-tags.svg#tag-bot"></use></svg>
  <span class="tag__label">Robot Riot</span>
</span>
```

Inline `icons/class-tags.svg` once per page (or reference it by URL, as above) so `<use>`
can find the symbols.

Tailwind v4:

```css
@import "web-design-system/css/fonts.css";
@import "web-design-system/tokens/tailwind.css";
```

Anything that reads W3C design tokens — Style Dictionary, Tokens Studio, most token
importers — takes `tokens/tokens.json` directly.

## Change it

`tokens/tokens.json` and `data/class-tags.json` are the only files you edit by hand.
Everything marked *generated* is overwritten.

```bash
python3 tools/build.py        # regenerate CSS + sprite, verify contrast
python3 tools/build_docs.py   # regenerate design-system.html
python3 tools/build.py --check   # CI: fail if generated files are stale or contrast fails
```

`build.py` recomputes all 54 colour pairings the system claims and exits non-zero on any
failure. No accessibility claim in this package is asserted by hand.

## The three things most likely to trip you up

**Two oranges.** `--color-brand-orange` (#F37121) is identity only — it measures 2.92:1 on
white and cannot carry text or a button label. `--color-action-default` (#B94C0A) is the
interactive colour. Mixing them up is the single most common failure on the current site.

**The peach-strong rule.** Action orange fails against `--color-surface-peach-strong`
(#FCDAC5, the hero gradient terminus) at 3.90:1. `league.css` shifts links inside
`.hero__gradient` and `.surface-peach-strong` to `--color-action-hover` automatically —
don't override it.

**Tags need their icon.** Colour names the family (7); the icon names the class (29). A tag
without its icon is ambiguous — five Robot Garage classes share one colour.

## One token system only

The live site currently runs two token layers at once: hand-written `--color-*` and a
shadcn/Tailwind HSL layer. They disagree about orange (`#F37121` vs `#F97316`) and which
one wins depends on selector order. Adopting this package means deleting one of them.
That decision is still open — see `DESIGN-SYSTEM.md`.

## Licences

- Fonts: Inter and Barlow Semi Condensed, SIL Open Font License 1.1 (`fonts/LICENSE-*.txt`)
- Icons: Lucide v1.31.0, ISC
- Everything else: The LEAGUE
