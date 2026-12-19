"""Incrementally merge single-language Star Rail workbooks by voice key."""

import argparse
from pathlib import Path

from libs.index_xlsx import read_voices, write_voices


def merge_indexes(paths, output):
    merged = read_voices(output, battle=True) if output.exists() else {}
    existing = len(merged)
    updated = 0
    for path in paths:
        for key, row in read_voices(path, battle=True).items():
            if key in merged and merged[key] != row:
                updated += 1
            merged[key] = row
    write_voices(output, merged, battle=True)
    print(
        f"[{output.stem}] {len(paths)} 个文件，原有 {existing:,}，"
        f"新增 {len(merged) - existing:,}，更新 {updated:,} 次，合计 {len(merged):,}，保存到 {output}"
    )


def main():
    parser = argparse.ArgumentParser(
        description="从上级索引目录合并 XLSX 到本项目 Indexs"
    )
    parser.add_argument(
        "--source-index-dir", type=Path, required=True, help="上级索引文件夹"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path(__file__).resolve().parent / "Indexs"
    )
    parser.add_argument(
        "--languages",
        type=str.upper,
        choices=["CHS", "EN", "JP", "KR"],
        nargs="+",
        default=["CHS", "EN", "JP", "KR"],
    )
    args = parser.parse_args()
    source = args.source_index_dir
    if not source.is_dir():
        parser.error(f"找不到上级索引目录 {source}")
    for language in args.languages:
        output = args.output_dir / f"{language}.xlsx"
        inputs = sorted(
            path
            for path in source.glob(f"{language}*.xlsx")
            if path.resolve() != output.resolve()
        )
        if not inputs:
            print(f"[{language}] 未找到输入 XLSX，跳过")
            continue
        merge_indexes(inputs, output)


if __name__ == "__main__":
    main()
