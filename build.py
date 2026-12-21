#!/usr/bin/env python3
"""
Brmouselinux builder
Generates 8 chromatic-scale cursor themes combining Bibata-Modern-Ice shapes
and 54-frame vector animations with an ArcStarry-inspired curved wave accent.
Outputs both native Hyprcursor (.hlc) and Xcursor binaries.
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_ARCHIVE = os.path.join(SCRIPT_DIR, "base", "bibata-modern-ice.tar.xz")

MAIN_ARROW_D = (
    "M201.163 133.54L201.149 133.528L201.134 133.515L91.6855 36.4935"
    "C86.5144 31.7659 81.4269 27.9549 76.5421 25.525C71.7671 23.1497 66.0861 21.5569 60.4133 23.1213"
    "C54.3118 24.8039 50.4875 29.4674 48.3639 34.759C46.3122 39.8715 45.4999 46.2787 45.4999 53.5383"
    "L45.4999 200.431V200.493L45.5008 200.555C45.6218 208.862 50.4279 217.843 55.9963 223.894"
    "C58.8934 227.043 62.5163 229.986 66.6704 231.742C70.9172 233.537 76.217 234.254 81.4691 231.884"
    "C85.7536 229.951 89.6754 226.055 92.8565 222.651C94.6841 220.695 96.8336 218.252 99.0355 215.749"
    "C100.71 213.847 102.414 211.91 104.03 210.126C112.189 201.122 121.346 192.286 132.161 187.407"
    "C143.013 182.511 155.809 181.375 167.963 181.146C170.959 181.089 173.85 181.087 176.65 181.085"
    "H176.663H176.686C179.447 181.083 182.164 181.081 184.662 181.019C189.231 180.906 194.643 180.609 198.777 178.88"
    "C208.711 174.723 210.972 163.838 210.753 156.445C210.521 148.596 207.57 139.272 201.163 133.54Z"
)

WAVE_OVERLAY = "M30 220 C85 165, 138 118, 222 135 L222 250 L30 250 Z"

ARROW_XCUR_MAP = {
    "left_ptr.hlc": "left_ptr",
    "copy.hlc": "copy",
    "link.hlc": "link",
    "context-menu.hlc": "context-menu",
    "circle.hlc": "circle",
    "pointer-move.hlc": "pointer-move",
}

def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def make_theme(key: str, display: str, desc: str, wave: str, c1: str, c2: str, c3: str, c4: str):
    return {
        "key": key,
        "id": f"Brmouselinux-{key.capitalize()}",
        "display": f"Brmouselinux {display}",
        "desc": desc,
        "wave": wave,
        "spinner": {
            "#F05024": c1,
            "#FCB813": c2,
            "#7EBA41": c3,
            "#32A0DA": c4,
            "#F1613A": c1,
            "#FDBE2A": c2,
            "#96C865": c3,
            "#4FADDF": c4,
            "#179DD8": c4,
            "#F27400": c1,
            "#5F3BE4": c3,
        },
        "xcur_spinner": {
            (0xF0, 0x50, 0x24): hex_to_rgb(c1),
            (0xFC, 0xB8, 0x13): hex_to_rgb(c2),
            (0x7E, 0xBA, 0x41): hex_to_rgb(c3),
            (0x32, 0xA0, 0xDA): hex_to_rgb(c4),
        },
    }

THEMES = {
    "red": make_theme(
        "red", "Red", "Brmouselinux cursor theme - Crimson Red & Peach",
        "#E63950", "#FF9E7D", "#FF6B6B", "#E63950", "#C81E3A",
    ),
    "orange": make_theme(
        "orange", "Orange", "Brmouselinux cursor theme - Sunset Orange & Amber",
        "#F97316", "#FDBA74", "#FB923C", "#F97316", "#C2410C",
    ),
    "yellow": make_theme(
        "yellow", "Yellow", "Brmouselinux cursor theme - Solar Gold & Honey",
        "#EAB308", "#FEF08A", "#FACC15", "#EAB308", "#CA8A04",
    ),
    "green": make_theme(
        "green", "Green", "Brmouselinux cursor theme - Emerald & Lime Neon",
        "#10B981", "#A3E635", "#34D399", "#10B981", "#047857",
    ),
    "cyan": make_theme(
        "cyan", "Cyan", "Brmouselinux cursor theme - Aqua Cyan & Neon Violet",
        "#00A8D6", "#00E5FF", "#38BDF8", "#7C3AED", "#00A0C8",
    ),
    "blue": make_theme(
        "blue", "Blue", "Brmouselinux cursor theme - Electric Cobalt & Indigo",
        "#2563EB", "#93C5FD", "#60A5FA", "#2563EB", "#1D4ED8",
    ),
    "purple": make_theme(
        "purple", "Purple", "Brmouselinux cursor theme - Neon Violet & Lavender",
        "#9333EA", "#E9D5FF", "#C084FC", "#9333EA", "#6B21A8",
    ),
    "pink": make_theme(
        "pink", "Pink", "Brmouselinux cursor theme - Rose Magenta & Blush",
        "#EC4899", "#FBCFE8", "#F472B6", "#EC4899", "#BE185D",
    ),
}

def check_deps():
    for cmd in ("rsvg-convert", "ffmpeg", "tar"):
        if not shutil.which(cmd):
            print(f"Error: falta la dependencia '{cmd}'. Revisa README.md para instalarla.", file=sys.stderr)
            sys.exit(1)

def transform_svg(svg_text: str, cfg: dict) -> str:
    for old, new in cfg["spinner"].items():
        svg_text = re.sub(re.escape(old), new, svg_text, flags=re.IGNORECASE)
    if "M201.163 133.54" in svg_text:
        pattern = re.compile(
            r'(<path\s+d="M201\.163 133\.54[^"]*"\s+fill="#FFFFFF"\s+stroke="#000000"\s+stroke-width="17"\s*/>)'
        )
        replacement = (
            '<defs><clipPath id="brmouseClip">'
            f'<path d="{MAIN_ARROW_D}"/>'
            '</clipPath></defs>'
            f'<path d="{MAIN_ARROW_D}" fill="#FFFFFF"/>'
            f'<path d="{WAVE_OVERLAY}" fill="{cfg["wave"]}" clip-path="url(#brmouseClip)"/>'
            f'<path d="{MAIN_ARROW_D}" fill="none" stroke="#000000" stroke-width="17"/>'
        )
        svg_text = pattern.sub(replacement, svg_text, count=1)
    return svg_text

def render_svg_to_bgra(svg_text: str, w: int, h: int, tmp_dir: str) -> bytes:
    svg_p = os.path.join(tmp_dir, "in.svg")
    png_p = os.path.join(tmp_dir, "out.png")
    with open(svg_p, "w", encoding="utf-8") as f:
        f.write(svg_text)
    subprocess.run(
        ["rsvg-convert", "-w", str(w), "-h", str(h), "-o", png_p, svg_p],
        check=True,
    )
    raw_rgba = subprocess.check_output(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", png_p, "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
    )
    out = bytearray(len(raw_rgba))
    for i in range(0, len(raw_rgba), 4):
        r, g, b, a = raw_rgba[i], raw_rgba[i+1], raw_rgba[i+2], raw_rgba[i+3]
        out[i]   = (b * a + 127) // 255
        out[i+1] = (g * a + 127) // 255
        out[i+2] = (r * a + 127) // 255
        out[i+3] = a
    return bytes(out)

def write_xcursor_from_svg(svg_text: str, ref_xcur: str, out_xcur: str, tmp_dir: str):
    data = open(ref_xcur, "rb").read()
    _, _, ntoc = struct.unpack_from("<III", data, 4)
    images = []
    for i in range(ntoc):
        ct, sub, pos = struct.unpack_from("<III", data, 16 + i * 12)
        if ct != 0xfffd0002:
            continue
        _, _, _, _, w, h, xhot, yhot, delay = struct.unpack_from("<IIIIIIIII", data, pos)
        bgra = render_svg_to_bgra(svg_text, w, h, tmp_dir)
        images.append((sub, w, h, xhot, yhot, delay, bgra))
    header_size = 16
    toc_size = len(images) * 12
    cur_pos = header_size + toc_size
    toc = bytearray()
    chunks = bytearray()
    for sub, w, h, xhot, yhot, delay, bgra in images:
        toc += struct.pack("<III", 0xfffd0002, sub, cur_pos)
        chunks += struct.pack("<IIIIIIIII", 36, 0xfffd0002, sub, 1, w, h, xhot, yhot, delay) + bgra
        cur_pos += 36 + len(bgra)
    header = struct.pack("<4sIII", b"Xcur", header_size, 0x00010000, len(images))
    with open(out_xcur, "wb") as f:
        f.write(header + toc + chunks)

def recolor_xcursor_spinner(xcur_path: str, color_map: dict):
    data = bytearray(open(xcur_path, "rb").read())
    if data[:4] != b"Xcur":
        return 0
    _, _, ntoc = struct.unpack_from("<III", data, 4)
    targets = list(color_map.items())
    changed = 0
    for i in range(ntoc):
        ct, sub, pos = struct.unpack_from("<III", data, 16 + i * 12)
        if ct != 0xfffd0002:
            continue
        ch_header, _, _, _, w, h, _, _, _ = struct.unpack_from("<IIIIIIIII", data, pos)
        pix_off = pos + ch_header
        for p in range(w * h):
            off = pix_off + p * 4
            b, g, r, a = data[off], data[off+1], data[off+2], data[off+3]
            if a < 16:
                continue
            rf = min(255.0, r * 255.0 / a)
            gf = min(255.0, g * 255.0 / a)
            bf = min(255.0, b * 255.0 / a)
            if max(rf, gf, bf) - min(rf, gf, bf) < 40:
                continue
            best_d = 1e9
            best_rgb = None
            for (tr, tg, tb), nrgb in targets:
                d = (rf - tr) ** 2 + (gf - tg) ** 2 + (bf - tb) ** 2
                if d < best_d:
                    best_d = d
                    best_rgb = nrgb
            if best_rgb and best_d < 85 ** 2:
                nr, ng, nb = best_rgb
                data[off]   = (nb * a + 127) // 255
                data[off+1] = (ng * a + 127) // 255
                data[off+2] = (nr * a + 127) // 255
                changed += 1
    if changed:
        with open(xcur_path, "wb") as f:
            f.write(data)
    return changed

def build_theme(base_dir: str, out_root: str, cfg: dict, tmp_dir: str):
    dst = os.path.join(out_root, cfg["id"])
    if os.path.lexists(dst):
        shutil.rmtree(dst)
    shutil.copytree(base_dir, dst, symlinks=True)

    with open(os.path.join(dst, "index.theme"), "w", encoding="utf-8") as f:
        f.write(f"[Icon Theme]\nName={cfg['display']}\nComment={cfg['desc']}\n")
    with open(os.path.join(dst, "cursor.theme"), "w", encoding="utf-8") as f:
        f.write(f"[Icon Theme]\nName={cfg['display']}\nInherits={cfg['display']}\n")
    with open(os.path.join(dst, "manifest.hl"), "w", encoding="utf-8") as f:
        f.write(
            f"name = {cfg['id']}\n"
            f"description = {cfg['desc']}\n"
            "version = v1.0.0\n"
            "cursors_directory = hyprcursors\n"
        )

    hc_dir = os.path.join(dst, "hyprcursors")
    arrow_svgs = {}
    for fn in sorted(os.listdir(hc_dir)):
        if not fn.endswith(".hlc"):
            continue
        hlc_p = os.path.join(hc_dir, fn)
        changed_any = False
        with zipfile.ZipFile(hlc_p, "r") as zin:
            items = [(info, zin.read(info.filename)) for info in zin.infolist()]
        new_items = []
        for info, content in items:
            if info.filename.endswith(".svg"):
                txt = content.decode("utf-8", errors="ignore")
                new_txt = transform_svg(txt, cfg)
                if new_txt != txt:
                    changed_any = True
                    content = new_txt.encode("utf-8")
                if fn in ARROW_XCUR_MAP:
                    arrow_svgs[fn] = new_txt
            new_items.append((info, content))
        if changed_any:
            with zipfile.ZipFile(hlc_p, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for info, content in new_items:
                    zout.writestr(info, content)

    cur_dir = os.path.join(dst, "cursors")
    for hlc_name, xcur_name in ARROW_XCUR_MAP.items():
        xcur_p = os.path.join(cur_dir, xcur_name)
        if hlc_name in arrow_svgs and os.path.isfile(xcur_p) and not os.path.islink(xcur_p):
            write_xcursor_from_svg(arrow_svgs[hlc_name], xcur_p, xcur_p, tmp_dir)

    for fn in sorted(os.listdir(cur_dir)):
        p = os.path.join(cur_dir, fn)
        if os.path.isfile(p) and not os.path.islink(p):
            recolor_xcursor_spinner(p, cfg["xcur_spinner"])

    print(f"✓ {cfg['id']} instalado en {dst}")

def main():
    parser = argparse.ArgumentParser(description="Construye e instala las variantes cromáticas de Brmouselinux.")
    parser.add_argument(
        "variants",
        nargs="*",
        default=["all"],
        help=f"Variantes a construir: all o {', '.join(THEMES.keys())}",
    )
    parser.add_argument(
        "--out",
        default=os.path.expanduser("~/.local/share/icons"),
        help="Directorio de salida (por defecto: ~/.local/share/icons)",
    )
    args = parser.parse_args()

    check_deps()
    if not os.path.isfile(BASE_ARCHIVE):
        print(f"Error: no se encontró {BASE_ARCHIVE}", file=sys.stderr)
        sys.exit(1)

    selected = list(THEMES.keys()) if "all" in args.variants else [v.lower() for v in args.variants]
    for v in selected:
        if v not in THEMES:
            print(f"Error: variante desconocida '{v}'. Opciones: {', '.join(THEMES.keys())}", file=sys.stderr)
            sys.exit(1)

    os.makedirs(args.out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_dir:
        base_extract = os.path.join(tmp_dir, "base")
        os.makedirs(base_extract, exist_ok=True)
        subprocess.run(["tar", "-xJf", BASE_ARCHIVE, "-C", base_extract], check=True)
        base_dir = os.path.join(base_extract, "Bibata-Modern-Ice")
        for v in selected:
            build_theme(base_dir, args.out, THEMES[v], tmp_dir)

if __name__ == "__main__":
    main()
