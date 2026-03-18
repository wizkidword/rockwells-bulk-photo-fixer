from pathlib import Path
import sys

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bulk_photo_fixer import (
    ProcessingConfig,
    counter_padding,
    process_images,
    sanitize_prefix,
    validate_target_width,
)


def make_image(path: Path, size=(400, 200), color=(255, 0, 0)):
    Image.new("RGB", size=size, color=color).save(path)


def test_validate_target_width():
    assert validate_target_width("1920") == 1920


def test_validate_target_width_rejects_invalid_values():
    for bad in ("", "0", "-1"):
        try:
            validate_target_width(bad)
            assert False, f"Expected ValueError for {bad!r}"
        except ValueError:
            pass


def test_sanitize_prefix():
    assert sanitize_prefix(" My Photos ") == "My_Photos"
    assert sanitize_prefix('A:B/C*D?') == "A_B_C_D_"


def test_counter_padding():
    assert counter_padding(10) == 3
    assert counter_padding(11) == 4


def test_process_images_keep_aspect_ratio(tmp_path: Path):
    make_image(tmp_path / "b.jpg", size=(400, 200))
    make_image(tmp_path / "a.png", size=(300, 300))

    config = ProcessingConfig(
        folder=tmp_path,
        target_width=100,
        keep_aspect_ratio=True,
        prefix="Photo",
    )

    result = process_images(config)
    assert result["processed"] == 2
    assert result["failed"] == 0

    out1 = tmp_path / "Photo_001.png"
    out2 = tmp_path / "Photo_002.png"
    assert out1.exists()
    assert out2.exists()

    with Image.open(out1) as img1:
        # sorted order means a.png first, original 300x300 -> 100x100
        assert img1.size == (100, 100)

    with Image.open(out2) as img2:
        # b.jpg second, original 400x200 -> 100x50
        assert img2.size == (100, 50)


def test_process_images_square_mode(tmp_path: Path):
    make_image(tmp_path / "x.webp", size=(320, 200))

    config = ProcessingConfig(
        folder=tmp_path,
        target_width=64,
        keep_aspect_ratio=False,
        prefix="Square",
    )

    result = process_images(config)
    assert result["processed"] == 1

    out = tmp_path / "Square_001.png"
    with Image.open(out) as img:
        assert img.size == (64, 64)
