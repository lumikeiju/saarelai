# Typo Fixer

A JOSM validator for common tag spelling errors.

- **Fix:** Correct `seperate` on `sidewalk` and `cycleway` (including `:left`, `:right`, and `:both`). Rename `healthcare:specialty` to `healthcare:speciality` if the destination is absent.
- **Review:** Check `seperate` on other keys or compare both healthcare keys if present.

Source: [`typo-fixer.validator.mapcss`](typo-fixer.validator.mapcss).

Licensed under CC0 1.0 Universal; see [LICENSE](LICENSE). Follow the shared [Saarelai contribution and release policies](../../CONTRIBUTING.md).
