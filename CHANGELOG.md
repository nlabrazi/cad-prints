# Changelog

All notable changes to **CAD Prints** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-11

### Added

- Initial repository structure with MIT license, documentation, and `.gitignore` for generated CAD exports.
- Add `odyssey-g9-support/support.py`: three-piece non-rotating adjustable desk stabilizer for the Samsung Odyssey G9 OLED (`140–172 mm` height range, support-free 45° M24×4 trapezoidal PLA threads with `0.30 mm` clearance and `0.35 mm` slide clearance printed and verified on a Bambu Lab A1, double-flat anti-rotation guide, `16 mm` padded cradle channel, single-plate layout, and ~20 min `thread_test` calibration print).

### Fixed

- Reduce `base_pillar` top pilot nose from `THREAD_MAJOR_R` (`Ø 24 mm`) to chamfered `THREAD_MINOR_R` (`Ø 21.4 mm`) with automated assembly-path radius check so `adjust_collar` (`Ø 22.0 mm` bore) threads smoothly from the top, and extend M24×4 threads up to `120 mm` for full-travel cradle guidance.
