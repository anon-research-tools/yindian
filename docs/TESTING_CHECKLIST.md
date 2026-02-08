# Testing Checklist - 引典 v2.0

## Overview
This checklist covers all testing requirements for the modernized 引典 application. Complete each item and document any issues discovered.

---

## 1. Functional Testing

### 1.1 File Upload
- [ ] **Drag & Drop Upload**
  - [ ] Single PDF file drag & drop works
  - [ ] Multiple PDF files drag & drop works
  - [ ] Drag over shows visual feedback
  - [ ] Invalid files rejected with error message
  - [ ] Non-PDF files rejected (try .txt, .docx, .jpg)

- [ ] **Click Upload**
  - [ ] Click to select file dialog opens
  - [ ] Single file selection works
  - [ ] Multiple file selection works
  - [ ] File dialog filters show PDF only

- [ ] **Batch Operations**
  - [ ] 10+ files can be uploaded at once
  - [ ] File list displays all uploaded files
  - [ ] Duplicate files handled correctly
  - [ ] Very large files (>100MB) handled gracefully

### 1.2 Processing Pipeline
- [ ] **Full Pipeline Execution**
  - [ ] Start processing button triggers pipeline
  - [ ] PDF → Image conversion works
  - [ ] OCR extraction completes
  - [ ] Matching algorithm runs
  - [ ] Report generation succeeds
  - [ ] Processing completes without errors

- [ ] **Progress Tracking**
  - [ ] Progress percentage updates (0-100%)
  - [ ] Stage indicators show current step
  - [ ] Status messages display correctly
  - [ ] Time estimates appear accurate
  - [ ] Console logs show detailed progress

- [ ] **Stop Processing**
  - [ ] Stop button appears during processing
  - [ ] Stop button actually halts processing
  - [ ] Partial results preserved
  - [ ] Can resume processing after stop

- [ ] **Error Recovery**
  - [ ] OCR failures handled gracefully
  - [ ] Corrupted PDF files don't crash app
  - [ ] Memory errors caught and reported
  - [ ] Processing can restart after error

### 1.3 Navigation
- [ ] **Page Switching**
  - [ ] Home navigation works
  - [ ] History navigation works
  - [ ] Settings navigation works
  - [ ] Selected page indicator shows correctly
  - [ ] Page content updates immediately

- [ ] **Navigation State**
  - [ ] Current page highlighted in rail
  - [ ] Navigation persists across operations
  - [ ] Back/forward browser buttons (if applicable)

### 1.4 Project Management
- [ ] **Project Creation**
  - [ ] New project dialog opens
  - [ ] Project name validation works
  - [ ] Empty name rejected
  - [ ] Duplicate names handled
  - [ ] Project created successfully
  - [ ] New project appears in list

- [ ] **Project Deletion**
  - [ ] Delete confirmation dialog appears
  - [ ] Deletion removes project from list
  - [ ] Associated files cleaned up
  - [ ] Cannot delete active project

- [ ] **Project Switching**
  - [ ] Switch between projects works
  - [ ] Project data loads correctly
  - [ ] No data leakage between projects
  - [ ] Active project indicator updates

### 1.5 History View
- [ ] **History Display**
  - [ ] All processed documents shown
  - [ ] Document status displayed correctly
  - [ ] Processing dates shown
  - [ ] Match counts accurate

- [ ] **Report Access**
  - [ ] Open report button appears for completed docs
  - [ ] Click opens report in default viewer
  - [ ] Reports open correctly (HTML/PDF)
  - [ ] Missing reports handled gracefully

### 1.6 Settings
- [ ] **Settings Dialog**
  - [ ] Settings dialog opens
  - [ ] All settings visible and editable
  - [ ] Save button works
  - [ ] Cancel button discards changes
  - [ ] Settings persist after restart

- [ ] **Configuration Options**
  - [ ] DPI setting (150/200/300)
  - [ ] Parallel processing toggle
  - [ ] OCR confidence threshold
  - [ ] Match algorithm parameters
  - [ ] Output directory selection

---

## 2. Visual Testing

### 2.1 Window Dimensions
- [ ] Default window size is 1440×900px
- [ ] Window is resizable
- [ ] Minimum size enforced (1280×800)
- [ ] Window position persists
- [ ] Maximized state works correctly

### 2.2 Layout Precision
- [ ] **Navigation Rail**
  - [ ] Width exactly 64px
  - [ ] Height fills viewport
  - [ ] Background color #FAFAFA
  - [ ] No scrollbars visible

- [ ] **Logo**
  - [ ] Size exactly 32×32px
  - [ ] Red background #DC2626
  - [ ] White text color
  - [ ] Centered in rail
  - [ ] Top margin 24px

- [ ] **Upload Cards**
  - [ ] Gap between cards is 48px
  - [ ] Card padding 32px
  - [ ] Card border 1px solid #E5E5E5
  - [ ] Border radius is 0px (sharp corners)
  - [ ] No shadows or effects

### 2.3 Typography
- [ ] **Font Loading**
  - [ ] Sora font loads for UI text
  - [ ] IBM Plex Mono loads for code/data
  - [ ] Fallback to system fonts works
  - [ ] No FOUT (flash of unstyled text)

- [ ] **Font Sizes**
  - [ ] Headings: 24px/20px
  - [ ] Body: 14px/13px
  - [ ] Small: 12px
  - [ ] Console: 13px monospace

- [ ] **Font Weights**
  - [ ] Headers: 600 (semibold)
  - [ ] Body: 400 (regular)
  - [ ] Labels: 500 (medium)

### 2.4 Color Accuracy
- [ ] **Brand Colors**
  - [ ] Primary red: #DC2626
  - [ ] Primary hover: #B91C1C
  - [ ] Background: #FAFAFA
  - [ ] Card background: #FFFFFF

- [ ] **Status Colors**
  - [ ] Success: #10B981 (green)
  - [ ] Warning: #F59E0B (amber)
  - [ ] Error: #EF4444 (red)
  - [ ] Info: #3B82F6 (blue)

- [ ] **Text Colors**
  - [ ] Primary: #171717
  - [ ] Secondary: #737373
  - [ ] Muted: #A3A3A3
  - [ ] Border: #E5E5E5

### 2.5 UI Components
- [ ] **Buttons**
  - [ ] Primary: red background, white text
  - [ ] Secondary: white background, gray text
  - [ ] Ghost: transparent, gray text
  - [ ] Hover states work
  - [ ] Disabled states grayed out

- [ ] **Status Badges**
  - [ ] Badge colors match status
  - [ ] Badge text readable
  - [ ] Badge size consistent
  - [ ] Badge animation smooth

- [ ] **Progress Bar**
  - [ ] Bar fills from 0 to 100%
  - [ ] Color changes by stage
  - [ ] Smooth animation
  - [ ] Percentage text updates

### 2.6 Hover Effects
- [ ] Navigation items show background on hover
- [ ] Buttons change color on hover
- [ ] Cards have subtle hover effect
- [ ] Links underline on hover
- [ ] Cursor changes appropriately

---

## 3. Resolution Testing

Test the application at different screen resolutions:

### 3.1 1280×800 (Minimum)
- [ ] All content visible without clipping
- [ ] No horizontal scrolling required
- [ ] Layout adjusts appropriately
- [ ] Text remains readable

### 3.2 1440×900 (Target)
- [ ] Optimal layout spacing
- [ ] All elements properly sized
- [ ] Design matches specifications
- [ ] No wasted space

### 3.3 1920×1080 (Full HD)
- [ ] Layout scales appropriately
- [ ] Content centered or fills space well
- [ ] No overly stretched elements
- [ ] Text remains readable

### 3.4 2560×1440 (2K)
- [ ] High DPI rendering crisp
- [ ] Font scaling appropriate
- [ ] Icons remain sharp
- [ ] Layout handles large viewport

---

## 4. Platform Testing

### 4.1 macOS 12+ (Primary)
- [ ] **Appearance**
  - [ ] Native window decorations
  - [ ] Menu bar integration
  - [ ] Dock icon displays
  - [ ] Dark mode compatibility

- [ ] **Functionality**
  - [ ] File dialogs work
  - [ ] Drag & drop works
  - [ ] Keyboard shortcuts work
  - [ ] PDF reports open

- [ ] **Performance**
  - [ ] Smooth animations
  - [ ] Responsive UI
  - [ ] No memory leaks
  - [ ] Battery impact reasonable

### 4.2 Windows 10/11
- [ ] **Appearance**
  - [ ] Native window decorations
  - [ ] Taskbar icon displays
  - [ ] System tray integration
  - [ ] High DPI scaling works

- [ ] **Functionality**
  - [ ] File dialogs work
  - [ ] Drag & drop works
  - [ ] Keyboard shortcuts work
  - [ ] PDF reports open

- [ ] **Performance**
  - [ ] Smooth animations
  - [ ] Responsive UI
  - [ ] No memory leaks
  - [ ] CPU usage reasonable

### 4.3 Linux (Ubuntu/Fedora)
- [ ] **Appearance**
  - [ ] Native window decorations
  - [ ] Desktop integration
  - [ ] Application menu works
  - [ ] Theme compatibility

- [ ] **Functionality**
  - [ ] File dialogs work
  - [ ] Drag & drop works
  - [ ] Keyboard shortcuts work
  - [ ] PDF reports open

- [ ] **Performance**
  - [ ] Smooth animations
  - [ ] Responsive UI
  - [ ] No memory leaks
  - [ ] Resource usage reasonable

---

## 5. Performance Testing

### 5.1 Startup Performance
- [ ] App launches in < 3 seconds
- [ ] Initial window appears quickly
- [ ] No splash screen delays
- [ ] Resources load asynchronously

### 5.2 Runtime Performance
- [ ] Page switching < 100ms
- [ ] UI remains responsive during processing
- [ ] No frame drops in animations
- [ ] Smooth scrolling (60fps)

### 5.3 Memory Usage
- [ ] Idle memory < 150MB
- [ ] Processing memory < 500MB
- [ ] Memory released after processing
- [ ] No memory leaks over time

### 5.4 Processing Performance
- [ ] **Single PDF**
  - [ ] 10-page PDF processes in < 2 min
  - [ ] Progress updates frequently
  - [ ] UI remains responsive

- [ ] **Batch Processing**
  - [ ] 10 PDFs process in < 15 min
  - [ ] Queue system works
  - [ ] Results appear incrementally

### 5.5 Large File Handling
- [ ] 50MB PDF file uploads
- [ ] 100MB PDF file uploads
- [ ] 100+ page PDFs process
- [ ] Memory doesn't spike excessively

---

## 6. Error Handling

### 6.1 File Errors
- [ ] Invalid file format shows error
- [ ] Corrupted PDF shows error
- [ ] Missing file shows error
- [ ] Permission denied shows error
- [ ] Disk full shows error

### 6.2 Processing Errors
- [ ] OCR failure handled gracefully
- [ ] Matching timeout handled
- [ ] Report generation failure handled
- [ ] Partial results preserved
- [ ] Error messages informative

### 6.3 Database Errors
- [ ] Database locked handled
- [ ] Corrupted database detected
- [ ] Migration failures handled
- [ ] Backup/restore works

### 6.4 Network Errors (if applicable)
- [ ] Connection timeout handled
- [ ] API failures handled
- [ ] Retry logic works
- [ ] Offline mode available

### 6.5 User Input Errors
- [ ] Empty fields rejected
- [ ] Invalid characters rejected
- [ ] Duplicate names handled
- [ ] Validation messages clear

---

## 7. Accessibility Testing

### 7.1 Keyboard Navigation
- [ ] Tab key moves focus logically
- [ ] Enter activates focused button
- [ ] Escape closes dialogs
- [ ] Arrow keys navigate lists
- [ ] All controls keyboard accessible

### 7.2 Focus Indicators
- [ ] Focus ring visible on all controls
- [ ] Focus ring color high contrast
- [ ] Focus order logical
- [ ] No focus traps

### 7.3 Screen Reader Compatibility
- [ ] ARIA labels present
- [ ] Role attributes correct
- [ ] State changes announced
- [ ] Error messages announced
- [ ] Progress updates announced

### 7.4 Color Contrast
- [ ] Text meets WCAG AA (4.5:1)
- [ ] Large text meets WCAG AA (3:1)
- [ ] Interactive elements contrast sufficient
- [ ] Status indicators distinguishable
- [ ] No color-only information

### 7.5 Text Scaling
- [ ] 150% zoom readable
- [ ] 200% zoom usable
- [ ] Layout doesn't break
- [ ] No text truncation

---

## 8. Regression Testing

### 8.1 Core Features
- [ ] All v1.0 features still work
- [ ] No functionality removed
- [ ] Settings preserved from v1.0
- [ ] Data migrations successful

### 8.2 Bug Fixes
- [ ] OCR cache invalidation works
- [ ] Large image scaling works
- [ ] Document status resets correctly
- [ ] No circular import errors

### 8.3 Known Issues
- [ ] No reintroduction of fixed bugs
- [ ] New bugs documented in CLAUDE.md
- [ ] Workarounds still functional

---

## 9. User Acceptance Testing

### 9.1 Workflow Testing
- [ ] **Complete Workflow**
  1. Create new project
  2. Upload PDF files
  3. Start processing
  4. Monitor progress
  5. View results
  6. Open report
  7. Verify accuracy

### 9.2 Usability Testing
- [ ] First-time users can complete tasks
- [ ] Instructions clear and helpful
- [ ] Error messages actionable
- [ ] No confusing UI elements
- [ ] Visual hierarchy clear

### 9.3 Documentation Testing
- [ ] README accurate
- [ ] Installation steps work
- [ ] Configuration documented
- [ ] Troubleshooting helpful
- [ ] Examples functional

---

## 10. Pre-Release Checklist

### 10.1 Code Quality
- [ ] No console errors
- [ ] No console warnings
- [ ] Code passes linting
- [ ] Code formatted consistently
- [ ] Comments and docstrings present

### 10.2 Documentation
- [ ] README.md complete
- [ ] CHANGELOG.md updated
- [ ] CLAUDE.md updated
- [ ] API documentation current
- [ ] User guide available

### 10.3 Build & Deployment
- [ ] Production build succeeds
- [ ] All assets included
- [ ] Dependencies correct
- [ ] Version numbers updated
- [ ] Release notes prepared

### 10.4 Final Checks
- [ ] All tests passing
- [ ] No critical bugs
- [ ] Performance acceptable
- [ ] Security review complete
- [ ] Legal requirements met

---

## Testing Notes

### Issue Tracking Template

**Issue ID:** [Auto-increment]
**Date Found:** [YYYY-MM-DD]
**Tester:** [Name]
**Severity:** [Critical/High/Medium/Low]
**Category:** [Functional/Visual/Performance/etc.]

**Description:**
[Detailed description of the issue]

**Steps to Reproduce:**
1. Step 1
2. Step 2
3. Step 3

**Expected Behavior:**
[What should happen]

**Actual Behavior:**
[What actually happens]

**Environment:**
- OS: [macOS 12.6 / Windows 11 / Ubuntu 22.04]
- Resolution: [1440×900]
- Python: [3.9.7]
- PaddleOCR: [3.x]

**Screenshots/Logs:**
[Attach if applicable]

**Status:** [Open/In Progress/Resolved/Closed]

---

## Sign-Off

**Tested By:** ________________________
**Date:** ________________________
**Build Version:** ________________________
**Status:** [ ] Approved for Release [ ] Requires Fixes

**Notes:**
