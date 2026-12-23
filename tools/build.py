#!/usr/bin/env python3
"""Build dist/first-principles-studio.zip, the file people upload to claude.ai.

The same input always gives the same bytes.
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAME = "first-principles-studio"
SKILL = ROOT / "plugins" / NAME / "skills" / NAME


def main():
    out = ROOT / "dist" / f"{NAME}.zip"
    out.parent.mkdir(exist_ok=True)
    files = sorted((p for p in SKILL.rglob("*") if p.is_file()
                    and "__pycache__" not in p.parts), key=lambda p: p.relative_to(SKILL).as_posix())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(f"{NAME}/{path.relative_to(SKILL).as_posix()}", (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes().replace(b"\r\n", b"\n"))
    print(f"{out.relative_to(ROOT).as_posix()}: {len(files)} files, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
