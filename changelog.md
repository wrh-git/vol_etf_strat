# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Added
- **Complete SVIX/VXZ analysis implementation** (`analyze_svix_vxz.py`)
  - Actual position tracking with real share counts and dollar values
  - Dynamic beta-weighted portfolio allocation
  - Drift-triggered rebalancing (10% threshold)
  - 117 actual rebalances over 3.74 years
  - 4-panel visualization dashboard
  - Performance: +8.65% total return, 2.59% CAGR, -17.98% max drawdown
- **Analysis results documentation** (`ANALYSIS_RESULTS.md`)
  - Comprehensive performance breakdown by year
  - Comparison with Gemini analysis claims
  - Critical finding: Gemini numbers don't match actual market data
  - Rolling beta analysis: actual -2.0 vs expected -3.2
  - Theoretical vs actual position tracking comparison
- **Yearly performance analysis** (`yearly_analysis.py`)
  - 2022: -0.88% SVIX, -0.77% VXZ (neutral)
  - 2023: +155.62% SVIX, -43.19% VXZ (massive win)
  - 2024: -32.90% SVIX, -12.29% VXZ (gave back gains)
  - 2025: -2.26% SVIX, +5.13% VXZ (slight loss)
- Strategy documentation (`vol_etf_idea.txt`) from Gemini analysis
- Core dependencies installed: yfinance, pandas, numpy, matplotlib, scipy

### Changed
- Upgraded from theoretical "always at target" returns calculation to actual position tracking
- Revealed 35% performance degradation when accounting for drift and rebalancing reality
- Updated beta target from fixed 3.2:1 to dynamic based on rolling 126-day calculation

### Fixed
- Unicode encoding errors in Windows console output (replaced → with ->)
- yfinance DataFrame column access for multi-level index support
- Drift calculation now properly tracks actual vs target ratio over time

### Changed
- Initial project setup with PSB methodology
- Project specification document
- Architecture documentation
- Security configuration (.gitignore, .env.template)
- Python dependencies (requirements.txt)
- Git repository initialization

## [0.1.0] - 2026-01-01

### Added
- Project initialization
- PSB documentation framework
- Development environment setup

---

## Changelog Guidelines

### Categories
- **Added**: New features
- **Changed**: Changes to existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security-related changes

### Entry Format
```
### Category
- Description of change [Reference: issue #, PR #]
```

### When to Update
- After completing each significant feature
- When fixing bugs
- After major refactoring
- Before releasing new versions
