# UploadCard Component

A clean, minimalist file upload card component following the Japanese-Swiss design system.

## Overview

The `UploadCard` component provides a bilingual (English/Chinese) file upload interface with drag-and-drop support, sharp geometric styling, and clear visual feedback.

## Design Specifications

### Component Structure

```
UploadCard (Card)
├── Header (Top section)
│   ├── Left: Labels (label group)
│   │   ├── "SOURCE DOCUMENTS" (IBM Plex Mono 10px #999999)
│   │   ├── "原典文献" (Sora 24px #000000)
│   │   └── "Original Ancient Texts • 原书" (Sora 14px, color varies)
│   └── Right: File Count
│       └── "0 FILES" (IBM Plex Mono 10px #999999)
├── Drop Zone (Drag-drop area)
│   ├── Background: #FAFAFA
│   ├── Border: 2px dashed #E5E5E5
│   ├── Height: 180px
│   ├── Icon: 32px (#999999)
│   ├── Main text: Sora 14px #000000
│   └── Hint: IBM Plex Mono 11px #999999
└── Footer (Attribution)
    └── "Powered by 引典团队" or "Version 2.0 • 2024"
```

### Styling

- **Card background**: `#FFFFFF`
- **Card border**: `1px solid #E5E5E5`
- **Border radius**: `0px` (sharp corners)
- **Padding**: `24px`
- **Gap between sections**: `16px`

### States

1. **Default**: Dashed gray border, light background
2. **Hover**: Slightly darker background (#F5F5F5)
3. **Active (drag over)**: Border changes to accent color
4. **Files added**: Success state with green border

## Usage

### Basic Example

```python
from ui.components.upload_card import UploadCard

# Create a source documents card
source_card = UploadCard(
    card_type="source",
    title_en="SOURCE DOCUMENTS",
    title_cn="原典文献",
    subtitle="Original Ancient Texts • 原书",
    accent_color="#DC2626",
    footer_text="Powered by 引典团队",
    footer_icon="✨"
)

# Connect signals
source_card.files_added.connect(handle_files)
source_card.file_count_changed.connect(handle_count)
```

### Target Library Card

```python
# Create a reference library card
target_card = UploadCard(
    card_type="target",
    title_en="REFERENCE LIBRARY",
    title_cn="古籍典藏",
    subtitle="Classical Text Collection • 文库",
    accent_color="#3B82F6",
    footer_text="Version 2.0 • 2024",
    footer_icon="📚"
)
```

## Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `card_type` | `str` | `"source"` | Card type identifier ("source" or "target") |
| `title_en` | `str` | `"SOURCE DOCUMENTS"` | English label (IBM Plex Mono 10px) |
| `title_cn` | `str` | `"原典文献"` | Chinese title (Sora 24px) |
| `subtitle` | `str` | `"Original Ancient Texts • 原书"` | Bilingual subtitle (Sora 14px) |
| `accent_color` | `str` | `"#DC2626"` | Accent color for subtitle and active state |
| `footer_text` | `str` | `"Powered by 引典团队"` | Footer attribution text |
| `footer_icon` | `str` | `"✨"` | Footer icon (emoji or symbol) |

## Signals

### `files_added(list)`
Emitted when files are added via drag-drop or file dialog.

**Parameters:**
- `list`: List of file paths (strings)

**Example:**
```python
def handle_files(files: list):
    for file_path in files:
        print(f"Added: {file_path}")

card.files_added.connect(handle_files)
```

### `file_count_changed(int)`
Emitted when the file count updates.

**Parameters:**
- `int`: New file count

**Example:**
```python
def handle_count(count: int):
    print(f"Total files: {count}")

card.file_count_changed.connect(handle_count)
```

## Methods

### `get_files() -> list`
Returns a copy of the current file list.

```python
files = card.get_files()
print(f"Current files: {files}")
```

### `get_file_count() -> int`
Returns the number of files.

```python
count = card.get_file_count()
print(f"File count: {count}")
```

### `clear_files()`
Clears all files and resets the UI.

```python
card.clear_files()
```

## Interaction

### Drag and Drop
1. User drags PDF files over the card
2. Drop zone highlights with accent color
3. User drops files
4. Files are added and signals emitted
5. UI updates to show success state

### Click to Upload
1. User clicks the drop zone
2. File dialog opens
3. User selects PDF files
4. Files are added and signals emitted
5. UI updates to show success state

## Accessibility

- **Keyboard navigation**: Drop zone responds to click, can be focused
- **ARIA labels**: Labels provide context in both English and Chinese
- **Color contrast**: Text colors meet WCAG AA standards
  - Primary text: `#000000` on `#FFFFFF` (21:1 ratio)
  - Muted text: `#999999` on `#FFFFFF` (2.85:1 ratio - for secondary info)
- **Visual feedback**: Clear hover and active states
- **Error handling**: Only accepts PDF files, invalid files are filtered

## Performance Considerations

- **Minimal re-renders**: Only updates on actual state changes
- **Efficient event handling**: Drag events are properly filtered at entry
- **Memory management**: File list stores references, not file contents
- **Deduplication**: Prevents adding the same file twice

## File Validation

The component automatically:
- Filters for `.pdf` extensions
- Validates file existence with `os.path.isfile()`
- Prevents duplicate additions
- Handles invalid drops gracefully

## Testing

Run the demo to see the component in action:

```bash
python test_upload_card.py
```

This shows both source and target cards side by side with different accent colors.

## Design System Compliance

This component follows the Japanese-Swiss design system:

- **Typography**: Dual font system (Sora for UI, IBM Plex Mono for data/labels)
- **Spacing**: 4px/8px/16px/24px rhythm
- **Colors**: Neutral palette with selective accent colors
- **Geometry**: Sharp corners (0px radius), clean borders
- **Layout**: Grid-based with consistent padding

## Browser/Platform Support

- **PyQt6**: 6.0+
- **Python**: 3.8+
- **Platforms**: macOS, Windows, Linux

## Related Components

- `FileDropZone`: Lower-level drop zone with file list
- `NavigationRail`: Sidebar navigation component
- `ProgressWidget`: Processing progress indicator

## Version History

- **v2.0** (2024-02-05): Refactored to match Japanese-Swiss design spec
- **v1.0** (2024-02-02): Initial bilingual upload card

## File Location

```
/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/components/upload_card.py
```
