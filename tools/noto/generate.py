"""Robi impl/noto.impl.sowa z fontów Noto Sans.

Python, a nie Sowa, bo czytanie i składanie fontów robi gotowa biblioteka fontTools.
Użycie: python generate.py KATALOG_Z_TTF > ../../impl/noto.impl.sowa
W katalogu: NotoSans-Regular.ttf, NotoSans-Bold.ttf, NotoSansMath-Regular.ttf, NotoSansSymbols2-Regular.ttf
z https://github.com/notofonts/notofonts.github.io (fonts/*/unhinted/ttf).
"""
import base64
import struct
import sys
import unicodedata

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

RANGES = [
    (0x20, 0x7E), (0xA0, 0xAC), (0xAE, 0x17F), (0x18F, 0x18F), (0x192, 0x192), (0x1A0, 0x1A1), (0x1AF, 0x1B0),
    (0x1C4, 0x1DC), (0x1E6, 0x1E7), (0x1F4, 0x1F5), (0x1FA, 0x21B), (0x259, 0x259), (0x2BC, 0x2BC), (0x2C6, 0x2C7),
    (0x2D8, 0x2DD), (0x370, 0x3FF), (0x400, 0x52F), (0x1E00, 0x1EFF), (0x2010, 0x2015), (0x2018, 0x2026),
    (0x2030, 0x203A), (0x2044, 0x2044), (0x2070, 0x208E), (0x20A0, 0x20C0), (0x2116, 0x2116), (0x2122, 0x2122),
    (0x2126, 0x2126), (0x2150, 0x215E), (0x2190, 0x2194), (0x21D2, 0x21D2), (0x2211, 0x2212), (0x221A, 0x221A),
    (0x221E, 0x221E), (0x2248, 0x2248), (0x2260, 0x2260), (0x2264, 0x2265), (0x25A0, 0x25A1), (0x25B6, 0x25B6),
    (0x25CB, 0x25CB), (0x25CF, 0x25CF), (0x2605, 0x2606), (0x2610, 0x2612), (0x2713, 0x2714), (0x2717, 0x2717),
]


def face(folder, main, extras):
    fonts = [TTFont(f"{folder}/{name}.ttf") for name in [main] + extras]
    base = fonts[0]
    glyf = base["glyf"]
    codes, advances, bearings, glyphs = [], [0], [0], [b""]
    pending = []  # (numer glifu, nazwa) złożone znaki, w których trzeba podmienić numery części
    number = {}
    for first, last in RANGES:
        for code in range(first, last + 1):
            for font in fonts:
                name = font.getBestCmap().get(code)
                if name is None:
                    continue
                assert font["head"].unitsPerEm == 1000
                codes.append(code)
                if font is base:
                    number.setdefault(name, len(glyphs))
                    glyphs.append(name)
                    advance, bearing = font["hmtx"][name]
                else:
                    record = DecomposingRecordingPen(font.getGlyphSet())
                    font.getGlyphSet()[name].draw(record)
                    pen = TTGlyphPen(None)
                    record.replay(pen)
                    glyph = pen.glyph()
                    advance = font["hmtx"][name][0]
                    glyph.recalcBounds(None)
                    bearing = glyph.xMin
                    glyphs.append(glyph.compile(None, recalcBBoxes=False))
                advances.append(advance)
                bearings.append(bearing)
                break
    # Części złożonych znaków stoją za znakami z kodem. Lista rośnie w czasie przeglądania.
    k = 1
    while k < len(glyphs):
        name = glyphs[k]
        if isinstance(name, str):
            glyph = glyf[name]
            if glyph.isComposite():
                for part in glyph.components:
                    if part.glyphName not in number:
                        number[part.glyphName] = len(glyphs)
                        glyphs.append(part.glyphName)
                        advance, bearing = base["hmtx"][part.glyphName]
                        advances.append(advance)
                        bearings.append(bearing)
            pending.append(k)
        k += 1
    names = {name: n for name, n in number.items()}

    class Numbers:
        extended = False

        def getGlyphID(self, name):
            return names[name]

        def __getitem__(self, name):
            return glyf[name]

    for k in pending:
        glyph = glyf[glyphs[k]]
        glyph.expand(glyf)
        if glyph.numberOfContours != 0:
            assert glyph.xMin == bearings[k], glyphs[k]
        if hasattr(glyph, "program"):
            glyph.removeHinting()
        glyphs[k] = glyph.compile(Numbers(), recalcBBoxes=False) if glyph.numberOfContours else b""
    starts, data = [0], b""
    for glyph in glyphs:
        # Wielokrotność 12 bajtów: równe granice w base64 (3) i w tablicy glyf (4).
        data += glyph + b"\0" * (-len(glyph) % 12)
        starts.append(len(data))
    return base, codes, advances, bearings, starts, data


def ints(name, items):
    print(f"\nfn {name}() -> List<Int>\n  return parse_ints(\"{' '.join(map(str, items))}\") as List<Int> or []")


def bytes_of(name, data):
    print(f"\nfn {name}() -> Bytes\n  return bytes([{', '.join(map(str, data))}])")


def table(font, tag):
    return font.getTableData(tag) if tag in font else b""


print("""// Plik zrobił tools/noto/generate.py. Nie zmieniaj go ręcznie.
// Fonty Noto Sans, Noto Sans Math i Noto Sans Symbols 2: Copyright 2022 The Noto Project Authors,
// licencja SIL OFL 1.1 (fonts/OFL.txt).

fn noto(bold: Bool) -> Face
  if bold
    return noto_bold()
  return noto_regular()""")
folder = sys.argv[1]
for kind, main in [("regular", "NotoSans-Regular"), ("bold", "NotoSans-Bold")]:
    font, codes, advances, bearings, starts, data = face(folder, main, ["NotoSansMath-Regular", "NotoSansSymbols2-Regular"])
    head, hhea, os2 = font["head"], font["hhea"], font["OS/2"]
    print(f"""
fn noto_{kind}() -> Face
  return Face(
    name: "{main}",
    units: 1000,
    ascent: {hhea.ascent},
    descent: {-hhea.descent},
    capitals: {os2.sCapHeight},
    box: [{head.xMin}, {head.yMin}, {head.xMax}, {head.yMax}],
    glyphs: by_code({kind}_codes()),
    advances: {kind}_advances(),
    bearings: {kind}_bearings(),
    starts: {kind}_starts(),
    outlines: to_bytes({kind}_outlines()),
    base64: true,
    head: {kind}_head(),
    hhea: {kind}_hhea(),
    maxp: {kind}_maxp(),
    hints: [],
  )""")
    ints(f"{kind}_codes", codes)
    ints(f"{kind}_advances", advances)
    ints(f"{kind}_bearings", bearings)
    ints(f"{kind}_starts", starts)
    bytes_of(f"{kind}_head", table(font, "head"))
    bytes_of(f"{kind}_hhea", table(font, "hhea"))
    maxp = bytearray(table(font, "maxp"))
    maxp[14:26] = struct.pack(">6H", 2, 0, 0, 0, 0, 0)[:12]  # bez instrukcji hintingu
    bytes_of(f"{kind}_maxp", maxp)
    print(f"\nfn {kind}_outlines() -> String\n  return \"{base64.b64encode(data).decode()}\"")
    if kind == "regular":
        triples = []
        for code in codes:
            parts = unicodedata.decomposition(chr(code)).split()
            if len(parts) == 2 and parts[0][0] != "<" and unicodedata.normalize("NFC", chr(code)) == chr(code):
                triples += [int(parts[0], 16), int(parts[1], 16), code]
        ints("accents", triples)
    print(len(codes), "znaków,", len(starts) - 1, "glifów,", len(data), "B", file=sys.stderr)
print("""
// Glif dla każdego kodu znaku: znaki z `codes` mają kolejne glify od 1.
fn by_code(codes: List<Int>) -> List<Int>
  var out = []
  var glyph = 1
  for code in codes
    while len(out) < code
      out = out + [0]
    out = out + [glyph]
    glyph = glyph + 1
  return out""")
