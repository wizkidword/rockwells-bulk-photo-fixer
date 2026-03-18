# AUDIT_NOTES

## Key bugs found in original script
1. `tk` namespace was used but never imported (`import tkinter as tk` missing).
2. Invalid widget/container setup (`self.root.canvas()` does not exist).
3. `LabelFrame(..., padding=10)` used Tkinter-incompatible argument (`padding` is for ttk).
4. Counter format controls were broken/miswired (radiobutton variable pointed to `self.root`).
5. Critical processing bug: width was read from prefix entry (`int(self.prefix_entry.get())`) causing crashes.
6. Folder picker created a second `Tk()` root window unnecessarily.
7. No input validation for width/prefix.
8. No deterministic file ordering (processing order depended on filesystem).
9. Error handling existed but completion dialog always implied full success.

## Improvements applied
- Rebuilt UI with valid Tkinter widgets and state variables.
- Added strict setting validation (`validate_target_width`, `sanitize_prefix`).
- Extracted processing logic into testable functions:
  - `list_image_files`
  - `resize_image`
  - `process_images`
- Added deterministic alphabetical processing order.
- Kept intended output naming and behavior while improving robustness.
- Added detailed summary handling (success vs partial failure vs no files).
- Added unit tests for core logic and end-to-end processing behavior.

## Behavior preserved
- GUI-based folder selection workflow.
- Resize all supported images in selected folder.
- Output PNG files named with prefix + counter.
- Originals are left in place.
