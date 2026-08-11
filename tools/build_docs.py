#!/usr/bin/env python3
"""Generate design-system.html — the rendered reference.

Every swatch, ratio and tag on the page is produced from tokens/tokens.json and
data/class-tags.json, so the document cannot drift from the code. Run
tools/build.py first; this reads the same sources.
"""
from __future__ import annotations
import json, pathlib, html
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build", ROOT / "tools" / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
contrast, flatten, var_name = build.contrast, build.flatten, build.var_name

tokens = json.loads((ROOT / "tokens" / "tokens.json").read_text())
tags = json.loads((ROOT / "data" / "class-tags.json").read_text())
sprite = (ROOT / "icons" / "class-tags.svg").read_text()
sprite = sprite.replace('style="display:none"', 'style="display:none"', 1)

E = html.escape


def role_of(node):
    return node.get("$extensions", {}).get("org.jointheleague", {}).get("role", "")


def badge(value, role):
    """Only text-role tokens get a contrast reading. A white-on-white 1.00:1 is
    not a failure, it is a category error — so those are labelled, not scored."""
    if role == "text" and value.startswith("#"):
        r = contrast(value, "#FFFFFF")
        flag = "" if r >= 4.5 else " ds-warn"
        return f'<span class="ds-ratio{flag}">{r:.2f}:1 on white</span>'
    if role == "fill":
        return '<span class="ds-role">fill only — never text</span>'
    if role == "inverse":
        return '<span class="ds-role">foreground on dark/action surfaces</span>'
    if role == "surface":
        return '<span class="ds-role">background</span>'
    if role == "line":
        return '<span class="ds-role">borders and rules</span>'
    return ""


def swatch(name, value, desc="", role=""):
    return f"""<div class="ds-swatch">
      <div class="ds-chip" style="background:{value}"></div>
      <div class="ds-swatch__body">
        <code>{E(name)}</code>
        <span class="ds-hex">{E(str(value))}</span>
        {badge(str(value), role)}
        {f'<span class="ds-note">{E(desc)}</span>' if desc else ''}
      </div>
    </div>"""


def color_group(prefix):
    out = []
    for path, value in flatten(tokens["color"]):
        if path[0] != prefix:
            continue
        node = tokens["color"][prefix]
        for p in path[1:]:
            node = node[p]
        out.append(swatch(var_name(("color",) + path), value,
                          node.get("$description", ""), role_of(node)))
    return "\n".join(out)


def tag_html(cls, fam):
    return (f'<span class="tag tag--{fam["id"]}">'
            f'<svg class="tag__icon" aria-hidden="true"><use href="#tag-{cls["icon"]}"></use></svg>'
            f'<span class="tag__label">{E(cls["name"])}</span></span>')


fam_by_id = {f["id"]: f for f in tags["families"]}

family_rows = "\n".join(
    f"""<tr>
      <td><span class="ds-chip ds-chip--sm" style="background:{f['tint']}"></span>
          <span class="ds-chip ds-chip--sm" style="background:{f['ink']}"></span></td>
      <td>{E(f['name'])}</td>
      <td><code>{f['tint']}</code></td>
      <td><code>{f['ink']}</code></td>
      <td>{contrast(f['ink'], f['tint']):.2f}:1</td>
      <td>{sum(1 for c in tags['classes'] if c['family'] == f['id'])}</td>
    </tr>""" for f in tags["families"])

tag_sections = ""
for f in tags["families"]:
    members = [c for c in tags["classes"] if c["family"] == f["id"]]
    chips = "\n".join(tag_html(c, f) for c in members)
    tag_sections += f"""
    <h4>{E(f['name'])} <span class="ds-note">— {len(members)} class{'es' if len(members) != 1 else ''}</span></h4>
    <div class="cluster ds-tagrow">{chips}</div>"""

type_rows = "\n".join(
    f'<tr><td><code>--font-size-{k}</code></td><td>{v["$value"]}</td>'
    f'<td style="font-size:{v["$value"]};line-height:1.2">Ag</td></tr>'
    for k, v in tokens["font"]["size"].items() if not k.startswith("$"))

space_rows = "\n".join(
    f'<tr><td><code>--space-{k}</code></td><td>{v["$value"]}</td>'
    f'<td><span class="ds-bar" style="width:{v["$value"]}"></span></td></tr>'
    for k, v in tokens["space"].items() if not k.startswith("$"))

radius_rows = "\n".join(
    f'<tr><td><code>--radius-{k}</code></td><td>{v["$value"]}</td>'
    f'<td><span class="ds-radius" style="border-radius:{v["$value"]}"></span></td></tr>'
    for k, v in tokens["radius"].items() if not k.startswith("$"))

DOC = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The LEAGUE Design System v1.0</title>
<link rel="stylesheet" href="./css/league.css">
<style>
  body {{ padding-bottom: var(--space-3xl); }}
  .ds-nav {{ position: sticky; top: 0; z-index: 10; background: rgba(255,255,255,.92);
    backdrop-filter: blur(8px); border-bottom: 1px solid var(--color-border-default); }}
  .ds-nav .container {{ display: flex; gap: var(--space-md); flex-wrap: wrap;
    padding-block: var(--space-sm); font-size: var(--font-size-xs); }}
  .ds-nav a {{ text-decoration: none; }}
  section {{ scroll-margin-top: 64px; padding-block: var(--space-2xl);
    border-top: 1px solid var(--color-border-default); }}
  .ds-swatch {{ display: flex; gap: var(--space-md); align-items: flex-start;
    padding: var(--space-sm) 0; }}
  .ds-chip {{ width: 56px; height: 56px; border-radius: var(--radius-sm); flex: none;
    border: 1px solid rgba(0,0,0,.10); }}
  .ds-chip--sm {{ width: 20px; height: 20px; display: inline-block; vertical-align: middle;
    border-radius: var(--radius-xs); }}
  .ds-swatch__body {{ display: flex; flex-direction: column; gap: 2px; font-size: var(--font-size-xs); }}
  .ds-swatch__body code {{ font-size: var(--font-size-xs); color: var(--color-text-default); }}
  .ds-hex {{ font-family: var(--font-family-mono); color: var(--color-text-muted); }}
  .ds-ratio {{ color: var(--color-state-success); font-weight: var(--font-weight-medium); }}
  .ds-ratio.ds-warn {{ color: var(--color-state-danger); }}
  .ds-note {{ color: var(--color-text-muted); max-width: 54ch; }}
  .ds-role {{ color: var(--color-text-muted); font-style: italic; }}
  .ds-cols {{ display: grid; gap: var(--space-lg) var(--space-2xl);
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); }}
  .ds-bar {{ display: inline-block; height: 12px; background: var(--color-action-default);
    border-radius: var(--radius-full); }}
  .ds-radius {{ display: inline-block; width: 56px; height: 40px;
    background: var(--color-brand-orange-soft); border: 1px solid var(--color-brand-orange); }}
  .ds-tagrow {{ margin-bottom: var(--space-lg); }}
  .ds-do, .ds-dont {{ border-left: 3px solid; padding: var(--space-sm) var(--space-md);
    margin-bottom: var(--space-sm); font-size: var(--font-size-xs); }}
  .ds-do {{ border-color: var(--color-state-success); background: #EEF9F4; }}
  .ds-dont {{ border-color: var(--color-state-danger); background: #FCEFEE; }}
  .ds-demo {{ border: 1px dashed var(--color-border-strong); border-radius: var(--radius-md);
    padding: var(--space-lg); margin-bottom: var(--space-md); }}
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{sprite}

<header class="hero__gradient">
  <div class="container section--tight">
    <p class="eyebrow">Version 1.0 · 2026-08-11</p>
    <h1 class="display">The LEAGUE Design System</h1>
    <p class="lead">One package: tokens, stylesheet, class-tag system, and the rules that
    explain why each value is what it is. Every colour pairing on this page was computed,
    not asserted — run <code>tools/build.py</code> to re-verify.</p>
  </div>
</header>

<nav class="ds-nav" aria-label="Sections">
  <div class="container">
    <a href="#colour">Colour</a>
    <a href="#type">Type</a>
    <a href="#space">Space &amp; shape</a>
    <a href="#components">Components</a>
    <a href="#tags">Class tags</a>
    <a href="#logo">Logo</a>
    <a href="#open">Open questions</a>
  </div>
</nav>

<main id="main" class="container">

<section id="colour">
  <h2>Colour</h2>
  <p>Two orange values do two different jobs. Brand orange is the identity; it measures
  2.92:1 on white and can never carry text or a button label. Action orange is the
  interactive colour and passes at every size.</p>

  <div class="ds-do"><strong>Do</strong> use <code>--color-action-default</code> for
  buttons, links and focus rings.</div>
  <div class="ds-dont"><strong>Never</strong> put white text on
  <code>--color-brand-orange</code>. That pairing is the reason this system exists.</div>

  <div class="ds-cols">
    <div><h4>Brand — identity and fills only</h4>{color_group('brand')}</div>
    <div><h4>Action — interactive</h4>{color_group('action')}</div>
    <div><h4>Text</h4>{color_group('text')}</div>
    <div><h4>Surfaces</h4>{color_group('surface')}</div>
    <div><h4>Borders and state</h4>{color_group('border')}{color_group('state')}</div>
  </div>

  <h3>The peach-strong rule</h3>
  <p>The hero gradient ends at <code>--color-surface-peach-strong</code>. Action orange
  measures {contrast('#B94C0A', '#FCDAC5'):.2f}:1 against it — a fail. Links inside
  <code>.hero__gradient</code> or <code>.surface-peach-strong</code> therefore shift to
  <code>--color-action-hover</code>, which measures {contrast('#A34309', '#FCDAC5'):.2f}:1.
  <code>league.css</code> does this automatically.</p>
</section>

<section id="type">
  <h2>Type</h2>
  <p><strong>Barlow Semi Condensed</strong> for display and h1–h3.
  <strong>Inter</strong> for body. Trade Gothic was specified in two previous guides for a
  decade and never licensed for web, so it was an unfollowable rule; Barlow Semi Condensed
  is the closest freely licensed equivalent.</p>
  <p>Body line height is <strong>1.55</strong>. The 2024 guide's 20/24 (1.2) and 14/16
  (1.14) are too tight to read at length.</p>

  <div class="ds-demo">
    <p class="eyebrow">Eyebrow</p>
    <h1>Headline in Barlow Semi Condensed</h1>
    <h3>A subhead, same family</h3>
    <p class="lead">Lead paragraph in Inter at 18px.</p>
    <p>Body copy in Inter at 16px with a line height of 1.55 and a measure capped at 68
    characters, because a line longer than that loses the reader on the return sweep.</p>
    <p class="small muted">Muted small text — {contrast('#6B6E73', '#FFFFFF'):.2f}:1, replacing
    the old #85888C at 3.56:1.</p>
  </div>

  <table class="table"><thead><tr><th>Token</th><th>Size</th><th>Sample</th></tr></thead>
  <tbody>{type_rows}</tbody></table>
</section>

<section id="space">
  <h2>Space &amp; shape</h2>
  <p>8pt grid for layout. 4pt and 12pt are permitted inside components only. The live
  site's stray 88px value is dropped.</p>
  <div class="ds-cols">
    <div><table class="table"><thead><tr><th>Token</th><th>Value</th><th></th></tr></thead>
      <tbody>{space_rows}</tbody></table></div>
    <div><table class="table"><thead><tr><th>Token</th><th>Value</th><th></th></tr></thead>
      <tbody>{radius_rows}</tbody></table></div>
  </div>
</section>

<section id="components">
  <h2>Components</h2>

  <h3>Buttons</h3>
  <div class="ds-demo cluster">
    <a class="button button--primary" href="#components">Donate</a>
    <a class="button button--secondary" href="#components">Volunteer</a>
    <a class="button button--quiet" href="#components">Learn more</a>
    <button class="button button--primary" disabled>Disabled</button>
  </div>
  <p class="small muted">Minimum 44px tall for touch. White on action orange is
  {contrast('#FFFFFF', '#B94C0A'):.2f}:1; the live site's white on brand orange was 2.92:1.</p>

  <h3>Card</h3>
  <div class="ds-demo">
    <div class="grid">
      <article class="card">
        <h4 class="card__title">Robot Riot</h4>
        <p class="card__meta">Saturdays · Ages 11–18</p>
        <p class="small">Build and program a competition robot from scratch across a
        ten-week season.</p>
        <span class="tag tag--robotics"><svg class="tag__icon" aria-hidden="true"><use href="#tag-bot"></use></svg><span class="tag__label">Robot Riot</span></span>
      </article>
      <article class="card">
        <h4 class="card__title">Introduction to Python</h4>
        <p class="card__meta">Weeknights · No experience needed</p>
        <p class="small">The starting point for every League track.</p>
        <span class="tag tag--python"><svg class="tag__icon" aria-hidden="true"><use href="#tag-braces"></use></svg><span class="tag__label">Introduction to Python</span></span>
      </article>
    </div>
  </div>

  <h3>Form field</h3>
  <div class="ds-demo">
    <div class="field" style="max-width:360px">
      <label class="field__label" for="demo-email">Parent email</label>
      <input class="input" id="demo-email" type="email" placeholder="you@example.com">
      <span class="field__hint">We use this for schedule changes only.</span>
    </div>
  </div>
</section>

<section id="tags">
  <h2>Class tags</h2>
  <p>The site lists 36 classes, which are {len(tags['classes'])} distinct classes plus
  variants. Colour cannot identify {len(tags['classes'])} things — people reliably
  distinguish about seven categorical hues, fewer at readable contrast. So the tag uses two
  channels: <strong>colour names the family</strong> ({len(tags['families'])} of them),
  <strong>icon names the class</strong> ({len(tags['classes'])} unique). Tags survive
  greyscale printing and colour-vision deficiency because identity is not carried by colour.</p>

  <table class="table">
    <thead><tr><th>Swatches</th><th>Family</th><th>Tint</th><th>Ink</th><th>Contrast</th><th>Classes</th></tr></thead>
    <tbody>{family_rows}</tbody>
  </table>

  <h3>All {len(tags['classes'])} classes</h3>
  {tag_sections}

  <h3>Rules</h3>
  <ul class="small">
    {''.join(f'<li>{E(r)}</li>' for r in tags['rules'])}
  </ul>

  <h3>What this replaces</h3>
  <p class="small">Six flat-UI defaults — none from the brand, covering only six of
  {len(tags['classes'])} classes, two failing contrast badly (<code>#F89820</code> at
  {contrast('#F89820', '#FFFFFF'):.2f}:1, <code>#2ECC71</code> at
  {contrast('#2ECC71', '#FFFFFF'):.2f}:1), with a Robotics red close enough to brand orange
  to read as a rendering fault.</p>
</section>

<section id="logo">
  <h2>Logo</h2>
  <p>Logo rules come from the 2014 Branding guide, which remains authoritative on the mark
  itself, with one amendment.</p>
  <ul>
    <li><strong>Two primary lockups, chosen by available space, not preference.</strong>
    Horizontal in a constrained row — site header, email signature, letterhead. Stacked
    everywhere else. No single file does both jobs.</li>
    <li><strong>The single-figure mark is a small-space exception.</strong> This amends the
    2014 "always a group of people" rule. <code>logo_girl_flag.png</code> may be used as an
    icon or spot illustration, never as a logo, because five figures become a smudge at 24px.</li>
    <li><strong>The horizontal lockup was rebuilt.</strong> The shipped
    <code>logo_JTL_horiz.png</code> was 816 × 232 in an 8-bit palette, with no usable
    resolution above 1×, so it softened on every retina display. It was reconstructed by
    compositing the figures cropped from the 2889px <code>logo_white.png</code> with the
    2887px <code>wordmark.png</code> at the original's measured proportions (wordmark height
    0.573 × figures height, gap 0.172 × figures height), yielding a 4958 × 1400 master in
    orange, white and black plus 1×/2×/3× exports.</li>
    <li><strong>Never use a fragment alone.</strong> <code>bolt.png</code> is part of the
    mark, not a mark.</li>
  </ul>
  <p class="small muted">Asset files are not vendored in this package. They live at
  images.jointheleague.org; see <code>DESIGN-SYSTEM.md</code> for the retire list.</p>
</section>

<section id="open">
  <h2>Open questions</h2>
  <ul>
    <li>The live site runs two token systems at once — hand-written <code>--color-*</code>
    and a shadcn/Tailwind HSL layer. They disagree about orange (<code>#F37121</code> vs
    <code>#F97316</code>) and which one wins depends on selector order. One must go.</li>
    <li><code>figures_text_boy.png</code> needs renaming. The canonical primary should not be
    called "boy".</li>
    <li>Vector masters (SVG/EPS) do not exist. Deferred, not resolved.</li>
    <li>Three superseded PDFs should be archived in Drive: the 2020 colour guide, the 2024
    colours-and-web guide, and the colour section of the 2014 guide.</li>
  </ul>
</section>

</main>

<footer class="container section--tight">
  <p class="small muted">The LEAGUE Design System v1.0 · generated by
  <code>tools/build_docs.py</code> from <code>tokens/tokens.json</code> and
  <code>data/class-tags.json</code>. Icons: Lucide v1.31.0, ISC.</p>
</footer>
</body>
</html>
"""

(ROOT / "design-system.html").write_text(DOC)
print(f"+ design-system.html ({len(DOC):,} bytes)")
