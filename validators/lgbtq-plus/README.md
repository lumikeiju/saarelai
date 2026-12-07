# LGBTQ+ Tagging

A JOSM validator for legacy tags covered by the approved [LGBTQ+ tagging revision](https://wiki.openstreetmap.org/wiki/Proposal:Lgbtq%3D*_Revision#Tagging).

- **Fix:** If the destination is absent, rename `lgbtq:bi` → `lgbtq:bisexual`, `lgbtq:trans` → `lgbtq:transgender`, or `lgbtq:non_binary` → `non_binary`. Values stay unchanged.
- **Review:** Compare values if both keys exist. For `lgbtq:women` and `lgbtq:men`, use the proposal’s conversion table to choose `female` or `male` and assess the overall rating separately.

Rerun validation after editing a flagged object before applying a fix.

Source: [`lgbtq-plus.validator.mapcss`](lgbtq-plus.validator.mapcss). Add it under **Data Validator → Tag Checker Rules**.

Licensed under CC0 1.0 Universal; see [LICENSE](LICENSE). Follow the shared [Saarelai contribution and release policies](../../CONTRIBUTING.md).
