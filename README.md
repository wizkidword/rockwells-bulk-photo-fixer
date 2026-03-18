# bulk_photo_fixer (audited)

Audited and improved version of the original `bulk_photo_fixer.py`.

## What it does
- Lets you pick a folder of images (`.png`, `.jpg`, `.jpeg`, `.bmp`, `.webp`)
- Resizes each image to a target width
- Optionally keeps aspect ratio (or creates square output)
- Saves renamed PNG files in the same folder: `PREFIX_001.png`, etc.

Original images are not deleted.

## Run
```bash
python3 bulk_photo_fixer.py
```

## Validation
```bash
python3 -m py_compile bulk_photo_fixer.py
pytest -q
```

## Notes
- Counter format follows original intent:
  - 3 digits by default (`001`)
  - 4 digits if more than 10 images (`0001`)
- Output extension is always `.png` to match prior behavior.
