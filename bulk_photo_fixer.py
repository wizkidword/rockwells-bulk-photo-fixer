"""Bulk Photo Fixer & Renamer

GUI utility to batch resize images and save them with a normalized name pattern.
Output images are saved as PNG files in the selected folder while originals remain untouched.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
except Exception:  # pragma: no cover - allows non-GUI test/runtime environments
    tk = None
    filedialog = None
    messagebox = None

from PIL import Image

SUPPORTED_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
DEFAULT_TARGET_WIDTH = 1920
DEFAULT_PREFIX = "Photo"


@dataclass
class ProcessingConfig:
    folder: Path
    target_width: int
    keep_aspect_ratio: bool
    prefix: str


def list_image_files(folder: Path) -> list[Path]:
    """Return supported image files in deterministic order (non-recursive)."""
    return sorted(
        [
            p
            for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ],
        key=lambda p: p.name.lower(),
    )


def validate_target_width(value: str) -> int:
    """Validate and convert width from user input."""
    stripped = value.strip()
    if not stripped:
        raise ValueError("Target width is required.")
    width = int(stripped)
    if width <= 0:
        raise ValueError("Target width must be greater than 0.")
    return width


def sanitize_prefix(value: str) -> str:
    """Normalize prefix and remove characters invalid on common filesystems."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("File prefix is required.")

    invalid_chars = '<>:"/\\|?*'
    for ch in invalid_chars:
        cleaned = cleaned.replace(ch, "_")

    cleaned = "_".join(cleaned.split())
    if not cleaned:
        raise ValueError("File prefix is invalid after sanitization.")
    return cleaned


def counter_padding(total_items: int) -> int:
    """Use 3 digits by default, 4 digits for larger sets (keeps intended behavior)."""
    return 4 if total_items > 10 else 3


def resize_image(img: Image.Image, target_width: int, keep_aspect_ratio: bool) -> Image.Image:
    """Resize image using high quality resampling."""
    if keep_aspect_ratio:
        scale = target_width / img.width
        target_height = max(1, int(round(img.height * scale)))
        new_size = (target_width, target_height)
    else:
        new_size = (target_width, target_width)

    return img.resize(new_size, Image.Resampling.LANCZOS)


def process_images(config: ProcessingConfig) -> dict:
    """Process all images in folder and return a summary."""
    files = list_image_files(config.folder)
    if not files:
        return {"processed": 0, "failed": 0, "errors": []}

    pad = counter_padding(len(files))
    errors: list[str] = []
    processed = 0

    for i, input_path in enumerate(files, start=1):
        output_name = f"{config.prefix}_{i:0{pad}d}.png"
        output_path = config.folder / output_name

        try:
            with Image.open(input_path) as img:
                resized = resize_image(img, config.target_width, config.keep_aspect_ratio)
                resized.save(output_path, format="PNG")
            processed += 1
            print(f"✅ Saved: {input_path.name} -> {output_name}")
        except Exception as exc:  # pragma: no cover - kept broad for runtime robustness
            err = f"❌ Failed {input_path.name}: {exc}"
            errors.append(err)
            print(err)

    return {"processed": processed, "failed": len(errors), "errors": errors}


class BulkPhotoFixer:
    def __init__(self) -> None:
        if tk is None:
            raise RuntimeError(
                "Tkinter is not available in this Python environment. "
                "Install Python with Tk support to run the GUI."
            )

        self.root = tk.Tk()
        self.root.title("🖼️ Bulk Photo Fixer & Renamer")
        self.root.geometry("650x420")

        self.selected_folder: Path | None = None

        self.target_width_var = tk.StringVar(value=str(DEFAULT_TARGET_WIDTH))
        self.prefix_var = tk.StringVar(value=DEFAULT_PREFIX)
        self.aspect_var = tk.BooleanVar(value=True)

        self._build_ui()

    def _build_ui(self) -> None:
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        info_label = tk.Label(
            main_frame,
            text="✨ Select a folder of images. They will be resized and renamed automatically.",
            fg="#333",
            wraplength=580,
            justify="left",
        )
        info_label.pack(anchor="w", pady=(0, 15))

        config_frame = tk.LabelFrame(main_frame, text="⚙️ Resize Settings", padx=10, pady=10)
        config_frame.pack(fill="x", pady=(0, 15))

        tk.Label(config_frame, text="Target Width (px):").grid(row=0, column=0, sticky="w")
        tk.Entry(config_frame, textvariable=self.target_width_var, width=10).grid(
            row=0, column=1, padx=8, sticky="w"
        )
        tk.Checkbutton(
            config_frame, text="Keep Aspect Ratio", variable=self.aspect_var
        ).grid(row=0, column=2, padx=8, sticky="w")

        rename_frame = tk.LabelFrame(main_frame, text="📝 Naming Pattern", padx=10, pady=10)
        rename_frame.pack(fill="x", pady=(0, 15))
        tk.Label(rename_frame, text="Prefix:").grid(row=0, column=0, sticky="w")
        tk.Entry(rename_frame, textvariable=self.prefix_var, width=24).grid(
            row=0, column=1, padx=8, sticky="w"
        )

        self.folder_label = tk.Label(main_frame, text="No folder selected", fg="#555")
        self.folder_label.pack(anchor="w", pady=(0, 15))

        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(anchor="w", pady=8)

        tk.Button(btn_frame, text="📂 Select Folder", command=self.select_folder).pack(
            side="left", padx=(0, 8)
        )
        tk.Button(btn_frame, text="↻ Reset Settings", command=self.reset_settings).pack(
            side="left", padx=(0, 8)
        )
        tk.Button(btn_frame, text="🚀 Process & Save All", command=self.process_folder).pack(
            side="left"
        )

    def select_folder(self) -> None:
        folder_path = filedialog.askdirectory(title="Select Folder containing images")
        if not folder_path:
            return

        self.selected_folder = Path(folder_path)
        image_count = len(list_image_files(self.selected_folder))
        self.folder_label.config(text=f"Selected: {self.selected_folder}")
        messagebox.showinfo(
            "Folder Selected",
            f"Selected: {self.selected_folder}\nFound {image_count} image(s) to process.",
        )

    def reset_settings(self) -> None:
        self.target_width_var.set(str(DEFAULT_TARGET_WIDTH))
        self.aspect_var.set(True)
        self.prefix_var.set(DEFAULT_PREFIX)
        messagebox.showinfo("Reset", "Settings reset to defaults.")

    def process_folder(self) -> None:
        if not self.selected_folder:
            messagebox.showwarning("Missing Folder", "Please select a folder first!")
            return

        try:
            width = validate_target_width(self.target_width_var.get())
            prefix = sanitize_prefix(self.prefix_var.get())
        except ValueError as exc:
            messagebox.showerror("Invalid Settings", str(exc))
            return

        config = ProcessingConfig(
            folder=self.selected_folder,
            target_width=width,
            keep_aspect_ratio=self.aspect_var.get(),
            prefix=prefix,
        )

        summary = process_images(config)
        if summary["processed"] == 0 and summary["failed"] == 0:
            messagebox.showwarning("No Images", "No image files found in the selected folder.")
            return

        if summary["failed"]:
            messagebox.showwarning(
                "Completed with Errors",
                f"Processed: {summary['processed']}\nFailed: {summary['failed']}\n"
                "Check console output for details.",
            )
        else:
            messagebox.showinfo(
                "Complete", f"All done. Processed {summary['processed']} image(s)."
            )

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    app = BulkPhotoFixer()
    app.run()
