# Seattle City Light Pole

A JOSM validator for Seattle City Light pole imports.

- **Fix:** Convert `STREETLIGHT=YES`, `ASSET_ID`, and numeric `HEIGHT` in feet to `highway=street_lamp`, `ref`, and `height` in metres when the destination key is absent.
- **Review:** Check existing destination values and invalid heights manually.

Source: [`seattle-city-light-pole.validator.mapcss`](seattle-city-light-pole.validator.mapcss).

Licensed under CC0 1.0 Universal; see [LICENSE](LICENSE). Follow the shared [Saarelai contribution and release policies](../../CONTRIBUTING.md).
