# Crop Trust brand rules

Rules for the name and logo of the Global Crop Diversity Trust (Crop Trust) on a maniva report. They summarise two documents the Crop Trust science team shared with partners for the reporting season in December 2026, the "Guidelines for Usage of Name and Logo by Partners" (July 2023) and its Annex 3, "Corporate identity. Design guidelines for print and web". The guidelines themselves are not stored here. Ask the Crop Trust focal point of the project for the current copy.

Read this file before you put a Crop Trust logo on a report. `logos/registry.json` points here through `brand_guide`.

## When the logo may appear

The Crop Trust controls how, where and by whom its name and logo are used.

- **Work under a contract with the Crop Trust**, such as BOLD. The contract governs the use of the name and logo, and no separate authorisation is needed within its terms. This is the usual case for a maniva report.
- **Anything beyond the contract**, or work with no contract. The partner needs a written authorisation from the Crop Trust, requested with the form in Annex 1 of the guidelines. An authorisation lasts two years at most, unless the Crop Trust sets another period, and the Crop Trust may withdraw it at any time.
- **Never** for self-promotion, commercial gain or advertising, and never in a way that implies the Crop Trust endorses a product, service or the partner's work. An authorisation cannot be passed on to another organisation.

An agent puts the Crop Trust logo only on a report of work the Crop Trust funds or leads. When the user has not said that a contract covers the work, ask before adding the logo.

## Which file to use

| Variant | Use |
|---|---|
| `crop-trust` | Horizontal, in colour. The default in a row of partner logos on a light background |
| `crop-trust-vertical` | Vertical, in colour, name below the mark. Covers and bands with room for a stacked mark |
| `crop-trust-white` | Horizontal, white. Dark backgrounds and the colours of the palette below |

The guidelines allow the logo in its vertical or horizontal form, with or without the name "Crop Trust", as provided, and no other version. The mark without the name and a white vertical logo are not in this library yet. They are listed under files to request in `logos/README.md`.

## Do not

- Rotate, tilt, stretch or change the shape of the logo.
- Recolour it. The logo appears in its full colours or in white, never in one other colour such as all orange or all blue.
- Rearrange its parts, such as moving the name under the horizontal mark or setting "CROP TRUST" on one line beside a small mark.

## On photos and colour

| Background | Logo |
|---|---|
| White, ivory or a light photo | `crop-trust` or `crop-trust-vertical`, in colour |
| Dark photo | `crop-trust-white`, or the colour logo inside a white box |
| Blue, dark green, green, yellow or red of the palette | `crop-trust-white` |
| Busy photo with strong contrast, such as a wheat field under a bright sky | Neither. Move the logo to a plain area or put the colour logo in a white box |

Never put the white logo on a light photo or the colour logo on a dark photo.

## Palette

The colours of the Crop Trust identity, as the design guidelines give them. They describe the brand and are not a maniva theme. Use them only when the authors ask for a Crop Trust look, and say that the theme follows the Crop Trust guidelines.

| Colour | Hex | RGB | CMYK |
|---|---|---|---|
| Dark blue | `#2F6FB3` | 47, 111, 179 | 83, 52, 3, 0 |
| Dark green | `#18543E` | 24, 84, 62 | 87, 40, 75, 42 |
| Brighter green | `#7CA566` | 124, 165, 102 | 58, 18, 71, 2 |
| Yellow | `#F59D24` | 245, 157, 36 | 0, 45, 90, 0 |
| Red | `#DA4F37` | 218, 79, 55 | 10, 80, 80, 0 |
| Ivory, secondary | `#EEEDEB` | 238, 237, 235 | 8, 6, 8, 0 |
| Black | `#000000` | 0, 0, 0 | 0, 0, 0, 100 |

The fills inside the supplied logo files differ slightly from these values, for instance blue `#3E6FBB` in the logo against `#2F6FB3` in the palette. Keep the logo files as supplied and never recolour them to match the table.

## Acknowledging the funding

Work that Norway funds through the Crop Trust is acknowledged with this wording, which the team uses.

> by the Kingdom of Norway through the Global Crop Diversity Trust under BOLD project (contract number)

The Crop Trust holds several contracts, so the number depends on the work. Take it from the authors or the trial metadata. Never invent it. Leave it empty and tell the user when it is missing. Add the `norway` logo only when the authors list Norway as a funder of the work.

## Checklist for an agent

1. Confirm the Crop Trust funds or leads the work and that a contract, or a written authorisation, covers the use.
2. Pick the variant by layout and background with the tables above.
3. Leave the logo as supplied, with the renderer's fixed box around it.
4. Write the acknowledgement with the contract number from the authors.
5. Look at the cover and the logo row in the rendered PDF before delivery.
