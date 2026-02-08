# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**引典 (YinDian)** is a PyQt6 desktop application for matching citations in ancient Chinese texts. It processes PDF documents through a pipeline: PDF extraction → OCR → text indexing → citation matching → report generation.

## Commands

### Run the application
```bash
./venv/bin/python3 main.py
```

### Run tests
```bash
# Full suite
./venv/bin/python3 -m pytest tests/

# Single test file
./venv/bin/python3 -m pytest tests/test_matcher.py

# Integration test (requires test PDFs in tests/test_data/)
./venv/bin/python3 -m pytest tests/integration/test_complete_pipeline.py

# UI tests (requires display)
./venv/bin/python3 -m pytest tests/ui/

# With coverage
./venv/bin/python3 -m pytest --cov=core --cov=models tests/
```

### Build macOS app
```bash
./venv/bin/python3 scripts/build_app.py
```

### Quick verification (no GUI)
```bash
./venv/bin/python3 -c "from core.pipeline import ProcessingPipeline; print('OK')"
```

## Architecture

### Processing Pipeline (`core/pipeline.py`)

The core pipeline runs in a background `QThread` (`ProcessingThread` in `ui/main_window.py`) and has four stages:

1. **Extract** (`run_extract`): PDF pages → images via PyMuPDF
2. **OCR** (`run_ocr`): Images → text via PaddleOCR (parallel multiprocessing)
3. **Index** (`run_index`): Build Whoosh full-text + SimHash similarity indexes
4. **Match** (`run_match`): Multi-strategy citation matching (sliding window + SimHash + Whoosh)

Pipeline resets all document statuses to `PENDING` at start to prevent silent skips when cache directories are empty but DB shows `COMPLETED`.

### UI Architecture (macOS Native Design)

```
ui/
├── main_window.py              # Main window (integrates all views)
├── design/
│   ├── tokens.py               # Design constants (colors, spacing, fonts)
│   ├── theme.py                # QSS stylesheet generator
│   └── icons.py                # SVG icon system (Lucide-style)
├── views/
│   ├── home_view.py            # Home page (upload cards + action buttons)
│   └── history_view.py         # History table (past projects)
├── widgets/
│   ├── upload_card.py          # 380px drag-and-drop card
│   ├── progress_panel.py       # 4-stage progress display
│   ├── nav_rail.py             # 72px dark navigation rail
│   └── action_button.py        # Primary/secondary buttons
└── dialogs/
    └── settings_dialog.py      # Settings (OCR engine, thresholds, etc.)
```

**Design System**:
- **Tokens**: All design constants in `ui/design/tokens.py` (colors, spacing, radius, fonts)
- **Theme**: Global QSS in `ui/design/theme.py`, applied via `QApplication.setStyleSheet()`
- **Icons**: Inline SVG icons in `ui/design/icons.py` (36 Lucide-style icons)
- **Strings**: UI text centralized in `ui/strings.py`

**Layout Specs**:
- Window: 1280×800 default, 1024×768 minimum
- Nav rail: 72px fixed width, dark (#1C1C1E)
- Upload cards: 380px fixed width, 20px radius
- Content padding: 48px
- 4px grid system for spacing

### Data Layer

- **SQLite** via `models/project.py::ProjectManager` — projects, documents, match results
- **Document types**: `SOURCE` (original text) and `TARGET` (corpus to search against)
- **Settings**: JSON file at `~/.yindian_settings.json`

### Report Generation (`export/`)

Supports HTML (Jinja2), Excel (openpyxl), Word (python-docx). HTML is default.

## Critical Gotchas

### Circular import: `core/__init__.py`
`ProcessingPipeline` and `BatchProcessor` must be imported directly:
```python
# CORRECT
from core.pipeline import ProcessingPipeline
# WRONG — causes circular import
from core import ProcessingPipeline
```

### PaddleOCR 3.x image size limit
Images >4000px fail OCR silently. Both `core/ocr_engine.py` and `core/parallel_ocr.py` pre-scale to MAX_SIDE=2800px. If modifying OCR logic, **update both files**.

### OCR cache versioning
`OCR_CACHE_VERSION` in `core/ocr_engine.py` must be incremented when OCR processing logic changes. Old caches auto-invalidate on version mismatch or when average confidence < 0.3. After OCR changes, clear stale caches and verify output directories are non-empty.

### Window sizing
Window size is 1280×800 default, with minimum 1024×768. Centering uses `screen.availableGeometry()` offset to avoid Dock/menu bar overlap.

### Global QSS vs inline styles
`Theme.get_stylesheet()` in `ui/design/theme.py` sets app-wide QSS. Components with inline `setStyleSheet()` override globals. When adding component styles, check the theme for conflicting selectors.

### PaddlePaddle startup
`PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True` is set in `main.py` to skip network checks (~2s savings).

### SVG icons require hex colors
In `ui/widgets/nav_rail.py`, SVG icons use `QSvgRenderer` which **does not support `rgba()` color format**. Always use hex colors (e.g., `#FFFFFF`, `#9A9A9E`) when modifying SVG icon colors.

### Preprocess settings flow
Image preprocessing settings (denoise, binarize, deskew) flow through:
`settings_dialog.py` → `main_window.py` (ProcessingThread) → `pipeline.py` → `ocr_engine.py`

When modifying preprocessing, ensure all four files pass the settings correctly.

### Archived UI files
Old UI implementations (apple, ink, v2, v1) have been moved to `archive/old_ui/`. The current unified UI is in `ui/main_window.py` and related modules.

## Verification After Changes

After modifying core or UI code, verify:
1. App launches: `./venv/bin/python3 main.py`
2. OCR produces results (non-empty output directories)
3. Matching pipeline returns non-zero matches with test data
4. Window sizing works (not fullscreen, properly centered)

See `docs/CLAUDE.md` for detailed bug history and solutions from past incidents.

## Dependencies

All dependencies are pre-installed in `requirements.txt` including:
- `google-genai` for Gemini OCR engine
- `opencv-python` for image preprocessing
- `weasyprint` for PDF report export

Users should not need to install additional packages manually.
