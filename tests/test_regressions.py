from pathlib import Path
from PIL import Image
from snapforge.services.capture import CaptureService


def test_rgba_can_be_prepared_for_jpeg(tmp_path):
    image = Image.new("RGBA", (16, 16), (255, 0, 0, 120))
    target = tmp_path / "edited.jpg"
    image.convert("RGB").save(target)
    assert target.exists() and target.stat().st_size > 0


def test_filename_collision_many(tmp_path):
    image = Image.new("RGB", (10, 10), "white")
    outputs = [CaptureService.save(image, tmp_path, "same", "PNG") for _ in range(5)]
    assert len({p.name for p in outputs}) == 5
    assert all(p.exists() for p in outputs)


def test_build_does_not_publish_lone_onedir_exe():
    build = Path(__file__).parents[1] / "scripts" / "build.bat"
    text = build.read_text(encoding="utf-8").lower()
    assert "copy /y dist\\snapforge\\snapforge.exe release\\snapforge.exe" not in text
    assert "do not share only" in text


def test_installer_packages_entire_onedir_runtime():
    iss = Path(__file__).parents[1] / "installer" / "SnapForge.iss"
    text = iss.read_text(encoding="utf-8")
    assert 'Source: "..\\dist\\SnapForge\\*"' in text
    assert "recursesubdirs" in text.lower()
