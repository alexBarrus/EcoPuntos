---
name: EcoPuntos
description: The recycling cooperative's app, set on photographs of the material itself with the work floating on glass.
colors:
  ink-dark-theme: "#F4F6F4"
  ink-light-theme: "#121815"
  muted-dark-theme: "#C4CCC7"
  muted-light-theme: "#3E4843"
  veil-dark: "#060908"
  veil-light: "#EEF2ED"
  glass-dark: "rgb(10 14 12 / 0.56)"
  glass-light: "rgb(250 251 249 / 0.74)"
  danger-dark-theme: "#FF5C52"
  danger-light-theme: "#AA261C"
  success-dark-theme: "#78DCA0"
  success-light-theme: "#186E40"
  material-pet: "#4F8BE8"
  material-paper: "#C99A5B"
  material-glass: "#4FAE6E"
  material-aluminium: "#A3ADB5"
  material-electronics: "#E8693A"
typography:
  display:
    fontFamily: "Antonio, Figtree, sans-serif"
    fontSize: "clamp(6rem, 14vw, 14rem)"
    fontWeight: 300
    lineHeight: 0.88
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Antonio, Figtree, sans-serif"
    fontSize: "3.75rem"
    fontWeight: 300
    lineHeight: 0.88
  title:
    fontFamily: "Antonio, Figtree, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 500
    lineHeight: 1
  body:
    fontFamily: "Figtree, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Figtree, system-ui, sans-serif"
    fontSize: "0.8rem"
    fontWeight: 600
    letterSpacing: "0.12em"
rounded:
  pill: "999px"
  field: "10px"
  panel: "14px"
spacing:
  panel-x: "24px"
  panel-y: "20px"
  gutter: "20px"
components:
  button-primary-dark:
    backgroundColor: "{colors.ink-dark-theme}"
    textColor: "{colors.veil-dark}"
    rounded: "{rounded.pill}"
    padding: "10px 24px"
    height: "46px"
  button-primary-light:
    backgroundColor: "{colors.ink-light-theme}"
    textColor: "{colors.veil-light}"
    rounded: "{rounded.pill}"
    padding: "10px 24px"
    height: "46px"
  button-ghost:
    backgroundColor: "transparent"
    rounded: "{rounded.pill}"
    padding: "10px 24px"
    height: "46px"
  glass-panel-dark:
    backgroundColor: "{colors.glass-dark}"
    rounded: "{rounded.panel}"
  glass-panel-light:
    backgroundColor: "{colors.glass-light}"
    rounded: "{rounded.panel}"
  field:
    rounded: "{rounded.field}"
    padding: "10px 14px"
    height: "46px"
  chip:
    rounded: "{rounded.pill}"
    padding: "6px 16px"
    height: "40px"
---

# Design System: EcoPuntos

## Overview

**Creative North Star: "The Weighed Material"**

Every screen stands on a full-bleed photograph of the material being recycled: a bale of PET bottles, compressed paper, a crate of green bottles, crushed cans, a heap of circuit boards. The photo is a datum, not decoration. It shows the material the screen is about: the citizen's top material on home, the chosen filter on centers, the cooperative's top material on the summary. A directional veil gives the photo legibility, and the work floats above it on translucent glass panels.

The voice is cinematic and quiet. One tall condensed face carries every figure at poster scale. Everything else is a calm workhorse sans. The only interface colour is the ink itself: one solid ink button beside ghost outline buttons, and thin line icons. Material colours appear only as data. The system refuses the white card-grid admin template and anything that reads as a government form.

**Key Characteristics:**
- Full-bleed material photograph under a directional veil, on every screen.
- Glass panels (blur 20px, 1px hairline) as the only containers.
- One solid ink pill button per area, the rest ghost pills.
- Tall condensed display numerals at poster scale for the numbers that matter.
- Light and dark themes swap the veil, glass and ink; the photo stays.

## Colors

A restrained ink-on-photo palette. The material hues are data series, never chrome.

### Primary
- **Photograph Ink** (dark theme `#F4F6F4`, light theme `#121815`): text, the solid button's fill, active navigation underline, focus rings and selected chips. It is the only interface colour.

### Neutral
- **Muted Ink** (dark `#C4CCC7`, light `#3E4843`): secondary text, labels, axis ticks.
- **Veil** (dark `#060908`, light `#EEF2ED`): the gradient over the photograph (top band, bottom-weighted, left-weighted) and the page ground when the photo has not loaded.
- **Glass** (dark `rgb(10 14 12 / 0.56)`, light `rgb(250 251 249 / 0.74)`): panel fill behind a 20px backdrop blur. Hairline borders use ink at 12–16%.
- **Danger / Success** (dark `#FF5C52` / `#78DCA0`, light `#AA261C` / `#186E40`): on validation text and alert icons; danger also marks the sign-out action.

### Data
- **Material hues**: Plástico PET `#4F8BE8`, Papel y cartón `#C99A5B`, Vidrio `#4FAE6E`, Aluminio `#A3ADB5`, Electrónicos `#E8693A`. Used in the composition bar, chart series, map markers and legend dots, always next to the material's name.

### Named Rules
**The Ink-Only Rule.** No accent colour decorates the interface. Selection, primary action and focus are all ink; colour belongs to materials.

**The Photo-Is-Data Rule.** A background photo always names the material it shows (a visible credit line and the screen's copy). Never pick a photo for mood.

## Typography

**Display Font:** Antonio (with Figtree, sans-serif)
**Body Font:** Figtree (with system-ui)

**Character:** A tall, light, condensed display reads like a cinema title card over the photo. Figtree keeps working text friendly and legible on glass.

### Hierarchy
- **Display** (300, up to 14rem, 0.88): the one number a screen is about (points, total kilos).
- **Headline** (300, 3.75–4.5rem, 0.88): screen titles (Centros de acopio, Ranking).
- **Title** (500, 1.5rem, 1): section headings.
- **Body** (400, 16px, 1.55): all working text. Tabular numerals in tables and figures.
- **Label** (600, 0.8rem, 0.12em tracking, uppercase): button text only.

### Named Rules
**The One Number Rule.** Display size is reserved for the single figure a screen exists to show. Supporting stats use display at 2.25–3rem inside glass.

## Layout

The layout is a centred 72rem container with 16–24px gutters. Content starts directly under a 64px transparent header, with no viewport-height spacers. Two-column grids (about 1.5 : 1) put the main figure or work on the left and a glass panel of facts on the right, collapsing to one column below 1024px. Forms split their rows on phones (material on one line, kilos and points on the next). The header gains glass once the page scrolls. Every screen holds its width at 375px.

## Elevation & Depth

There are no drop shadows. Depth comes from layering: photograph, then veil, then glass with backdrop blur, then ink. Panels separate by blur and a 1px hairline (ink at 12–16%), never by shadow.

### Named Rules
**The Three-Layer Rule.** Photo, veil, glass. Nothing sits on glass except ink and data.

## Shapes

Glass panels have softly rounded corners (14px). Fields have gentle corners (10px). Every control a finger presses is a full pill: buttons, chips, the points badge and icon buttons. The composition bar and progress tracks are pills too.

## Components

### Buttons
- **Shape:** full pill (999px), at least 46px tall.
- **Primary:** solid ink fill with veil-coloured label, uppercase 0.8rem at 0.12em tracking. One per area.
- **Ghost:** transparent, 1px ink border at 45%. Hover tints the background with ink at 8%.
- **Press:** scale to 0.97 in 160ms with a strong ease-out. Disabled drops to 40% opacity.

### Chips
- **Style:** pill, glass at 35% with a 12px blur, 1px border.
- **State:** `aria-pressed="true"` floods the chip with ink and veil text.

### Cards / Containers
- **Corner Style:** 14px.
- **Background:** glass for the active theme.
- **Shadow Strategy:** none (see Elevation & Depth).
- **Border:** 1px ink hairline.
- **Internal Padding:** 20–28px.

### Inputs / Fields
- **Style:** 10px radius, glass at 50%, 1px ink border at 22%, 16px text so phones do not zoom.
- **Focus:** the border goes to 70% ink, a 3px ink ring at 15% appears, and the glass firms to 75%.
- **Error:** the border turns to the danger colour and an inline message sits under the field.

### Navigation
- Transparent over the photo. Muted links turn ink on hover. The active link is ink with a 2px underline and `aria-current="page"`. On phones a glass menu drops below the header.

### Material photograph (signature)
- A fixed layer behind the page with `object-fit: cover`. Changing material crossfades a new photo in over 700ms on the ease-out curve, instantly under reduced motion. The credit line updates with the material and author.

## Do's and Don'ts

### Do:
- **Do** set every screen on a material photograph and name that material on screen.
- **Do** keep one solid ink button per area and make the rest ghost pills.
- **Do** show material names next to every material colour dot.
- **Do** keep the veil strong enough that body text on glass passes 4.5:1, including on bright photos.

### Don't:
- **Don't** add drop shadows, gradients as decoration, or a coloured accent for the interface.
- **Don't** split content into rows of identical cards; use one glass list or table.
- **Don't** pin content to the bottom of the viewport with height spacers; start content under the header.
- **Don't** use uppercase tracked text outside buttons.
