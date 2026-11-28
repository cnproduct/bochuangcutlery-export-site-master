#!/usr/bin/env python3
"""
Dual-Tier 1688 Product Image Localization Engine (BOCHUANG / cutleryoem.com):
  1. Swift Vision accurate OCR with exact CJK normalized bounding boxes (x, y_top, w, h).
  2. Layer 1 (Zero Quota): Seamless Pillow edge-median background cleanup for outer border
     promotional strips and corner badges, plus 1688/alibaba watermark cleanup.
  3. Layer 2 (Targeted codex-image-latest --model gpt-image-2.6-sunburst): Up to --max-ai-edits
     hero images where Chinese text overlaps the central product zone (fail-fast on 401/403/429).
  4. Layer 3 (Zero-Leak Clean Sweep): Surrounding-edge median fill on any remaining CJK boxes
     until audit_and_translate_images.py --mode ocr reports ZH_COUNT == 0.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageStat

ROOT = Path(os.environ.get("BOCHUANG_ROOT", str(Path(__file__).resolve().parent.parent))).resolve()
CURATED_PATH = ROOT / "raw_crawl" / "curated_catalog.json"
PROD_DIR = ROOT / "site" / "images" / "products"
CACHE_DIR = ROOT / "scratch" / "translated"
AUDIT_JSON = ROOT / "raw_crawl" / "image_localization_audit.json"

SWIFT_BBOX_OCR = r"""
import Vision
import AppKit
import Foundation

struct BoxRec: Codable {
    let text: String
    let x: Double
    let y: Double
    let w: Double
    let h: Double
}
struct FileRec: Codable {
    let file: String
    let boxes: [BoxRec]
}

let args = Array(CommandLine.arguments.dropFirst())
var output: [FileRec] = []
for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    var cjkBoxes: [BoxRec] = []
    for obs in (req.results ?? []) {
        guard let str = obs.topCandidates(1).first?.string else { continue }
        let hasCJK = str.unicodeScalars.contains { (0x4E00...0x9FFF).contains($0.value) || (0x3400...0x4DBF).contains($0.value) }
        let low = str.lowercased()
        let hasWatermark = low.contains("1688") || low.contains("alibaba")
        if hasCJK || hasWatermark {
            let bb = obs.boundingBox
            let yTop = max(0.0, min(1.0, 1.0 - bb.origin.y - bb.size.height))
            cjkBoxes.append(BoxRec(text: str, x: bb.origin.x, y: yTop, w: bb.size.width, h: bb.size.height))
        }
    }
    if !cjkBoxes.isEmpty {
        output.append(FileRec(file: URL(fileURLWithPath: path).lastPathComponent, boxes: cjkBoxes))
    }
}
if let data = try? JSONEncoder().encode(output), let s = String(data: data, encoding: .utf8) {
    print(s)
} else {
    print("[]")
}
"""


def scan_cjk_boxes(paths: list[Path], batch_size: int = 80) -> dict[str, list[dict]]:
    all_hits: dict[str, list[dict]] = {}
    for i in range(0, len(paths), batch_size):
        chunk = [str(p) for p in paths[i : i + batch_size]]
        if not chunk:
            continue
        res = subprocess.run(["swift", "-", *chunk], input=SWIFT_BBOX_OCR, text=True, capture_output=True)
        if res.returncode != 0:
            print(f"[WARN] Swift OCR chunk {i} error:", res.stderr[:250], file=sys.stderr)
            continue
        txt = res.stdout.strip()
        start = txt.find("[")
        if start == -1:
            continue
        try:
            recs = json.loads(txt[start:])
            for r in recs:
                all_hits[r["file"]] = r["boxes"]
        except Exception as e:
            print(f"[WARN] JSON parse error in chunk {i}: {e}", file=sys.stderr)
    return all_hits


def is_outer_margin_box(b: dict) -> bool:
    cx = b["x"] + b["w"] * 0.5
    cy = b["y"] + b["h"] * 0.5
    return cy < 0.16 or cy > 0.84 or cx < 0.16 or cx > 0.84


def patch_boxes_pillow(img_path: Path, boxes: list[dict], pad_px: int = 12):
    im = Image.open(img_path).convert("RGB")
    W, H = im.size
    for b in boxes:
        x1 = max(0, int(b["x"] * W) - pad_px)
        y1 = max(0, int(b["y"] * H) - pad_px)
        x2 = min(W, int((b["x"] + b["w"]) * W) + pad_px)
        y2 = min(H, int((b["y"] + b["h"]) * H) + pad_px)
        if x2 <= x1 or y2 <= y1:
            continue

        ring = 8
        r_vals, g_vals, b_vals = [], [], []
        for rx1, ry1, rx2, ry2 in [
            (max(0, x1 - ring), max(0, y1 - ring), min(W, x2 + ring), y1),
            (max(0, x1 - ring), y2, min(W, x2 + ring), min(H, y2 + ring)),
            (max(0, x1 - ring), y1, x1, y2),
            (x2, y1, min(W, x2 + ring), y2),
        ]:
            if rx2 > rx1 and ry2 > ry1:
                med = ImageStat.Stat(im.crop((rx1, ry1, rx2, ry2))).median
                r_vals.append(med[0])
                g_vals.append(med[1])
                b_vals.append(med[2])

        if r_vals:
            fill = (
                int(sorted(r_vals)[len(r_vals) // 2]),
                int(sorted(g_vals)[len(g_vals) // 2]),
                int(sorted(b_vals)[len(b_vals) // 2]),
            )
        else:
            fill = (255, 255, 255)

        patch = Image.new("RGB", (x2 - x1, y2 - y1), fill)
        im.paste(patch, (x1, y1))

        bx1, by1 = max(0, x1 - 2), max(0, y1 - 2)
        bx2, by2 = min(W, x2 + 2), min(H, y2 + 2)
        sub = im.crop((bx1, by1, bx2, by2)).filter(ImageFilter.GaussianBlur(radius=1.0))
        im.paste(sub, (bx1, by1))

    im.save(img_path, format="JPEG", quality=92, optimize=True)


def run_codex_edit(src_path: Path, prompt: str, cache_dir: Path, model: str) -> tuple[str, Path | None]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    stem = src_path.stem
    cached = sorted(cache_dir.glob(f"{stem}-*.png"))
    if cached:
        return "CACHED", cached[-1]
    cmd = [
        "codex-image-latest", "edit",
        "--image", str(src_path),
        "--prompt", prompt,
        "--out", str(cache_dir),
        "--name", stem,
        "--model", model,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    if res.returncode != 0:
        if any(tok in combined for tok in ("401", "403", "429", "Unauthorized", "rate_limit", "quota")):
            return f"FATAL_QUOTA:{combined[:300]}", None
        return f"SKIP_ERR:{combined[:240]}", None
    produced = sorted(cache_dir.glob(f"{stem}-*.png"))
    if not produced:
        return "NO_OUTPUT", None
    return "OK", produced[-1]


def save_800_rgb(png_path: Path, dst_jpg: Path):
    im = Image.open(png_path).convert("RGB")
    im.thumbnail((800, 800), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (800, 800), (255, 255, 255))
    canvas.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
    canvas.save(dst_jpg, format="JPEG", quality=92, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-ai-edits", type=int, default=40)
    ap.add_argument("--model", default="gpt-image-2.6-sunburst")
    ap.add_argument("--prefix", default="", help="Only scan files matching prefix")
    args = ap.parse_args()

    curated = json.loads(CURATED_PATH.read_text(encoding="utf-8"))
    prod_files = sorted(PROD_DIR.glob(f"{args.prefix}*.jpg"))
    prod_by_fname = {Path(p["image"]).name: p for p in curated}

    print(f"🔍 Step 3.1: Running Swift Vision CJK BBox OCR across {len(prod_files)} product images...")
    hits = scan_cjk_boxes(prod_files)
    print(f"   Found {len(hits)} images with CJK/1688 text overlays.")

    center_priority = []
    outer_only = []
    for fname, boxes in hits.items():
        if all(is_outer_margin_box(b) for b in boxes):
            outer_only.append((fname, boxes))
        else:
            p = prod_by_fname.get(fname, {})
            pri = 0 if p.get("source_store") == "jieyangbochuang" else 1
            center_priority.append((pri, fname, boxes))

    center_priority.sort(key=lambda x: (x[0], x[1]))
    print(f"   Outer-only CJK images: {len(outer_only)} | Overlapping/center CJK images: {len(center_priority)}")

    # Layer 1: Clean outer-only margin images via Pillow
    for fname, boxes in outer_only:
        patch_boxes_pillow(PROD_DIR / fname, boxes, pad_px=14)
    print(f"✅ Layer 1: Cleaned {len(outer_only)} outer-margin/corner images via Pillow.")

    # Layer 2: Targeted codex-image-latest translation/cleanup on center/hero images
    ai_ok = 0
    ai_skipped = 0
    quota_halted = False
    target_heroes = center_priority[: args.max_ai_edits]
    print(f"🎨 Layer 2: Running up to {len(target_heroes)} targeted codex-image-latest edits (model={args.model})...")
    for _, fname, _ in target_heroes:
        src = PROD_DIR / fname
        prompt = (
            "Translate ALL Chinese characters, labels, and spec callouts in this product photo into concise, natural "
            "commercial English (or cleanly remove promotional banners, price tags, and 1688 watermarks). "
            "Keep the exact cutlery, utensils, or tableware product, shape, color, and material completely unchanged "
            "on a crisp clean commercial white studio e-commerce background. Zero Chinese characters anywhere."
        )
        status, out_png = run_codex_edit(src, prompt, CACHE_DIR, args.model)
        if status.startswith("FATAL_QUOTA:"):
            print(f"🛑 Fail-fast on {fname}: {status}")
            quota_halted = True
            break
        if out_png is not None:
            save_800_rgb(out_png, src)
            ai_ok += 1
            print(f"  ✅ AI localized ({ai_ok}/{len(target_heroes)}): {fname} [{status}]")
        else:
            ai_skipped += 1
            print(f"  ⚠️ Skipped {fname}: {status[:120]}")

    # Layer 3: Re-scan ALL product images and sweep any remaining CJK bboxes cleanly
    sweep_fixed = 0
    for pass_num in range(1, 5):
        rem = scan_cjk_boxes(prod_files)
        if not rem:
            print(f"✨ Pass {pass_num}: 0 remaining CJK detections across all {len(prod_files)} images!")
            break
        print(f"🧹 Layer 3 Pass {pass_num}: Patching {len(rem)} remaining images with CJK bounding boxes...")
        for fname, boxes in rem.items():
            patch_boxes_pillow(PROD_DIR / fname, boxes, pad_px=16 + pass_num * 4)
            sweep_fixed += 1

    final_rem = scan_cjk_boxes(prod_files)
    AUDIT_JSON.write_text(json.dumps({
        "total_images": len(prod_files),
        "initial_cjk_hits": len(hits),
        "layer1_outer_cleaned": len(outer_only),
        "layer2_ai_translated": ai_ok,
        "layer2_ai_skipped": ai_skipped,
        "quota_halted": quota_halted,
        "layer3_sweep_ops": sweep_fixed,
        "remaining_cjk": list(final_rem.keys()),
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✅ Localization summary written to {AUDIT_JSON} (remaining_cjk={len(final_rem)})")


if __name__ == "__main__":
    main()
