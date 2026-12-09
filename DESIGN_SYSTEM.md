# Doodle Design System

Doodle uses the **Botanical Print Studio** visual direction: warm paper surfaces, crisp ink typography, and soft pastel accents that let black-and-white coloring sheets take center stage.

## Color Palette

| Token | Hex | Role |
|---|---|---|
| `--paper` | `#FAF7F2` | Warm off-white page background |
| `--paper-alt` | `#F2ECE3` | Subtle warm callout & hover surface |
| `--white` | `#FFFFFF` | Coloring sheet preview frames & cards |
| `--ink` | `#1B332B` | Primary headings, borders, and body text |
| `--ink-muted` | `#495F57` | Secondary descriptions & metadata |
| `--sea-green` | `#1F5B49` | Primary buttons and active links (WCAG AA compliant with white text) |
| `--mint` | `#D7EFE3` | Soft mint collection tint & drop-shadow accent |
| `--blush` | `#F2D3D8` | Muted pink hero backdrop & collection tint |
| `--aquamarine` | `#BCE8DF` | Soft aquamarine collection tint & badge accent |

## Typography

- **Display headings:** `Newsreader` (editorial serif with warm ink presence), falling back to `Georgia, serif`.
- **Body & UI controls:** `Nunito Sans` (clear, friendly international sans-serif), falling back to `system-ui, sans-serif`.

## Layout & Accessibility Rules

- Responsive grid down to `360px` mobile screens with zero horizontal overflow.
- Minimum `44px` tap targets on all buttons, form inputs, and navigation links.
- Visible `:focus-visible` outlines (`3px solid #9E3B2B`) for keyboard navigation.
- Respects `prefers-reduced-motion: reduce`.
