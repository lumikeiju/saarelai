<!-- @format -->

# Saarelai - Changelog

All notable changes to Saarelai are documented in this file. Component changes remain in each component's own changelog; there is no repository-wide product version.

The format of this changelog is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 2026-12-06

### Added

- Register the [LGBTQ+ Tagging validator](validators/lgbtq-plus/README.md) for independent releases.
- Add an [offline JOSM sandbox](.agents/skills/josm-sandbox/SKILL.md) for testing local components without changing your regular profile.
- Generate [upload-blocked test data](scripts/generate_josm_test_data.py) for every registered preset and validator.
- Check [REUSE licensing metadata](LICENSES.md) on development branch pushes and pull requests to `main`.
- Document [plugin license texts and artwork attribution](LICENSES.md) in the licensing guide.

## 2026-11-14

### Fixed

- Isolate release utility tests from GitHub Actions' pull request ref environment.

## 2026-10-31

### Changed

- Add the main image to the repository README.

## 2026-10-18

### Changed

- Use a narrowly scoped release token with workflow write access when creating or resuming stable draft releases.
- Preserve retired and added paths separately when Git detects a stable-feed file rename.

## 2026-10-17

### Changed

- Queue beta and stable releases together in a FIFO concurrency queue so new runs do not cancel existing pending runs.
- Rename the stable publication action from `promote-stable` to `stable`.
- Derive preset version dates from committed XML instead of requiring a planned publication date for beta creation and stable promotion.
- Remove the four-job parallelism cap from component validation, allowing GitHub Actions to run component jobs up to the account's available runner capacity.
- Require a relevant changelog update after every development change.
