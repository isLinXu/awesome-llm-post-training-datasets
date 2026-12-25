#!/usr/bin/env python3
"""Read-only triage helper for pending candidates in datasets-candidates.yaml.

Categorizes pending_review entries into high-signal, probable third-party
reuploads/derivatives, low-signal/unlicensed noise, and scope-check items
without modifying canonical datasets or blocklists.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "datasets-candidates.yaml"

MIRROR_KEYWORDS = (
    "tulu-3",
    "tulu_3",
    "nemotron-sft-instruction-following",
    "opencodeinstruct",
    "openmathinstruct",
    "dapo-math",
    "deepscaler",
    "big-math",
    "swe-gym",
    "r2e-gym",
    "xlam-function-calling",
    "toolace",
    "helpsteer",
    "dolci-instruct",
    "smoltalk2",
)
OFFICIAL_ORGS = {
    "nvidia",
    "allenai",
    "bytedtsinghua-sia",
    "synthlabsai",
    "salesforce",
    "agentica-org",
    "huggingfaceh4",
    "huggingfacem4",
    "openbmb",
    "zai-org",
    "coherelabs",
}
SCOPE_CHECK_KEYWORDS = (
    "caption",
    "tts",
    "text-to-speech",
    "speech-synthesis",
    "text-to-image",
    "image-edit",
    "image-to-image",
    "video-generation",
    "medical",
    "clinical",
    "radiology",
    "remote-sensing",
    "satellite",
    "music-generation",
)


def is_probable_reupload(repo_id: str) -> bool:
    parts = repo_id.lower().split("/", 1)
    org = parts[0]
    if org in OFFICIAL_ORGS:
        return False
    return any(keyword in repo_id.lower() for keyword in MIRROR_KEYWORDS)


def scope_flags(candidate: dict[str, Any]) -> list[str]:
    meta = candidate.get("metadata") or {}
    tags = meta.get("tags") or []
    blob = (candidate.get("repo_id", "") + " " + " ".join(str(t) for t in tags)).lower()
    return [kw for kw in SCOPE_CHECK_KEYWORDS if kw in blob]


def triage(
    candidates: list[dict[str, Any]],
    min_downloads: int = 1000,
    min_likes: int = 10,
) -> dict[str, list[dict[str, Any]]]:
    pending = [item for item in candidates if item.get("status") == "pending_review"]
    high_signal: list[dict[str, Any]] = []
    probable_reuploads: list[dict[str, Any]] = []
    scope_review: list[dict[str, Any]] = []
    low_signal: list[dict[str, Any]] = []
    normal: list[dict[str, Any]] = []

    for item in pending:
        repo_id = str(item.get("repo_id") or "")
        meta = item.get("metadata") or {}
        downloads = int(meta.get("downloads") or 0)
        likes = int(meta.get("likes") or 0)
        license_info = meta.get("license")
        row = {
            "repo_id": repo_id,
            "category": item.get("suggested_category"),
            "score": item.get("score"),
            "downloads": downloads,
            "likes": likes,
            "license": license_info,
            "url": item.get("url") or f"https://huggingface.co/datasets/{repo_id}",
        }
        flags = scope_flags(item)
        if flags:
            row["scope_flags"] = flags
            scope_review.append(row)
        elif is_probable_reupload(repo_id):
            probable_reuploads.append(row)
        elif downloads >= min_downloads or likes >= min_likes:
            high_signal.append(row)
        elif likes == 0 and (downloads < 100 or license_info is None):
            low_signal.append(row)
        else:
            normal.append(row)

    sort_key = lambda row: (-row["downloads"], -row["likes"], row["repo_id"])
    for bucket in (high_signal, probable_reuploads, scope_review, low_signal, normal):
        bucket.sort(key=sort_key)

    return {
        "high_signal": high_signal,
        "scope_review": scope_review,
        "probable_reuploads": probable_reuploads,
        "low_signal": low_signal,
        "normal": normal,
    }


def render_markdown(buckets: dict[str, list[dict[str, Any]]], top: int) -> str:
    total = sum(len(rows) for rows in buckets.values())
    lines = [
        "# 待审核候选分诊报告（只读）",
        "",
        f"> 待审核总计：**{total}** 条（高信号 `{len(buckets['high_signal'])}` / 范围待复核 `{len(buckets['scope_review'])}` / 疑似第三方转存或派生 `{len(buckets['probable_reuploads'])}` / 低信号或无许可 `{len(buckets['low_signal'])}` / 其余 `{len(buckets['normal'])}`）。",
        "",
        "## 高信号优先复核",
        "",
        "| 仓库 | 建议分类 | Downloads | Likes | HF 许可 |",
        "|---|---|---:|---:|---|",
    ]
    for row in buckets["high_signal"][:top]:
        lic = row["license"] if row["license"] is not None else "—"
        lines.append(f"| [`{row['repo_id']}`]({row['url']}) | `{row['category']}` | {row['downloads']:,} | {row['likes']:,} | `{lic}` |")
    lines += ["", "## 范围边界待确认", ""]
    if not buckets["scope_review"]:
        lines.append("_无。_")
    else:
        lines += ["| 仓库 | 命中信号 | Downloads | HF 许可 |", "|---|---|---:|---|"]
        for row in buckets["scope_review"][:top]:
            lic = row["license"] if row["license"] is not None else "—"
            lines.append(f"| [`{row['repo_id']}`]({row['url']}) | {', '.join(row['scope_flags'])} | {row['downloads']:,} | `{lic}` |")
    lines += ["", "## 疑似第三方转存／派生（谨慎重复收录）", ""]
    if not buckets["probable_reuploads"]:
        lines.append("_无。_")
    else:
        lines += ["| 仓库 | Downloads | Likes | HF 许可 |", "|---|---:|---:|---|"]
        for row in buckets["probable_reuploads"][:top]:
            lic = row["license"] if row["license"] is not None else "—"
            lines.append(f"| [`{row['repo_id']}`]({row['url']}) | {row['downloads']:,} | {row['likes']:,} | `{lic}` |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=CANDIDATES)
    parser.add_argument("--min-downloads", type=int, default=1000)
    parser.add_argument("--min-likes", type=int, default=10)
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    doc = yaml.safe_load(args.candidates.read_text(encoding="utf-8")) or {}
    buckets = triage(doc.get("candidates") or [], args.min_downloads, args.min_likes)
    if args.json:
        summary = {
            "counts": {name: len(rows) for name, rows in buckets.items()},
            "buckets": buckets,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(buckets, args.top))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
