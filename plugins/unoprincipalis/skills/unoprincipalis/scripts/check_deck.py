#!/usr/bin/env python3
"""Structural check for a .pptx file. Read-only, offline, standard library only.

Usage:  python check_deck.py deck.pptx [--min-pt 12] [--json]

Levels: ERROR  broken, active or remote content that should not ship unreviewed
        WARN   a likely visual or editability defect; look at the slide
        INFO   context that may be perfectly fine
Exit:   0 no errors, 1 at least one error, 2 the file could not be checked

This does not render slides, judge technical accuracy or prove a file is safe.
"""
import argparse
import json
import posixpath
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import unquote

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"

MAX_PARTS = 20000
MAX_XML_BYTES = 64 * 1024 * 1024
EMU_PER_INCH = 914400
EDGE_TOLERANCE = EMU_PER_INCH // 50      # 0.02 in: ignore rounding at the edge
STRETCH_TOLERANCE = 0.05
FULL_SLIDE_SHARE = 0.95
FURNITURE = {"dt", "ftr", "sldNum", "hdr"}


class CannotCheck(Exception):
    """The file is not a deck this script can read."""


def clean(text, limit=80):
    """Make text from the deck safe to print on one line."""
    text = "".join(c if c.isprintable() else " " for c in str(text))
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def image_size(data):
    """Return (width, height) for PNG, GIF or JPEG data, otherwise None."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:4] == b"GIF8" and len(data) >= 10:
        return struct.unpack("<HH", data[6:10])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                return None
            marker = data[i + 1]
            if marker == 0xFF:
                i += 1
                continue
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[i + 5:i + 9])
                return width, height
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


class Deck:
    def __init__(self, path):
        try:
            self.zip = zipfile.ZipFile(path)
        except (OSError, zipfile.BadZipFile) as exc:
            raise CannotCheck(f"not a readable .pptx package: {exc}")
        self.infos = {i.filename: i for i in self.zip.infolist()}
        if len(self.infos) > MAX_PARTS:
            raise CannotCheck(f"package has more than {MAX_PARTS} parts")
        if "ppt/presentation.xml" not in self.infos:
            raise CannotCheck("package has no ppt/presentation.xml")

    def close(self):
        self.zip.close()

    def xml(self, part):
        info = self.infos.get(part)
        if info is None:
            raise CannotCheck(f"missing part {clean(part)}")
        if info.file_size > MAX_XML_BYTES:
            raise CannotCheck(f"{clean(part)} is too large to parse safely")
        try:
            data = self.zip.read(info)
        except (RuntimeError, zipfile.BadZipFile, NotImplementedError) as exc:
            raise CannotCheck(f"cannot read {clean(part)}: {exc}")
        # Office never writes a DTD. Refusing one rules out entity expansion.
        if b"<!DOCTYPE" in data or "<!DOCTYPE".encode("utf-16-le") in data:
            raise CannotCheck(f"{clean(part)} contains a DTD, which Office files never do")
        try:
            return ET.fromstring(data)
        except ET.ParseError as exc:
            raise CannotCheck(f"{clean(part)} is not valid XML: {exc}")

    def rels(self, part):
        """Return {id: (type, target, is_external)}; internal targets are part names."""
        folder, name = posixpath.split(part)
        rel_part = posixpath.join(folder, "_rels", name + ".rels")
        if rel_part not in self.infos:
            return {}
        out = {}
        for rel in self.xml(rel_part).iter(REL):
            kind = rel.get("Type", "").rsplit("/", 1)[-1]
            target = rel.get("Target", "")
            external = rel.get("TargetMode") == "External"
            if not external:
                target = unquote(target.split("#", 1)[0])
                target = (target.lstrip("/") if target.startswith("/")
                          else posixpath.normpath(posixpath.join(folder, target)))
            out[rel.get("Id")] = (kind, target, external)
        return out


def shapes(tree, transform=(1.0, 1.0, 0.0, 0.0)):
    """Yield (element, box) for every shape, with group transforms applied.

    box is (x, y, width, height) in EMU, or None when it is inherited.
    """
    sx, sy, dx, dy = transform
    for el in tree:
        if el.tag == MC + "AlternateContent":
            branch = el.find(MC + "Choice")
            if branch is not None:
                yield from shapes(branch, transform)
            continue
        if el.tag not in {P + t for t in ("sp", "pic", "cxnSp", "graphicFrame", "grpSp")}:
            continue
        xfrm = el.find(P + "xfrm")
        for props in ("spPr", "grpSpPr"):
            if xfrm is None:
                xfrm = el.find(f"{P}{props}/{A}xfrm")
        box = None
        if xfrm is not None:
            off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
            if off is not None and ext is not None:
                x, y = int(off.get("x", 0)), int(off.get("y", 0))
                w, h = int(ext.get("cx", 0)), int(ext.get("cy", 0))
                box = (x * sx + dx, y * sy + dy, w * sx, h * sy)
        if el.tag != P + "grpSp":
            yield el, box
            continue
        inner = transform
        if box is not None:
            ch_off, ch_ext = xfrm.find(A + "chOff"), xfrm.find(A + "chExt")
            if ch_off is not None and ch_ext is not None:
                cw, ch = int(ch_ext.get("cx", 0)), int(ch_ext.get("cy", 0))
                gx = box[2] / cw if cw else sx
                gy = box[3] / ch if ch else sy
                inner = (gx, gy, box[0] - int(ch_off.get("x", 0)) * gx,
                         box[1] - int(ch_off.get("y", 0)) * gy)
        yield from shapes(el, inner)


def shape_name(el):
    props = next(el.iter(P + "cNvPr"), None)
    return clean(props.get("name") or "unnamed", 40) if props is not None else "unnamed"


def placeholder(el):
    """Return the placeholder type, or None for an ordinary shape."""
    ph = next(el.iter(P + "ph"), None)
    return None if ph is None else ph.get("type", "obj")


def text_of(el):
    return "".join(t.text or "" for t in el.iter(A + "t")).strip()


def smallest_text(el):
    """Smallest explicit font size in points for visible text, after autofit."""
    scale = 1.0
    fit = next(el.iter(A + "normAutofit"), None)
    if fit is not None:
        value = fit.get("fontScale", "100000")
        scale = float(value.rstrip("%")) / (100 if value.endswith("%") else 100000)
    sizes = []
    for run in el.iter(A + "r"):
        props = run.find(A + "rPr")
        if props is not None and props.get("sz") and (run.findtext(A + "t") or "").strip():
            sizes.append(int(props.get("sz")) / 100 * scale)
    return min(sizes) if sizes else None


def check_package(deck, add):
    for part in sorted(deck.infos):
        low = part.lower()
        if low.endswith("vbaproject.bin"):
            add("ERROR", "macro", None, f"contains a VBA project: {clean(part)}")
        elif "/activex/" in low and not low.endswith(".rels"):
            add("ERROR", "active-content", None, f"contains an ActiveX part: {clean(part)}")
        elif "/embeddings/" in low and not low.endswith((".xlsx", ".rels")):
            add("ERROR", "embedded-object", None, f"contains an embedded object: {clean(part)}")
    for rel_part in sorted(p for p in deck.infos if p.endswith(".rels")):
        folder, name = posixpath.split(rel_part)
        owner = posixpath.join(posixpath.dirname(folder), name[:-5])
        for kind, target, external in deck.rels(owner).values():
            where = clean(owner or "package")
            if external and kind == "hyperlink":
                add("INFO", "hyperlink", None, f"{where} links to {clean(target)}")
            elif external:
                add("ERROR", "external-link", None,
                    f"{where} loads remote or linked {clean(kind)}: {clean(target)}")
            elif target and target not in deck.infos and target not in (".", "NULL"):
                add("ERROR", "missing-part", None,
                    f"{where} refers to a missing part: {clean(target)}")


def check_properties(deck, add):
    """Show the file properties a recipient can read."""
    part = "docProps/core.xml"
    if part not in deck.infos:
        return
    wanted = ("title", "subject", "creator", "lastModifiedBy", "keywords", "description")
    found = [(el.tag.rsplit("}", 1)[-1], clean(el.text, 60))
             for el in deck.xml(part) if el.text and el.text.strip()]
    shown = [f"{key}={value}" for key, value in found if key in wanted]
    if shown:
        add("INFO", "file-properties", None, "recipients can read: " + "; ".join(shown))


def check_slide(deck, part, number, size, min_pt, add):
    root = deck.xml(part)
    rels = deck.rels(part)
    width, height = size
    if root.get("show") == "0":
        add("INFO", "hidden-slide", number, "slide is hidden")
    tree = root.find(f"{P}cSld/{P}spTree")
    counts = dict(text=0, pictures=0, charts=0, tables=0, connectors=0)
    has_title, full_picture = False, None

    for el, box in shapes(tree if tree is not None else []):
        name, ph, text = shape_name(el), placeholder(el), text_of(el)
        if box is not None:
            x, y, w, h = box
            outside = max(-x, -y, x + w - width, y + h - height)
            if outside > EDGE_TOLERANCE:
                add("WARN", "off-slide", number,
                    f'"{name}" extends {outside / EMU_PER_INCH:.2f} in past the slide edge (measured on its box)')
        if text and ph not in FURNITURE:
            counts["text"] += 1
            has_title = has_title or ph in ("title", "ctrTitle")
            smallest = smallest_text(el)
            if smallest is not None and smallest < min_pt - 0.05:
                add("WARN", "small-text", number,
                    f'"{name}" has {smallest:.1f} pt text: {clean(text, 40)}')
        if el.tag == P + "sp" and ph and ph not in FURNITURE and not text:
            add("WARN", "empty-placeholder", number, f'"{name}" is empty')
        if el.tag == P + "cxnSp":
            counts["connectors"] += 1
        elif el.tag == P + "graphicFrame":
            data = next(el.iter(A + "graphicData"), None)
            uri = data.get("uri", "") if data is not None else ""
            if "chart" in uri:
                counts["charts"] += 1
            elif uri.endswith("/table"):
                counts["tables"] += 1
        elif el.tag == P + "pic":
            counts["pictures"] += 1
            if box is None:
                continue
            seen_w = min(box[0] + box[2], width) - max(box[0], 0)
            seen_h = min(box[1] + box[3], height) - max(box[1], 0)
            if min(seen_w, seen_h) > 0 and seen_w * seen_h >= FULL_SLIDE_SHARE * width * height:
                full_picture = name
            check_stretch(deck, el, box, rels, number, name, add)

    if full_picture and not counts["text"]:
        add("WARN", "rasterized-slide", number,
            f'"{full_picture}" fills a slide with no editable text')
    elif full_picture:
        add("INFO", "full-bleed-picture", number, f'"{full_picture}" fills the slide')
    if not has_title:
        add("WARN", "no-title", number,
            "no filled title placeholder (hurts navigation and accessibility)")
    notes = ""
    for kind, target, external in rels.values():
        if kind == "notesSlide" and not external and target in deck.infos:
            notes = " ".join(text_of(s) for s in deck.xml(target).iter(P + "sp")
                             if placeholder(s) == "body").strip()
        elif kind == "comments" and not external:
            add("INFO", "comments", number, "slide has review comments")
    if notes:
        add("INFO", "notes-text", number, f'speaker notes ({len(notes)} characters): "{clean(notes, 160)}"')
    return dict(slide=number, notes=bool(notes), **counts)


def check_stretch(deck, el, box, rels, number, name, add):
    blip = next(el.iter(A + "blip"), None)
    rel = rels.get(blip.get(R + "embed")) if blip is not None else None
    if rel is None or rel[2] or rel[1] not in deck.infos or not box[3]:
        return
    with deck.zip.open(rel[1]) as handle:
        pixels = image_size(handle.read(512 * 1024))
    if not pixels or not all(pixels):
        return
    crop = next(el.iter(A + "srcRect"), None)
    edge = {k: int(crop.get(k, 0)) / 100000 if crop is not None else 0 for k in "ltrb"}
    shown_w = pixels[0] * (1 - edge["l"] - edge["r"])
    shown_h = pixels[1] * (1 - edge["t"] - edge["b"])
    if shown_w <= 0 or shown_h <= 0:
        return
    change = (box[2] / box[3]) / (shown_w / shown_h)
    if max(change, 1 / change if change else 99) - 1 > STRETCH_TOLERANCE:
        direction = "wider" if change > 1 else "narrower"
        percent = abs(change - 1) * 100
        add("WARN", "stretched-image", number,
            f'"{name}" is {percent:.0f}% {direction} than its original proportions')


def check(path, min_pt=12.0):
    """Return a report dictionary for the deck at path."""
    deck = Deck(path)
    try:
        findings = []

        def add(level, code, slide, message):
            findings.append(dict(level=level, code=code, slide=slide, message=message))

        check_package(deck, add)
        check_properties(deck, add)
        pres = deck.xml("ppt/presentation.xml")
        sld = pres.find(P + "sldSz")
        if sld is None:
            raise CannotCheck("presentation has no slide size")
        size = int(sld.get("cx")), int(sld.get("cy"))
        rels = deck.rels("ppt/presentation.xml")
        slides = []
        for number, item in enumerate(pres.iter(P + "sldId"), 1):
            rel = rels.get(item.get(R + "id"))
            if rel is None or rel[1] not in deck.infos:
                add("ERROR", "missing-slide", number, "slide part is missing")
                continue
            slides.append(check_slide(deck, rel[1], number, size, min_pt, add))
        if not slides:
            add("ERROR", "no-slides", None, "deck has no slides")
        without = [s["slide"] for s in slides if not s["notes"]]
        if without:
            add("INFO", "no-notes", None,
                "no speaker notes on slide(s) " + ", ".join(map(str, without)))
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        findings.sort(key=lambda f: (order[f["level"]], f["slide"] or 0))
        return dict(slide_size_in=[round(v / EMU_PER_INCH, 2) for v in size],
                    slides=slides, findings=findings)
    finally:
        deck.close()


def print_report(report):
    width, height = report["slide_size_in"]
    print(f"{len(report['slides'])} slides, {width} x {height} in")
    for s in report["slides"]:
        parts = [f"{s[k]} {k}" for k in ("text", "pictures", "charts", "tables", "connectors") if s[k]]
        print(f"  {s['slide']:>3}: {', '.join(parts) or 'empty'}")
    for f in report["findings"]:
        where = f"slide {f['slide']}" if f["slide"] else "deck"
        print(f"{f['level']:<5} {where}: {f['message']} [{f['code']}]")
    totals = {lv: sum(f["level"] == lv for f in report["findings"])
              for lv in ("ERROR", "WARN", "INFO")}
    print(f"{totals['ERROR']} errors, {totals['WARN']} warnings, {totals['INFO']} notes. "
          "Structure only: render and inspect the slides as well.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only structural check for a .pptx file.")
    parser.add_argument("deck")
    parser.add_argument("--min-pt", type=float, default=12.0,
                        help="warn about text smaller than this (default: 12)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        report = check(args.deck, args.min_pt)
    except (CannotCheck, ValueError, TypeError) as exc:
        print(f"cannot check deck: {clean(exc, 200)}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_report(report)
    return 1 if any(f["level"] == "ERROR" for f in report["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
