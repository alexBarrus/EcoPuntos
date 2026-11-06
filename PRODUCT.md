# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Three roles, weighted equally (confirmed by the user):

- **Ciudadano**: a resident who brings separated recyclables to a collection center, then checks points, CO₂ avoided, nearby centers and rewards, mostly from a phone.
- **Encargado de centro**: staff at a collection center who weighs each material and registers deliveries one after another during the day; speed and certainty about who is credited matter.
- **Administración**: cooperative staff who read totals across all centers and manage centers, materials, rewards and users.

The app is also demonstrated in a class presentation (projector, a teacher evaluating it), so it must read clearly at a distance.

## Product Purpose

EcoPuntos is the system of a municipal recycling cooperative (a fictional organization for a database course project). It records every delivery of recyclable material by weight and type, turns it into points, and lets citizens redeem points for local rewards. Success: citizens know where to take each material and come back; centers keep an orderly record; the cooperative can measure what it collects. Aligned with UN Sustainable Development Goals 11, 12 and 13.

## Positioning

Every kilo is weighed per material at a real center and becomes points with an exchange value; the product is the ledger of that weighing, not a generic loyalty program.

## Operating Context

- Deliveries happen at the center's scale; the encargado types citizen email, center, material and kilos.
- Materials: Plástico PET, Papel y cartón, Vidrio, Aluminio, Electrónicos, each with points per kg and CO₂ avoided per kg.
- Citizens browse centers on a map filtered by material.
- Built as a Flask web app (Python) with Jinja templates; data is currently mock data in memory, to be replaced by MariaDB 11.8+.

## Capabilities and Constraints

- Screens: login, citizen home, centers map, rewards, ranking, history (Mi historial), register delivery, cooperative summary.
- Roles and permissions per screen; transactions on delivery and redemption.
- Must keep a light and dark theme with a toggle (user requirement).
- Interface language: Spanish.
- Libraries loaded from CDN: Tailwind (layout), Chart.js, Leaflet with OpenStreetMap tiles.

## Brand Commitments

- Name: EcoPuntos.
- Must not feel like a government procedure or bureaucratic form.
- Must not look like a generic admin template.

## Evidence on Hand

All data is synthetic demonstration data (users, centers, deliveries, rewards). No real partners, sponsors, statistics or testimonials exist; none may be invented.

## Product Principles

1. The weighing is the truth: kilos per material drive every number shown.
2. Each role sees its own job first: citizen their impact, encargado the delivery, administration the totals.
3. Confirm before crediting: always show who receives the points and how many.
4. Plain Spanish, no paperwork tone.

## Accessibility & Inclusion

Readable on a projector and on a phone outdoors: strong contrast and generous type sizes. Keyboard focus visible; reduced motion respected.
