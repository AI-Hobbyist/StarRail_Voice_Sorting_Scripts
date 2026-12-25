# StarRail Voice Sorting Scripts

从星穹铁道的本地 PCK 和仓库中的四语索引，直接导出 FLAC 及同名 UTF-8 台本。按语言、角色或 NPC 和语音类型分目录。

请运行仓库根目录的 `Voice_Sorting.py` 整理语音。`libs/` 存放脚本依赖，复制脚本时请保留该目录。

语音和整理索引只支持 XLSX。`Indexs` 中的语音表按顺序使用“语音键、角色、语音路径、语音文本、是否为战斗语音”作为表头。语音键为文本，保留前导零。战斗标记为 Excel 布尔值。`Data/Sorted.xlsx` 使用“台本文件名、相对目录”两列。请保留表头及列序。

## 安装与运行

在 Windows 上使用 Python 3.10 或更高版本。脚本使用 openpyxl 和 tqdm。解码与转码调用仓库 `tools` 下的 vgmstream 和 FFmpeg。统计与合并工具的依赖也列在 requirements.txt 中。

```powershell
python -m pip install openpyxl tqdm
python .\Voice_Sorting.py --pck-dir ".\test_pck" --lang CHS EN JP KR --output ".\Data\acceptance" -j 12
```

| 参数 | 用法 |
|---|---|
| `--pck-dir`、`--audio` | 必填。递归扫描指定目录中的 .pck，支持直接传入单语言文件夹或下载根目录。 |
| `--lang` | 仅支持 CHS、EN、JP、KR，用空格分隔。省略时自动识别目录。平铺且无语言标识的目录必须指定一种语言。 |
| `--output`、`-o` | 必填。不同版本请使用不同输出目录。 |
| `--jobs`、`-j` | 正整数，默认使用 CPU 逻辑核心数。脚本不设上限，实际并发受系统资源限制。 |

语言目录可使用 `Chinese(PRC)`、`English`、`Japanese`、`Korean` 或索引语言代码。仅处理选定语言目录中的 PCK。没有语言标记的同级公共包会被排除。

## 已导出文件的整理

首次成功导出到每个语言目录后，脚本将新台本的实际相对目录补入 `Data/Sorted.xlsx`，保留已有修正，并在该语言目录写入 `.sorted-indexed`。续跑不会重复记录。手动将 `？？？` 下的同名音频和 LAB 一起移到正确角色目录后，执行以下命令。`--root` 与导出时的 `--output` 相同，语言目录为 `中文 - Chinese`。

```powershell
python .\Voice_Sorting.py classify --root "D:\Voices" --lang CHS
python .\Voice_Sorting.py index --root "D:\Voices" --lang CHS
```

- `classify` 可单独执行，只对角色目录直属的 LAB 和同名 FLAC 或 WAV 分子目录。保留当前角色、已有子目录和文件内容。音频缺失、同时存在两种音频或目标已存在时静默跳过。结束时汇总已完成的配对数和已跳过的台本数，无需移动的普通台词不计入这两项。
- `classify` 优先采用当前语言正式索引的战斗标记，再按完整 LAB 文件名复用 `Data/Sorted.xlsx` 中角色名之后的子目录，包括自定义多级目录。仅记录角色名时继续按文件名和台词分类。战斗目录只由正式索引指定。
- `index` 可单独执行，递归扫描该语言的 LAB，把文件名和相对目录更新到整理索引，供后续导出及二次分类复用。未扫描到的旧记录保留，同一文件名出现在多个目录时跳过并报告。
- 两个子命令都只需根目录和一种语言，不读取 PCK，不转码。只改了角色且不需要分子目录时，直接运行 `index`。
- 两个命令分阶段显示进度。扫描 LAB 和读取工作簿时显示累计条数和速度，分类、合并及写入时显示百分比。没有新增或修改时，`index` 跳过写入。

## 整理规则

`Indexs/CHS.xlsx`、`EN.xlsx`、`JP.xlsx` 和 `KR.xlsx` 的每条记录使用 `name`（角色名）、`path`（不含扩展名的语音文件名）、`text`（原始台词）和 `battle`（布尔值）。整理时按 `name` 分配角色，清理 `text` 后写入同名 LAB。

- 普通语音使用索引键匹配外部 WEM。战斗语音按 `path` 末尾的 MediaID 匹配 PCK 媒体表与内嵌 BNK。只找到预加载片段时记录日志并跳过。同一 ID 有冲突的完整音频时停止并报告来源。
- 正常整理在增量核对前扫描当前语言的 `#Unknown`、`？？`、`？？？`。能确定角色时，将音频和同名 LAB 一起移到对应角色目录，保留原有子目录和文件名，直接覆盖目标同名文件。即使本次 PCK 不含这条语音，也会迁移已有成品。缺少配对、文件名有歧义或角色仍未知时保留原文件。
- 沿用 `Data/Sorted.xlsx` 中已明确的角色修正。上述三个占位目录不再覆盖索引中的已知角色。增量核对复用角色目录下唯一匹配的已有台本路径。输出名使用索引中的 `path`，同目录重名时追加双下划线与索引键。普通台词直接放入角色目录。
- 四语共用 [Data/CharacterMap.json](Data/CharacterMap.json)。在 JSON 对象中添加 `"misha": "米沙"` 这样的条目，下一次正常整理即生效。键为完整英文代号，不区分大小写，值为角色目录名。删除条目即可停用该映射，已移出的文件不会自动移回。
- 仅在索引角色为 `#Unknown`、`？？` 或 `？？？` 时按单标识文件名推断，人工指定的已知角色优先。迁移与新导出共用结果，不改写语音索引。例如 `chapter3_4_misha_159_2` 命中 `misha`，数字后缀不参与识别。`side2_yunli_guyun_118`、`vo_syss_cyrene_05_01_cyrene_125` 等双标识、重复标识或无法确认结构的文件不使用映射。文件名代号只提供归类线索，不能保证实际发声人。
- 分类按下表从上到下匹配。每对文件直接写入最终目录，不需要额外运行二次整理脚本。

| 角色下的子目录 | 判断条件 |
|---|---|
| 战斗语音 - Battle | `battle=true` 优先。为 false 时不会因 battle、life 字样或旧路由归入战斗。 |
| 其它语音 - Others | 清理后仅有符号、标点或空白 |
| 众人对话 - Together | 文件名含 together 或已有对应路由 |
| 多人对话 - Conversation | 文件名含 fetter、台词含角色名加冒号，或已有对应路由 |
| 带变量语音 - Placeholder | 含 `{NICKNAME}`、`{M#…}`、`{F#…}`、`{TEXTJOIN#…}` 等占位符 |
| 怪物语音 - Monster | 文件名含 monster 或已有对应路由 |

整理前去除颜色、字号、斜体、unbreak 等标签。删除 HTML 注音旁注及星铁 `{RUBY_B#注音}正文{RUBY_E#}` 的注音标记，保留正文。原始语音索引不变。

## 进度与续跑

- 每批最多 256 条。多进程提取 WEM、解码和 FLAC 等级 12 转码。扫描、核对输出、解包、转码和整理有独立的 tqdm 进度条。
- 输出目录的 `.wem-*` 为临时目录。转码成功后删除对应的临时 WEM 和 WAV，正常退出时清理临时目录。
- 相同输出路径已有 FLAC 通过文件头和大小基本检查，且台本与清理结果一致时跳过。若旧台本与原始索引一致且只需去标签，则只更新台本。此检查不验证全部音频数据。
- `sort.log` 追加每批进度、分类统计、预加载片段、台本清理内容及错误。各语言的 `*_missing.json` 保存未匹配的索引键。使用少量 PCK 测试时未匹配数会较多。

## 生成数据统计

独立工具 `7_Statistics.py` 目前统计 WAV 数据集。新整理脚本输出 FLAC，请勿用此工具核对 FLAC 的文件数与时长。

```powershell
python .\7_Statistics.py -l CHS `
  --game "StarRail" `
  --version "4.4"
```

输出：

```text
StarRail_4.4_数据统计.xlsx
```

常用参数：

- `--dataset`：数据集目录，默认 `Data/second_sorted`。
- `--template`：统计模板 XLSX，默认 `数据统计_模板.xlsx`。
- `--game`、`--version`：游戏名与版本号，用于输出文件名。
- `--stats-dir`：指定统计 XLSX 输出目录。
- `--dry-run`：仅打印输出路径，不写入文件。

## 合并上级索引 XLSX

将上级索引目录的同语言 XLSX 合并，并输出到本项目 `Indexs/`：

```powershell
python .\6_Merge_Language_Xlsx.py `
  --source-index-dir "..\Indexs" `
  --output-dir ".\Indexs" `
  --languages CHS EN JP KR
```

合并器只接受上述五列表头。按照文件名顺序读入各语种的工作簿，保留已有索引中未出现的语音键，同键以最后读入的内容为准。

## 相关资料

[星穹铁道语音包下发规则](docs/sr_audio_dispatch.md)
