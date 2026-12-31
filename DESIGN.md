# DESIGN - veschin/blog (`Way Too Fancy UI Kit v3.2.0` + Agave)

- **Source of truth:** `assets/css/extended/wtf-design-system.css` (ported 1:1 from `way-to-fancy/docs/contracts/design-system.toml` v3.2.0, zero proprietary assets).
- **Palette (Light Folio on Deep Forest, default):**
  - Ground & code blocks: `#1A2523` (`forest_deep`)
  - Top status bar (`54px` sticky): `#CBC4A8` (`parchment_bar`)
  - Floating folio: `#E8E2CF` (`vellum_folio`, `22px` radius, `0 10px 12px rgba(8,13,12,0.38)`)
  - Recessed Bento nest (TOC, tables, `<details>`, figures, footnotes): `#DDD6BE` (`vellum_nest`, `16px` radius)
  - Elevated / resting tiles: `#F4EFE1` (`parchment_hi`) / `#D4CCB2` (`parchment_mid`)
  - Primary / secondary / light ink: `#1D1613` (`espresso_ink`) / `#544A3D` (`umber_ink`) / `#F5EFE2` (`cream_ink`)
  - Primary accent & seals: `#8D2B37` (`wax_oxblood`) / hover `#A84A43` (`wax_terracotta`)
  - Media/icon bezel: `4px solid #ADA589` (`stone_neutral`); hero contour frame: `7px solid #544A3D` + `3px rgba(12,18,17,0.34)` halo; zero arbitrary borders, zero side-stripe borders, zero `<img>` hover transforms.
- **Typography:** 100% self-hosted MIT **Agave** (`static/fonts/agave-regular.woff2`, `static/fonts/agave-bold.woff2`, full Latin + Cyrillic).
- **Dark mode toggle (`[data-theme="dark"]`):** Harmonized Deep Forest Night (`#111917` ground, `#1D2927` folio, `#253431` nest, `#F5EFE2` ink, `#D67A4B` / `#E09C4A` accents).
