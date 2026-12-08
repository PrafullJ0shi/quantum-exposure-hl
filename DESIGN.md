# Design

Written before the site, the README or any chart. Everything in this repository follows it.

## Idea

The site is a short technical report, set like a NASA technical memorandum with Tufte's habits: one column of text, numbers in the text where they are discussed, small tables instead of cards, charts that carry data and nothing else. A reader should be able to print it and lose nothing.

The question it answers is narrow: **how much money on Hyperliquid sits behind a public key that a future quantum computer could attack, and what is the plan to fix that.** It does not forecast prices, rank wallets or tell anyone to move funds.

Left out on purpose: kicker lines, taglines, hero art, card grids, counters that animate, badges on the page, gradients, glows, shadows, emoji, dark-mode toggles, stock photos.

## Hero

A plain hero. The project name, set large, and nothing else: no subtitle, no kicker, no buttons. The first paragraph under it states the finding in words.

## Colour

One accent. Everything else is ink on paper.

| Token | Value | Use |
|---|---|---|
| `paper` | `#F6F3EC` | page |
| `paper-2` | `#ECE7DB` | table header band, code blocks |
| `ink` | `#1B1A17` | text, chart strokes |
| `muted` | `#5A564C` | captions, axis labels, secondary text |
| `rule` | `#CFC8B8` | hairlines |
| `accent` | `#0B5C73` | the one thing that matters on a chart or diagram: the exposed share, the focal node, links |

Contrast: ink on paper 15.6:1, muted on paper 6.4:1, accent on paper 6.9:1. The accent is used for one or two elements per chart. Tiers are told apart by label and position, never by extra hues. Every figure reads in greyscale.

## Type

Two families, vendored as woff2 under `docs/fonts/` (SIL Open Font License). Not Inter, Roboto or Space Grotesk.

| Role | Family | Size |
|---|---|---|
| Hero | Source Serif 4, 600 | clamp 44 to 88 px, line height 1 |
| Section heading | Source Serif 4, 600 | 28 px |
| Body | Source Serif 4, 400 | 18 px, line height 1.6, measure 66ch |
| Italic notes | Source Serif 4 italic | 16 px |
| Numbers, tables, code, axis labels, addresses | IBM Plex Mono 400/600, tabular figures | 13 to 15 px |

Scale in px: 13, 15, 16, 18, 28, 44 to 88. Spacing in px: 8, 16, 24, 32, 48, 64. Radius 0 on tables and charts, 2 on inputs.

## Layout

- One text column of 66ch inside a 960 px frame. Charts and tables may use the full frame.
- Sections are numbered in mono: `1`, `2`, ... Headings are sentences that state the point.
- A sticky top rule is not used. The table of contents is a plain list under the hero paragraph.
- Under 640 px: one column, tables scroll sideways inside their own wrapper, charts are drawn at a fixed width and scroll inside an `overflow-x: auto` box.

## Charts

All charts are inline SVG built by `scripts/build_site.py` from `data/results.json`, so a number on the page cannot differ from the data file.

- Horizontal bars, labels left, values right, a zero baseline, no gridlines except the baseline, no 3D, no legend when direct labels fit.
- The accent carries one idea per chart: exposure. A signature on record is the accent at full strength, exposure by inference is the same accent at 40%. Everything else is ink at 18% or 45%.
- Every chart has a title that states the result, a caption that states the source file, and an `aria-label` with the same numbers in words.
- Missing data is drawn as missing, never as zero.

## Diagrams

Follow the diagram-design rules (editorial HTML/SVG, strict layout):

- At most nine nodes and twelve arrows per diagram, at most two accent elements, 4 px grid, right-angle connectors only, arrow labels on an opaque mask rect with a gap from the stroke, arrows drawn before boxes, no shadows, radius at most 6, legends as a bottom strip.
- Tokens come from this file, not the skill's default palette: paper, ink, muted, rule, accent as above; labels in Plex Mono, node names in Source Serif 4 semibold. That keeps the two-font limit.
- Three diagrams: how a public key becomes public (steps), the control paths on Hyperliquid (architecture), the roadmap (timeline with an honest time axis).
- Each SVG is self-contained, has `role="img"`, `<title>` first and a one-sentence `<desc>`, and sits in a local `overflow-x: auto` wrapper with `min-width` equal to its width.

## README

Order: one banner, three to five flat badges, three plain sentences, the headline table, how to run it, limits, sources. No second image. The banner is the project name in Source Serif outlines on paper, with one short accent rule, same system as the site.

## Voice

Plain and short. Numbers carry units and a date. A claim says where it comes from. No "passionate", no "leveraging", no em dashes, no alarm words. It says what a quantum computer could do in the future, what exists today (nothing that can do it), and what nobody knows yet. Not financial advice.

## Accessibility

Every image has alt text, every chart has a text equivalent, links name their target, focus rings are visible (2 px accent outline), colour is never the only carrier of meaning, motion is none.
