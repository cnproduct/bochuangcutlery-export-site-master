#!/usr/bin/env python3
"""
Unified Product Image Localization & OCR Gate for BOCHUANG (cutleryoem.com):
1. --mode ocr         : macOS Swift Vision OCR scan across product JPEGs for Chinese/CJK text
2. --mode dewatermark : Clean white-corner watermarks via Pillow
3. --mode translate   : Translate Chinese-text images via codex-image-latest edit
                        (default requested model: gpt-image-2.6-sunburst; fails fast on quota/HTTP errors)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

SWIFT_OCR_SCRIPT = """
import Vision
import AppKit
import Foundation
let args = CommandLine.arguments.dropFirst()
var zhFiles: [String] = []
for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    let text = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
    let hasZH = text.unicodeScalars.contains { (0x4E00...0x9FFF).contains($0.value) || (0x3400...0x4DBF).contains($0.value) }
    if hasZH {
        zhFiles.append("\\(URL(fileURLWithPath: path).lastPathComponent) => \\(text.prefix(120))")
    }
}
print("OCR_SCANNED:\\(args.count) ZH_COUNT:\\(zhFiles.count)")
for line in zhFiles { print(line) }
"""


def run_ocr(prod_dir: Path) -> int:
    imgs = sorted(str(p) for p in prod_dir.glob("*.jpg"))
    if not imgs:
        print("No JPG images found in", prod_dir)
        return 0
    total_scanned = 0
    zh_lines = []
    for i in range(0, len(imgs), 120):
        chunk = imgs[i : i + 120]
        proc = subprocess.run(["swift", "-", *chunk], input=SWIFT_OCR_SCRIPT, text=True, capture_output=True)
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            sys.exit(proc.returncode)
        for line in proc.stdout.splitlines():
            if line.startswith("OCR_SCANNED:"):
                total_scanned += len(chunk)
            elif "=>" in line:
                zh_lines.append(line)
    print(f"OCR_SCANNED:{total_scanned} ZH_COUNT:{len(zh_lines)}")
    for line in zh_lines[:30]:
        print(line)
    if len(zh_lines) > 30:
        print(f"... and {len(zh_lines) - 30} more")
    return len(zh_lines)


def run_dewatermark(prod_dir: Path, files: list[str], box: tuple[int, int, int, int]):
    x1, y1, x2, y2 = box
    cleaned = 0
    for name in files:
        p = prod_dir / name
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB")
        px = im.load()
        for y in range(y1, min(y2, im.height)):
            for x in range(x1, min(x2, im.width)):
                px[x, y] = (255, 255, 255)
        im.save(p, format="JPEG", quality=92)
        cleaned += 1
    print(f"✅ Dewatermarked {cleaned} images.")


def run_translate(prod_dir: Path, manifest_path: Path, cache_dir: Path, model: str):
    cache_dir.mkdir(parents=True, exist_ok=True)
    tasks = json.loads(manifest_path.read_text(encoding="utf-8"))
    for item in tasks:
        fname = item["file"]
        prompt = item["prompt"]
        stem = Path(fname).stem
        cached = sorted(cache_dir.glob(f"{stem}-*.png"))
        if cached:
            out_png = cached[-1]
        else:
            src = prod_dir / fname
            cmd = [
                "codex-image-latest", "edit",
                "--image", str(src),
                "--prompt", prompt,
                "--out", str(cache_dir),
                "--name", stem,
                "--model", model,
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if res.returncode != 0:
                err = (res.stderr or res.stdout or "").strip()[:260]
                print(f"❌ Stopping immediately on error for {fname}: {err}", file=sys.stderr)
                sys.exit(res.returncode)
            outs = sorted(cache_dir.glob(f"{stem}-*.png"))
            if not outs:
                print(f"❌ Missing PNG output for {fname}", file=sys.stderr)
                sys.exit(1)
            out_png = outs[-1]
        im = Image.open(out_png).convert("RGB").resize((800, 800), Image.Resampling.LANCZOS)
        im.save(prod_dir / fname, format="JPEG", quality=90)
        print(f"✅ Saved translated 800x800 JPG: {fname} (requested model: {model})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["ocr", "dewatermark", "translate"], required=True)
    ap.add_argument("--prod-dir", default="./site/images/products")
    ap.add_argument("--files", nargs="*", default=[])
    ap.add_argument("--box", nargs=4, type=int, default=[0, 0, 210, 55])
    ap.add_argument("--manifest", help="JSON list of {file, prompt} for translate mode")
    ap.add_argument("--cache-dir", default="./scratch/translated")
    ap.add_argument("--model", default="gpt-image-2.6-sunburst")
    args = ap.parse_args()

    prod_dir = Path(args.prod_dir).resolve()
    if args.mode == "ocr":
        zh_count = run_ocr(prod_dir)
        sys.exit(1 if zh_count > 0 else 0)
    elif args.mode == "dewatermark":
        run_dewatermark(prod_dir, args.files, tuple(args.box))
    elif args.mode == "translate":
        if not args.manifest:
            ap.error("--manifest is required in translate mode")
        run_translate(prod_dir, Path(args.manifest).resolve(), Path(args.cache_dir).resolve(), args.model)


if __name__ == "__main__":
    main()
