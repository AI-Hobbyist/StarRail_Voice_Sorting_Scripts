"""Export indexed Star Rail PCK voices as FLAC + UTF-8 LAB pairs."""

import argparse
import html
import json
import logging
import re
import struct
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from functools import partial
from multiprocessing import Pool
from os import cpu_count
from pathlib import Path

from tqdm import tqdm

from libs import sorted_index
from libs.index_xlsx import read_voices

logger = logging.getLogger(__name__)
progress = partial(tqdm, file=sys.stdout, dynamic_ncols=True)
ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / "tools"
LANG = {
    "CHS": "中文 - Chinese",
    "EN": "英语 - English",
    "JP": "日语 - Japanese",
    "KR": "韩语 - Korean",
}
ALIASES = {
    "CHS": ("chs", "chinese", "chinese(prc)", "chinese (prc)"),
    "EN": ("en", "english", "english(us)", "english (us)"),
    "JP": ("jp", "japanese"),
    "KR": ("kr", "korean"),
}
BATTLE = "战斗语音 - Battle"
OTHERS = "其它语音 - Others"
TOGETHER = "众人对话 - Together"
CONVERSATION = "多人对话 - Conversation"
PLACEHOLDER = "带变量语音 - Placeholder"
MONSTER = "怪物语音 - Monster"
BATCH = 256
UNKNOWN_SPEAKERS = ("#Unknown", "？？", "？？？")
SINGLE_SPEAKER_PATH = re.compile(
    r"(?:chapter(?:finality\d+|fate|\d+)_(?:\d+|Ag\d+)"
    r"|companion\d+|archive|side(?:\d+|X)_(?:ld\d+|tp|hzzy|Ag\d+)"
    r"|vo_ambient_w\d+_(?:v\d+_)?(?:greeting|talk))"
    r"_([a-z][a-z0-9]*)_\d+(?:_\d+)?(?:_f|_m|_together|_calm)?",
    re.IGNORECASE,
)
VARIABLE = re.compile(r"\{[^{}]+\}|%(?:\d+\$)?[sdif]|\$[A-Za-z_]\w*")
MARKUP = re.compile(
    r"</?(?:color|size|ruby|rt|i|b|u|s|strong|em|span|font|unbreak)(?:[=\s][^>]*)?/?>",
    re.IGNORECASE,
)
BREAK = re.compile(r"<br\s*/?>", re.IGNORECASE)
RUBY = re.compile(r"<ruby(?:\s[^>]*)?>(.*?)</ruby\s*>", re.IGNORECASE | re.DOTALL)
ANNOTATION = re.compile(r"<(rt|rp)(?:\s[^>]*)?>.*?</\1\s*>", re.IGNORECASE | re.DOTALL)


def clean_text(text):
    text = html.unescape(text)
    text = re.sub(r"\{RUBY_[BE]#[^{}]*\}", "", text)
    text = text.replace("\\n", "\n")
    text = RUBY.sub(lambda match: ANNOTATION.sub("", match[1]).strip(), text)
    text = ANNOTATION.sub("", text)
    return MARKUP.sub("", BREAK.sub("\n", text))


def resolve_speaker(row, routes, stem):
    route = routes.get(stem + ".lab", "").replace("\\", "/")
    corrected, _, manual = route.partition("/")
    name = clean_text(row["name"]).strip()
    if corrected in UNKNOWN_SPEAKERS and known_speaker(name):
        corrected = ""
    return safe_name(corrected or name or "#Unknown"), manual


def known_speaker(name):
    return bool(name and name not in UNKNOWN_SPEAKERS and not VARIABLE.search(name))


def read_character_map():
    path = ROOT / "Data" / "CharacterMap.json"
    entries = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(entries, dict):
        raise TypeError(f"{path} 应为标识到角色名的 JSON 对象")
    mapping = {}
    for token, name in entries.items():
        if (
            not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", token)
            or token.lower() in mapping
            or not isinstance(name, str)
            or not known_speaker(name)
            or name != name.strip()
            or safe_name(name) != name
        ):
            raise ValueError(f"{path} 中的角色映射无效：{token!r} -> {name!r}")
        mapping[token.lower()] = name
    return mapping


def apply_character_map(records, mapping):
    # Resolve once so migration and incremental export agree on the same folder.
    for row in records.values():
        if row["name"] not in UNKNOWN_SPEAKERS:
            continue
        match = SINGLE_SPEAKER_PATH.fullmatch(row["path"])
        if match and (name := mapping.get(match[1].lower())):
            row["name"] = name


def destination(row, routes, key=None):
    stem = sorted_index.routed_stem(safe_name(row["path"]), key, routes)
    speaker, manual = resolve_speaker(row, routes, stem)
    label = clean_text(row["text"])
    name = stem.casefold()
    if not isinstance(row["battle"], bool):
        raise TypeError(f"Invalid battle flag for {stem}")
    if row["battle"]:
        group = BATTLE
    elif not any(ch.isalnum() for ch in label):
        group = OTHERS
    elif manual == TOGETHER or "together" in name:
        group = TOGETHER
    elif (
        manual == CONVERSATION
        or "fetter" in name
        or speaker + "：" in label
        or speaker + ":" in label
    ):
        group = CONVERSATION
    elif VARIABLE.search(label):
        group = PLACEHOLDER
    elif manual == MONSTER or "monster" in name:
        group = MONSTER
    else:
        group = ""
    return Path(speaker) / group / (stem + ".wem")


def safe_name(name):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).rstrip(" .")
    if not name:
        raise ValueError("Empty or unsafe speaker name")
    if re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?", name, re.IGNORECASE):
        name = "_" + name
    return name


def read_exact(stream, size):
    data = stream.read(size)
    if len(data) != size:
        raise ValueError(f"Short read in {stream.name}")
    return data


def bank_media(stream, start, length, wanted):
    stream.seek(start)
    end = start + length
    entries = []
    payload = None
    while stream.tell() < end:
        tag, size = struct.unpack("<4sI", read_exact(stream, 8))
        stop = stream.tell() + size
        if stop > end:
            raise ValueError(f"Invalid BNK chunk in {stream.name}")
        if tag == b"DIDX":
            entries = list(struct.iter_unpack("<3I", read_exact(stream, size)))
        elif tag == b"DATA":
            payload = stream.tell(), size
        stream.seek(stop)
    for media, offset, size in entries:
        if media in wanted:
            if not payload or offset + size > payload[1]:
                raise ValueError(f"Invalid bank media {media} in {stream.name}")
            for key in wanted[media]:
                yield key, payload[0] + offset, size


def folder_language(value):
    for code, names in ALIASES.items():
        if value.casefold() in names:
            return code
    return value.upper()


def language_table(data):
    (count,) = struct.unpack_from("<I", data)
    result = {}
    for i in range(count):
        offset, number = struct.unpack_from("<II", data, 4 + 8 * i)
        raw = data[offset:]
        if raw[1:2] == b"\0":
            name = raw[: len(raw) // 2 * 2].decode("utf-16-le").split("\0", 1)[0]
        else:
            name = raw.split(b"\0", 1)[0].decode("utf8")
        result[number] = folder_language(name)
    return result


def entries(stream, length, external=False):
    if not length:
        return
    (count,) = struct.unpack("<I", read_exact(stream, 4))
    if not count and length == 4:
        return
    if not count or length - 4 not in (count * 20, count * 24):
        raise ValueError(f"Invalid Wwise index in {stream.name}")
    fmt = "<5I" if length - 4 == count * 20 else ("<Q4I" if external else "<IIQII")
    for number, block, size, offset, lang in struct.iter_unpack(
        fmt, read_exact(stream, length - 4)
    ):
        yield number, (block or 1) * offset, size, lang


def locations(pack, external, media, lang):
    length = pack.stat().st_size
    with pack.open("rb") as stream:
        magic, size, version, langs, banks, sounds = struct.unpack(
            "<4s5I", read_exact(stream, 24)
        )
        if magic != b"AKPK" or version != 1 or size + 8 > length:
            raise ValueError(f"Unsupported Wwise PCK: {pack}")
        ext = 0
        if size > 16 + langs + banks + sounds:
            (ext,) = struct.unpack("<I", read_exact(stream, 4))
        if stream.tell() + langs + banks + sounds + ext != size + 8:
            raise ValueError(f"Invalid PCK header size in {pack}")
        names = language_table(read_exact(stream, langs)) if langs else {}
        bank_entries = list(entries(stream, banks))
        for section, lookup in [(sounds, media), (ext, external)]:
            for number, pos, n, code in entries(stream, section, lookup is external):
                if names.get(code) in LANG and names[code] != lang:
                    continue
                if pos + n > length:
                    raise ValueError(f"Invalid media bounds in {pack}")
                for key in lookup.get(number, ()):
                    yield key, pos, n
        for _, pos, n, code in bank_entries:
            if names.get(code) in LANG and names[code] != lang:
                continue
            if pos + n > length:
                raise ValueError(f"Invalid BNK bounds in {pack}")
            yield from bank_media(stream, pos, n, media)


def inputs(parser, folder, requested):
    packs = sorted(folder.rglob("*.pck"))
    if not packs:
        parser.error(f"目录下未找到 PCK：{folder}")
    grouped = defaultdict(list)
    for pack in packs:
        parts = [folder.name, *pack.relative_to(folder).parent.parts]
        code = next(
            (
                folder_language(part)
                for part in reversed(parts)
                if folder_language(part) in LANG
            ),
            None,
        )
        grouped[code].append(pack)
    selected = list(
        dict.fromkeys(requested or [code for code in LANG if code in grouped])
    )
    if not selected:
        parser.error("无法从目录名识别语言，请用 --lang 指定一种语言")
    if not any(code in grouped for code in LANG):
        if len(selected) != 1:
            parser.error("平铺目录只能指定一种语言")
        grouped[selected[0]] = grouped[None]
    for code in selected:
        if not grouped[code]:
            parser.error(f"未找到 {code} 语言目录或 PCK")
    return {code: grouped[code] for code in selected}


def plan(packs, records, lang):
    external = defaultdict(list)
    media = defaultdict(list)
    for key, row in records.items():
        if not re.fullmatch(r"[\w.-]+", key):
            raise ValueError(f"Invalid index key: {key}")
        if row["battle"]:
            match = re.search(r"_(\d+)$", row["path"])
            if not match:
                raise ValueError(f"Missing battle MediaID: {key}")
            media[int(match[1])].append(key)
        else:
            external[int(key, 16)].append(key)
    found = {}
    fragments = set()
    for pack in progress(packs, desc=f"{lang} 扫描 PCK", unit="包"):
        with pack.open("rb") as source:
            for key, pos, size in locations(pack, external, media, lang):
                # SoundBanks can contain just the beginning of a streamed RIFF.
                source.seek(pos)
                magic, length, kind = struct.unpack("<4sI4s", read_exact(source, 12))
                if magic != b"RIFF" or kind != b"WAVE":
                    raise ValueError(f"Invalid WEM {key} in {pack}")
                if size < length + 8:
                    fragments.add(key)
                    continue
                if key in found:
                    previous, start, n = found[key]
                    with previous.open("rb") as left:
                        left.seek(start)
                        source.seek(pos)
                        if n != size or read_exact(left, n) != read_exact(source, size):
                            raise ValueError(
                                f"Conflicting complete WEM {key} in {previous} and {pack}"
                            )
                found[key] = pack, pos, size
    for key in sorted(fragments - found.keys()):
        logger.info("%s 仅有预加载片段，跳过 %s", lang, key)
    return found


def extract(task):
    pack, items, temp = task
    with pack.open("rb") as stream:
        for pos, size, key in sorted(items):
            stream.seek(pos)
            data = read_exact(stream, size)
            if not data.startswith(b"RIFF"):
                raise ValueError(f"Invalid WEM {key} in {pack}")
            (temp / (key + ".wem")).write_bytes(data)
    return len(items)


def run_tool(args, temp):
    result = subprocess.run(
        args, check=False, cwd=temp, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    if result.returncode:
        raise RuntimeError(f"{args}: {result.stderr.decode(errors='replace')[-1000:]}")


def convert(task):
    key, temp = task
    wem = key + ".wem"
    wav = key + ".wav"
    flac = key + ".flac"
    run_tool([TOOLS / "vgmstream-cli.exe", "-i", "-o", wav, wem], temp)
    run_tool(
        [
            TOOLS / "ffmpeg.exe",
            "-nostdin",
            "-v",
            "error",
            "-i",
            wav,
            "-c:a",
            "flac",
            "-compression_level",
            "12",
            "-threads",
            "1",
            flac,
        ],
        temp,
    )
    with (temp / flac).open("rb") as stream:
        if read_exact(stream, 4) != b"fLaC" or (temp / flac).stat().st_size <= 42:
            raise ValueError(f"Invalid FLAC for {key}")
    (temp / wem).unlink()
    (temp / wav).unlink()
    return key


def write_lab(key, original, target, temp):
    text = clean_text(original)
    lab = target.with_suffix(".lab")
    staged = temp / (key + ".lab")
    staged.write_bytes(text.encode("utf-8"))
    staged.replace(lab)
    if text != original:
        logger.info(
            "清理标签 ID=%s 文件=%s 原文=%r 清理后=%r", key, lab, original, text
        )


def organize(key, text, target, temp):
    flac = key + ".flac"
    target.parent.mkdir(parents=True, exist_ok=True)
    (temp / flac).replace(target.with_suffix(".flac"))
    write_lab(key, text, target, temp)


def move_pair(audio, lab, target, temp):
    target.parent.mkdir(parents=True, exist_ok=True)
    dest_audio = target.with_suffix(audio.suffix)
    backup = temp / "previous-audio"
    if dest_audio.is_file():
        dest_audio.replace(backup)
    try:
        audio.replace(dest_audio)
        try:
            lab.replace(target)
        except OSError:
            dest_audio.replace(audio)
            raise
    except OSError:
        if backup.exists():
            backup.replace(dest_audio)
        raise
    backup.unlink(missing_ok=True)


def migrate_speakers(folder, records, routes, temp):
    """Keep the original relative path below the speaker, including custom groups."""
    existing = {}
    if not folder.is_dir():
        return existing

    by_stem = defaultdict(list)
    for key, row in records.items():
        by_stem[safe_name(row["path"])].append(key)

    moved = skipped = 0
    for unknown in UNKNOWN_SPEAKERS:
        for lab in sorted((folder / unknown).rglob("*.lab")):
            stem, sep, key = lab.stem.rpartition("__")
            if not sep or key not in by_stem.get(stem, ()):
                keys = by_stem.get(lab.stem, ())
                if len(keys) != 1:
                    skipped += 1
                    continue
                key = keys[0]
            speaker, _ = resolve_speaker(records[key], routes, lab.stem)
            if not known_speaker(speaker):
                continue
            audio = [lab.with_suffix(ext) for ext in (".flac", ".wav")]
            sources = [path for path in audio if path.is_file()]
            if len(sources) != 1:
                skipped += 1
                continue
            target = folder / speaker / lab.relative_to(folder / unknown)
            move_pair(sources[0], lab, target, temp)
            moved += 1
            logger.info("迁移 %s -> %s", lab, target)

    # Reuse custom subdirectories on later runs, even after the source is gone.
    for lab in folder.rglob("*.lab"):
        relative = lab.relative_to(folder)
        if len(relative.parts) < 2 or relative.parts[0] in UNKNOWN_SPEAKERS:
            continue
        identity = (relative.parts[0], lab.stem)
        existing[identity] = (
            None if identity in existing else relative.with_suffix(".wem")
        )
    summary = f"{folder.name} 已知角色迁移 {moved} 对，无法唯一匹配或配对 {skipped} 条"
    print(summary, flush=True)
    logger.info(summary)
    return existing


def export(found, output, records, pool, lang, temp, routes):
    existing_paths = migrate_speakers(output / LANG[lang], records, routes, temp)
    missing = sorted(records.keys() - found.keys())
    report = output / f"{lang}_missing.json"
    report.write_text(json.dumps(missing, indent=2) + "\n", encoding="utf8")
    jobs = []
    counts = Counter()
    updated = 0
    used = set()
    for key in progress(sorted(found), desc=f"{lang} 核对输出", unit="条"):
        row = records[key]
        relative = destination(row, routes, key)
        speaker, stem = relative.parts[0], relative.stem
        relative = (
            existing_paths.get((speaker, f"{stem}__{key}"))
            or existing_paths.get((speaker, stem))
            or relative
        )
        target = output / LANG[lang] / relative
        counts[relative.parent.name if len(relative.parts) == 3 else "普通语音"] += 1
        if target in used:
            target = target.with_stem(f"{target.stem}__{key}")
            if target in used:
                raise ValueError(f"Duplicate output name: {target}")
        used.add(target)
        flac = target.with_suffix(".flac")
        lab = target.with_suffix(".lab")
        if flac.is_file() and flac.stat().st_size > 42 and lab.is_file():
            with flac.open("rb") as stream:
                if stream.read(4) == b"fLaC":
                    existing = lab.read_bytes()
                    if existing == clean_text(row["text"]).encode("utf8"):
                        continue
                    if existing == row["text"].encode("utf8"):
                        write_lab(key, row["text"], target, temp)
                        updated += 1
                        continue
        jobs.append((key, row["text"], target))
    summary = (
        f"{lang} 匹配 {len(found)}，缺失 {len(missing)}，跳过 {len(found) - len(jobs) - updated}，"
        f"仅更新台本 {updated}，待转码 {len(jobs)}，{dict(counts)}"
    )
    print(summary, flush=True)
    logger.info(summary)
    if not jobs:
        return len(missing)
    options = {"total": len(jobs), "unit": "条"}
    with (
        progress(desc=f"{lang} 解包 WEM", **options) as extracted,
        progress(desc=f"{lang} 转码 FLAC", **options) as encoded,
        progress(desc=f"{lang} 整理 FLAC + LAB", **options) as sorted_files,
    ):
        for first in range(0, len(jobs), BATCH):
            batch = jobs[first : first + BATCH]
            groups = defaultdict(list)
            for key, _, _ in batch:
                pack, pos, size = found[key]
                groups[pack].append((pos, size, key))
            tasks = (
                (p, items[i : i + 16], temp)
                for p, items in groups.items()
                for i in range(0, len(items), 16)
            )
            for n in pool.imap_unordered(extract, tasks):
                extracted.update(n)
            pending = {key: (text, target) for key, text, target in batch}
            for key in pool.imap_unordered(convert, ((k, temp) for k in pending)):
                encoded.update()
                organize(key, *pending[key], temp)
                sorted_files.update()
            logger.info(
                "%s 解包、转码、整理完成 %d/%d", lang, first + len(batch), len(jobs)
            )
    return len(missing)


def read_index(path):
    return read_voices(path, battle=True)


def classify_existing(folder, lang):
    records = read_voices(ROOT / "Indexs" / f"{lang}.xlsx", battle=True, progress=tqdm)
    routes = sorted_index.read_routes(progress=tqdm)
    by_stem = {}
    for key in tqdm(sorted(records), desc="建立文件名索引", unit="条"):
        row = records[key]
        if row["path"]:
            by_stem.setdefault(safe_name(row["path"]), row)

    def group_for(lab):
        stem, separator, key = lab.stem.rpartition("__")
        row = records.get(key) if separator else None
        if not row or not row["path"] or safe_name(row["path"]) != stem:
            row = by_stem.get(lab.stem, {"path": lab.stem, "battle": False})
        if row["battle"]:
            return BATTLE
        route = routes.get(lab.name, "").replace("\\", "/")
        parts = route.split("/")[1:]
        if parts and parts[0].casefold() != BATTLE.casefold():
            if all(part.rstrip(" .") and safe_name(part) == part for part in parts):
                group = Path(*parts)
                if (lab.parent / group).resolve().is_relative_to(lab.parent.resolve()):
                    return group
            tqdm.write(f"忽略无效的整理目录 {lab.name} -> {route}")
        current = dict(
            row, name=lab.parent.name, text=lab.read_text(encoding="utf-8-sig")
        )
        relative = destination(current, {})
        return relative.parts[1] if len(relative.parts) == 3 else ""

    sorted_index.classify(folder, group_for)


def main():
    parser = argparse.ArgumentParser(
        description="星穹铁道 PCK 语音整理，导出 FLAC 和 LAB"
    )
    parser.add_argument(
        "--pck-dir",
        "--audio",
        type=Path,
        help="PCK 文件夹或包含语言子目录的根目录",
    )
    parser.add_argument("--output", "-o", type=Path, help="PCK 导出目录")
    parser.add_argument(
        "--lang",
        nargs="+",
        choices=LANG,
        help="CHS EN JP KR，省略时根据输入目录自动识别",
    )
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=cpu_count() or 1,
        help="并行进程数，默认 CPU 逻辑核心数",
    )
    sorted_index.add_commands(parser, LANG)
    args = parser.parse_args()
    if args.command:
        folder = args.root.resolve() / LANG[args.lang]
        if not folder.is_dir():
            parser.error(f"找不到对应的语言目录 {folder}")
        if args.command == "index":
            sorted_index.record(folder)
        else:
            classify_existing(folder, args.lang)
        return
    if args.pck_dir is None or args.output is None:
        parser.error("导出语音需要 --pck-dir 和 --output")
    if args.jobs < 1:
        parser.error("-j 必须为正整数")
    folder = args.pck_dir.resolve()
    folders = inputs(parser, folder, args.lang)
    output = args.output.resolve()
    routes = sorted_index.read_routes()
    character_map = read_character_map()
    for tool in ("vgmstream-cli.exe", "ffmpeg.exe"):
        if not (TOOLS / tool).is_file():
            parser.error(f"Missing {TOOLS / tool}")
    output.mkdir(parents=True, exist_ok=True)
    logfile = output / "sort.log"
    logging.basicConfig(
        filename=logfile,
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    print(f"进程 {args.jobs}，FLAC 12，日志 {logfile}", flush=True)
    logger.info(
        "开始 语言=%s 进程=%d 输入=%s FLAC=12", list(folders), args.jobs, folder
    )
    missing = 0
    with (
        tempfile.TemporaryDirectory(dir=output, prefix=".wem-") as work,
        Pool(args.jobs) as pool,
    ):
        for lang, packs in folders.items():
            try:
                records = read_index(ROOT / "Indexs" / f"{lang}.xlsx")
                apply_character_map(records, character_map)
                found = plan(packs, records, lang)
                missing += export(
                    found, output, records, pool, lang, Path(work), routes
                )
                sorted_index.record(output / LANG[lang], initial=True, routes=routes)
            except Exception:
                logger.exception("%s 整理失败", lang)
                raise
    logger.info("完成，未匹配 %d 条", missing)
    print(f"完成，未匹配 {missing} 条，详见 *_missing.json。")


if __name__ == "__main__":
    main()
