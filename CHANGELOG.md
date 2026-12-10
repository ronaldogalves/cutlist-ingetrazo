# Changelog

## Unreleased

- Tested with IngeTrazo 0.6.5.1.

## 0.2.8 — 2026-12-08

- **A board painted only on its group or component is found**: a door
  laminated on both faces and banded on every edge, with its plywood
  painted on the component itself, showed "(no material)". When no
  face shows a board, the part's own paint is used, if it is a board.

## 0.2.7 — 2026-12-07

- **Laminate painted on a board's face is counted** (D-020): each face
  painted with a covering is listed in that covering's section, at the
  board's size plus the covering's oversize, and laid out on its
  sheets — as laminate drawn on its own already was. Nothing is added
  to the model. Clicking the piece shows its board.
- **Odd thickness**: a board modelled without its painted laminate
  (18 mm plywood with 0.8 mm laminate) is no longer flagged.
- **Materials…** lists the materials of the whole model, whatever is
  selected or left out by tag, and those already set up for it.
- **Cutting diagrams**: every sheet can be scrolled to; before, the last
  ones showed only after resizing the window.

## 0.2.6 — 2026-11-30

- German interface, including cutting plans, labels and export dialogs,
  following IngeTrazo's language setting. Translated by Johannes
  Börnsen (#5, #6).
- Tested with IngeTrazo 0.6.4.2.

## 0.2.5 — 2026-11-26

- **Laminate and edge band drawn as pieces of their own** (D-019): when
  boards are stacked and glued, then laminated or banded as one, draw
  the laminate or band over the stack as a 2D surface (or a solid up to
  2 mm thick) and paint it with that material. Laminate is listed in a
  section of its own, at the thickness set on the material, and laid
  out on its sheets; a band adds its length to the bands to buy. The
  boards underneath keep their size. Painted on the boards *and* drawn
  over them is flagged *laminate twice*.
- A laminate's thickness is shown as set on its material: 0.8 mm no
  longer reads as 1 mm.
- **The Cut List logo on the tray tab**, in the theme's colours.
- Tested with IngeTrazo 0.6.3.2.

## 0.2.4 — 2026-11-25

- **The parts table follows the grain** (#4): a part whose grain is set
  along its width in Part settings lists that side under Length, its
  edges and oversize turned with it, marked "grain ↔". The table now
  reads like the cutting diagrams and the grain-first supplier
  exports, which already follow it.

## 0.2.3 — 2026-11-23

- **The side tray can narrow again** (#3): the Cut List panel's eight
  buttons sat in one row and kept the whole side tray, every tab of it,
  about 1000 px wide. They wrap onto more rows now; the panel needs
  about 220 px.
- **Sizes are typed in inches in an imperial model** (the follow-up to
  #1): kerf, trim, oversize, thicknesses, band width, sheet and leftover
  sizes, the Settings spinners. They take what a woodworker writes —
  `3/4`, `1 1/2`, `1-1/2`, `23 9/16"`, `8'`, `4' 1/2"` — and show
  fractions back. Each box says its unit, "(mm)" or "(in)". A unit typed
  by hand always wins, in any model: `18mm`, `3/4"`.
- Tested with IngeTrazo 0.6.3.2.

## 0.2.2 — 2026-11-11

- **Inch models get inches** on the cutting diagrams, the printed plan and
  the labels: they used to say millimetres whatever the model's unit
  (#1). They follow the cut list: the model's unit, or the one set in
  Settings. Long sizes such as `15 3/4" × 27 9/16"` stack under the
  part's letter when they don't fit on one line.
- The totals page's Sheets column is wider: "2× 2750 × 1840" no longer
  loses its count.
- Tested with IngeTrazo 0.6.1.

## 0.2.1 — 2026-11-03

- **Support Cut List…** in the menu, and a quiet link at the bottom of
  the panel: PIX (key and QR code) and GitHub Sponsors (D-005). Opened
  only when you ask; no network access.

## 0.2.0 — 2026-11-03

Edge bands to buy, labels for every piece, and the cuts in order on
paper. Tested with IngeTrazo 0.6.0 on Windows.

**Edge bands** (D-017).

- An **Edge bands to buy** table below the cut list: each band's width,
  banded edges, metres to buy and rolls; clicking a band highlights its
  parts; a band with no width says its thickness check is off.
- A band's **oversize per edge** (the overhang trimmed after gluing) and
  **waste %** are added to the total; both start at 0.
- A band can have a **width** and a **room to finish it** (2 mm by
  default): a part too thick for its band is flagged "band too narrow" —
  a 22 mm band fits up to 20 mm.
- "Cut the board shorter by the band thickness" now works, per band: the
  saw gets the smaller size, the list keeps the finished one and shows
  "cut −0.9 / −0.9".
- Exports can add a file with the edge bands to buy; the printed plan's
  totals page lists them.

**Labels** (D-018)

- **Labels…** in the panel and the diagrams: a sticker for every piece,
  on Pimaco/Avery sheets (A4 or Letter) or a custom sheet, starting at
  any label of a sheet already used. Each says the letter, name, size
  (and cut size), material and thickness, model and custom fields, "3 of
  4", and — from the diagrams — the sheet it is cut from, with a small
  drawing of the banded edges and the grain.

**Diagrams**

- **The cuts in order** under each sheet, on screen and on paper: "Trim
  10 (4 edges) · 1 Rip 645 · 2 Crosscut 1982 · …" — each number is where
  to set the fence, from the edge of the piece being cut. A test saws
  every printed sequence to prove it can be cut in that order.
- **Two-way highlight**: a part under the mouse on the diagram lights up
  in the model; parts selected in the model light up on the diagram.
- The diagrams on screen follow the printing options: totals page,
  cut positions, cuts in order, text size.

## 0.1.0 — 2026-10-21

**Cutting diagrams** (M2–M3).

- **Diagrams…** lays every board out on its sheets: guillotine cuts as a
  panel or table saw makes them (2, 3 or 4 stages), blade kerf, trim on
  four or two edges, grain kept, first cuts lengthwise, crosswise or the
  better of both, several sheet sizes, leftovers from the shop used
  first. On Cozinha 03 it needs the same sheets as OpenCutList.
- The sheets answer the mouse: a part shows the cuts that free it with
  their fence distances; a cut shows its stage, fence and length.
- Right-click a part to switch its grain, allow rotation, change its
  settings or leave it out; the layout is redone for the same parts.
- The printed plan (PDF, or SVG pages): a page per sheet with letters and
  sizes, the parts table, identical sheets once "×3", "Page n of N" on
  every page, Large or Compact text, an optional totals page.
- Layouts can be saved in the model and reopened exactly as they were,
  with what changed since.
- Part letters A, B… AA in the cut list and on the diagrams.
- Materials: sheet sizes in a table, sizes for some thicknesses only,
  size templates applied to several materials at once, oversize per
  board. Parts: their own oversize; the list shows "cut +20 / +5", the
  saw gets the cut size, exports choose finished or cut size.
- A part not as thick as its board comes is flagged.
- Save windows open in the model's folder, the last one used, or
  Documents — never IngeTrazo's program folder.

## 0.0.1 — pre-release, 2026-10-20

The first public version: the **cut list and its exports**. Cutting
diagrams come later (M2–M3). For woodworkers who order pre-cut boards,
the supplier makes the cutting plan, so this is already the whole job.

Tested with IngeTrazo 0.5.9 on Windows.

- **Cut List tab**: the parts of the selection or the whole model,
  grouped by board and thickness, identical parts merged by measurement.
  Unnamed groups show as "Group #n", and keep that number.
- **Needs a look**: parts that are not rectangular, several boards merged
  into one group, parts with no material, finishes not set up yet, and
  parts not as thick as their board comes (when the board's thicknesses
  are set up). Nothing is dropped silently.
- **Materials** with roles: board, laminate/veneer, edge band, appearance
  only, ignore. Read face by face and edge by edge from how the model is
  painted. Set up once in your library, or for one model only.
- **Part settings**: grain, may rotate, exclude, note, face 1, and custom
  fields such as client or room. Each change is one undo step.
- **Exports** through named profiles: CSV/TXT with every option suppliers
  differ on (separator, encoding, line endings, quotes, header, rounding,
  decimal comma), Excel `.xlsx`, or the clipboard. One file per board or
  per custom field, boards left out per export, live preview, and safe
  file names.
- **Profiles that ship**: Simple CSV, **CorteCloud** (paste from Excel)
  and **Leo Madeiras** (web import). Both supplier layouts were accepted
  by the supplier's site, edge bands included. Import several profiles
  at once, export one to share it.
- English, Português (Brasil) and Español.

Known limitations: see the README.
