---
name: Portofolio Muhammad Rafiq Amin
description: Warm paper, dashed hairlines, and one living painting of a riverside village; serif for the big lines, Mona Sans for the rest.
colors:
  paper: "#fdfcf8"
  white: "#ffffff"
  stone: "#f1f0ea"
  ink: "#1d1c19"
  ink-2: "#63615a"
  dash: "#dfdcd1"
  line: "#e9e6dd"
  blue: "#1d4fd7"
  blue-dark: "#163fb0"
  night: "#232220"
  live: "#0d7440"
  live-dot: "#1fa35a"
typography:
  display:
    fontFamily: "Source Serif Display, Iowan Old Style, Georgia, serif"
    fontSize: "clamp(2.6rem, 6vw, 4.6rem)"
    fontWeight: 400
    lineHeight: 1.03
    letterSpacing: "-0.024em"
  headline:
    fontFamily: "Mona Sans, system-ui, Segoe UI, Roboto, Arial, sans-serif"
    fontSize: "clamp(1.85rem, 3.2vw, 2.6rem)"
    fontWeight: 450
    lineHeight: 1.12
    letterSpacing: "-0.022em"
  body:
    fontFamily: "Mona Sans, system-ui, Segoe UI, Roboto, Arial, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  pill: "999px"
  shot: "14px"
  sheet: "16px"
spacing:
  wrap: "1200px"
  gutter: "clamp(16px, 4vw, 40px)"
  pad: "clamp(20px, 3vw, 36px)"
---

# Design System: Portofolio Muhammad Rafiq Amin

Redesigned 2026-12-02. The owner pinned https://www.telli.com as the reference, which replaces the
"changelog produk" world of September 2026. The earlier "lembar gambar teknik" world stays retired too.

## Idea

The page is a sheet of warm paper ruled with dashed hairlines, and the only scene on it is a photograph
of the owner's own work: Rafiq on a river bank with a laptop, a stilt house holding the server rack, and across
the river the kinds of businesses the software serves (madrasah, hotel, restaurant, shop). The owner chose this scene on 2026-12-02 ("kampung usaha tepi
sungai") after asking that the hero describe him instead of copying the reference.

## Rules

- **One photograph, two times of day.** Owner's decision, 2026-12-02: realistic, not painted. AI-generated with
  Canva, sharpened and mapped by `tools/hero.py` (provenance in `img/hero/sumber.json`). Wide and portrait
  versions, always shown at full width so nothing is cropped at the sides.
- **Day and night are the light and dark themes.** `data-tema` on `<html>`. Order to night: sunset behind the
  mountain, dark, moonrise, then lamps one by one. Page colors change outward from the sun or moon.
- **Text contrast:** at least 4.5:1 on every page in both themes, measured on real pixels.
- **Dashed lines carry structure.** `.frame` draws the left and right edge, sections are separated by a
  dashed top border. No boxes around groups.
- **Serif only for big lines:** hero, page titles, the server band, the closing line, the wordmark.
- **Blue means action.** Green appears only on the "Bisa dibuka" status.
- **No label above a heading.** The heading carries itself.
- **Every picture is a real screen with sample data.** Provenance sits in the `.json` next to each file.
- **Footer stays minimal** (owner, 2026-09-16): copyright plus four icons, then the faint wordmark.

## Motion

- Hero: words rise one by one, the scene comes out of a blur, then water, clouds, stars, lamps, and server
  lights keep moving. Water never moves over the house or the bank.
- Scroll: `data-rv` marks what appears. Without JavaScript everything is visible from the start.
- Work tabs turn every 6 seconds and stop for good once the visitor touches them.
- Page changes use cross-document view transitions.
- `prefers-reduced-motion` switches all of it off.

## Copy

Indonesian, short and plain, "saya". Everyday words first, technical names only where a reader would
check them. No em dash, no "bukan X melainkan Y", few three-item lists.
