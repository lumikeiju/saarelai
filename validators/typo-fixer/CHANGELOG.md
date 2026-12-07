# Changelog

All notable changes to the Typo Fixer validator are documented here.

## 1.2_2026-12-06

- Fix `seperate` on sidewalk and cycleway tags without creating a stray key.
- Preserve conflicting healthcare tags and flag them for review.

## 1.2_2026-10-11

### Changed

- Use the lower-kebab-case source and stable filename `typo-fixer.validator.mapcss`.

### Fixed

- Corrected the typo-value regex rule so JOSM loads the validator and matches `seperate` exactly.
