"""Tests for check_deck.py. Decks are assembled in memory; nothing to install."""
import io
import pathlib
import struct
import sys
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/first-principles-studio/skills/first-principles-studio/scripts"))
import check_deck  # noqa: E402

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
W, H = 12192000, 6858000
PNG_2_TO_1 = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 200, 100)
TITLE = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
         '<p:spPr/><p:txBody><a:p><a:r><a:t>Heat leaves by evaporation</a:t></a:r></a:p></p:txBody></p:sp>')


def xfrm(x, y, w, h, tag="a:xfrm", extra=""):
    return f'<{tag}><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/>{extra}</{tag}>'


def box(x, y, w, h, size=1800, text="label"):
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="3" name="Box"/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm(x, y, w, h)}</p:spPr>'
            f'<p:txBody><a:p><a:r><a:rPr sz="{size}"/><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>')


def picture(x, y, w, h, crop=""):
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="4" name="Photo"/><p:nvPr/></p:nvPicPr><p:blipFill>'
            f'<a:blip r:embed="rId9"/>{crop}</p:blipFill><p:spPr>{xfrm(x, y, w, h)}</p:spPr></p:pic>')


def rels(*items):
    body = "".join(f'<Relationship Id="{i}" Type="{OFFICE}{kind}" Target="{target}"'
                   f'{" TargetMode=" + chr(34) + "External" + chr(34) if external else ""}/>'
                   for i, kind, target, external in items)
    return ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'{body}</Relationships>')


def deck(shapes, slide_rels=(), extra=None, slide_attr="", prolog=""):
    parts = {
        "ppt/presentation.xml": f'<p:presentation {NS}><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>'
                                f'<p:sldSz cx="{W}" cy="{H}"/></p:presentation>',
        "ppt/_rels/presentation.xml.rels": rels(("rId1", "slide", "slides/slide1.xml", False)),
        "ppt/slides/slide1.xml": f'{prolog}<p:sld {NS} {slide_attr}><p:cSld><p:spTree>{shapes}</p:spTree></p:cSld></p:sld>',
        "ppt/slides/_rels/slide1.xml.rels": rels(("rId9", "image", "../media/image1.png", False), *slide_rels),
        "ppt/media/image1.png": PNG_2_TO_1,
    }
    parts.update(extra or {})
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as z:
        for name, content in parts.items():
            z.writestr(name, content)
    data.seek(0)
    return data


def codes(data, level=None, **kw):
    return {f["code"] for f in check_deck.check(data, **kw)["findings"] if level in (None, f["level"])}


class CheckDeck(unittest.TestCase):
    def test_clean_slide_has_no_errors_or_warnings(self):
        data = deck(TITLE + box(914400, 914400, 914400, 914400) + picture(0, 2000000, 2000000, 1000000))
        self.assertEqual(codes(data, "ERROR") | codes(data, "WARN"), set())

    def test_off_slide(self):
        self.assertIn("off-slide", codes(deck(TITLE + box(W - 100000, 0, 914400, 100000))))

    def test_rounding_at_the_edge_is_ignored(self):
        self.assertNotIn("off-slide", codes(deck(TITLE + box(0, 0, W + 5000, 100000))))

    def test_group_transform_is_applied(self):
        def group(child_x):
            props = xfrm(0, 0, 1000000, 1000000, extra='<a:chOff x="50000000" y="0"/><a:chExt cx="1000000" cy="1000000"/>')
            return (f'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="7" name="G"/></p:nvGrpSpPr><p:grpSpPr>{props}</p:grpSpPr>'
                    f'{box(child_x, 0, 500000, 500000)}</p:grpSp>')
        self.assertNotIn("off-slide", codes(deck(TITLE + group(50000000))))
        self.assertIn("off-slide", codes(deck(TITLE + group(49000000))))

    def test_small_text_and_threshold(self):
        slide = TITLE + box(0, 0, 100000, 100000, size=1100)
        self.assertIn("small-text", codes(deck(slide)))
        self.assertNotIn("small-text", codes(deck(slide), min_pt=11))

    def test_autofit_scale_counts(self):
        shape = box(0, 0, 100000, 100000, size=1600).replace(
            "<p:txBody>", '<p:txBody><a:bodyPr><a:normAutofit fontScale="50000"/></a:bodyPr>')
        self.assertIn("small-text", codes(deck(TITLE + shape)))

    def test_empty_placeholder_and_missing_title(self):
        empty = TITLE.replace("Heat leaves by evaporation", "")
        self.assertLessEqual({"empty-placeholder", "no-title"}, codes(deck(empty)))

    def test_stretched_image_and_crop(self):
        self.assertIn("stretched-image", codes(deck(TITLE + picture(0, 0, 1000000, 1000000))))
        cropped = picture(0, 0, 1000000, 1000000, '<a:srcRect l="25000" r="25000"/>')
        self.assertNotIn("stretched-image", codes(deck(TITLE + cropped)))

    def test_rasterized_slide_versus_full_bleed(self):
        self.assertIn("rasterized-slide", codes(deck(picture(0, 0, W, H))))
        found = codes(deck(TITLE + picture(0, 0, W, H)))
        self.assertIn("full-bleed-picture", found)
        self.assertNotIn("rasterized-slide", found)

    def test_active_and_embedded_content(self):
        extra = {"ppt/vbaProject.bin": b"x", "ppt/embeddings/oleObject1.bin": b"x",
                 "ppt/embeddings/Workbook1.xlsx": b"x", "ppt/activeX/activeX1.bin": b"x"}
        report = check_deck.check(deck(TITLE, extra=extra))
        errors = [f for f in report["findings"] if f["level"] == "ERROR"]
        self.assertEqual({f["code"] for f in errors}, {"macro", "embedded-object", "active-content"})
        self.assertFalse(any("xlsx" in f["message"] for f in errors))

    def test_external_image_is_error_but_hyperlink_is_info(self):
        self.assertIn("external-link", codes(deck(TITLE, [("rId5", "image", "https://example.com/p.png", True)]), "ERROR"))
        link = deck(TITLE, [("rId5", "hyperlink", "https://example.com", True)])
        self.assertEqual(codes(link, "ERROR"), set())

    def test_missing_part(self):
        self.assertIn("missing-part", codes(deck(TITLE, [("rId5", "image", "../media/none.png", False)])))

    def test_notes_and_hidden_slide(self):
        note = (f'<p:notes {NS}><p:cSld><p:spTree>'
                + TITLE.replace('type="title"', 'type="body"') + '</p:spTree></p:cSld></p:notes>')
        data = deck(TITLE, [("rId6", "notesSlide", "../notesSlides/n1.xml", False)],
                    {"ppt/notesSlides/n1.xml": note}, 'show="0"')
        found = codes(data)
        self.assertIn("hidden-slide", found)
        self.assertNotIn("no-notes", found)
        self.assertIn("notes-text", found)

    def test_file_properties_are_shown(self):
        core = ('<c:coreProperties xmlns:c="urn:c" xmlns:dc="urn:dc"><dc:creator>A. Person</dc:creator>'
                '<c:revision>1</c:revision></c:coreProperties>')
        messages = [f["message"] for f in check_deck.check(deck(TITLE, extra={"docProps/core.xml": core}))["findings"]
                    if f["code"] == "file-properties"]
        self.assertEqual(messages, ["recipients can read: creator=A. Person"])

    def test_dtd_is_refused(self):
        with self.assertRaises(check_deck.CannotCheck):
            check_deck.check(deck(TITLE, prolog='<!DOCTYPE x [<!ENTITY a "b">]>'))

    def test_not_a_deck(self):
        with self.assertRaises(check_deck.CannotCheck):
            check_deck.check(io.BytesIO(b"not a zip"))
        self.assertEqual(check_deck.main([str(ROOT / "README.md")]), 2)

    def test_deck_text_cannot_inject_output_lines(self):
        self.assertEqual(check_deck.clean("a\nERROR\x1b[31m b"), "a ERROR [31m b")


if __name__ == "__main__":
    unittest.main()
