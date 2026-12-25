# JSON 语音索引迁移 · COMPLETED

main 分支。迁移 c92a749 和格式化 558c6a9 已推送。本次提交 Deprecated/ 下六个旧脚本的删除，并同步移除 README.md 中的备份说明。PASS — 现有 Python 脚本未引用这些文件。提交后推送 origin/main，无后续步骤。.codegraph/、本地 XLSX 和 build.log 保持未跟踪。

PASS — 两空格缩进，回读比对全部 372,543 条记录，值、类型和顺序均未变化。无需后续操作。

PASS — 372,543 条记录转换并回读一致，各语言主键唯一，各有 2,528 条战斗语音。四语言 --skip-unpack --dry-run 各匹配两份临时 WAV，未生成整理目录。详见本地 build.log。

没有剩余迁移步骤。未验证完整游戏音频，若需核对实际覆盖率，将音频放入 Data/wav 后运行 python Voice_Sorting.py -l CHS --skip-unpack --dry-run。独立的 XLSX 合并器仍输出 XLSX。

## StarRail 4.5 incremental index - COMPLETED locally
main, local commit only. DO NOT PUSH until 4.7 is complete. Indexs/{CHS,JP,EN,KR}.json plus this record. PASS git diff --check, old values/order preserved and merged JSON read back. 3370 additions per language (56 battle), 386023 total. Existing untracked .codegraph and build.log excluded.
Source and log in Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/generated-4.5 and 3.1/build.log. 2468/2468 battle events each. Four shared himekonova keys with identical text but different avatar forms were deduplicated in memory by mar7th/danheng base character before building. Generator unchanged and may reject those keys again. Old keys always win. Next milestone when requested: merge 4.6 against this local commit, then 4.7 before pushing.

## StarRail 4.6 incremental index - COMPLETED locally
main, local commit only on fe7dbf3. DO NOT PUSH until 4.7 is complete. Indexs/{CHS,JP,EN,KR}.json plus this record. PASS readback, order, all old values, git diff --check. 1715 additions per language including 30 Pearl battle lines. 392883 total. Untracked .codegraph and build.log excluded.
Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/generated-4.6 and 3.1/build.log. PASS 2498/2498 events per language. Same four shared himekonova keys handled in memory as 4.5. Generator unchanged. Next when requested: merge 4.7 against this local commit before pushing.

## StarRail 4.7 incremental index - COMPLETED
main, Indexs/{CHS,JP,EN,KR}.json and this record. PASS readback, all 392883 old values and order, git diff --check. 2094 additions per language including 40 battle, 401259 total. Untracked .codegraph and build.log excluded.
Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/generated-4.7 and 3.1/build.log. PASS 2538/2538 events each. Four shared himekonova keys handled in memory as 4.5, generator unchanged. Push 4.5 fe7dbf3, 4.6 1fc0492 and this 4.7 commit together, verify origin/main. No remaining index work.

## 星铁语音整理升级 — COMPLETED
main。Voice_Sorting.py、requirements.txt、README.md 和本记录。仅接受 --lang CHS EN JP KR，支持自动发现，按 battle 布尔值优先分组，直接输出 FLAC 12 和 LAB。用户提供 test_pck。旧中间目录参数已移除。独立 7_Statistics.py 仍只统计 WAV。
PASS Ruff、401259 条索引分类、24 个 PCK、9957 对输出路径与台本和文件头、22 条解码 PCM 对照、已完成跳过和临时目录清理。仅有预加载片段的 60 个 ID 不导出。工具运行日志在本仓 build.log，核对日志位于同级 Game_Voice_Index_Creator/Index_Creator/ZenlessZeroZone/build.log。样本外的语音未做全量转码。
MANUAL/PENDING 运行 README 的 test_pck 命令，验收 Data/acceptance。原 .codegraph/、build.log、test_pck/ 未跟踪且不提交。提交后推送 origin/main 并核验远端。

## 星穹铁道四字段索引与整理 — COMPLETED
main，生成器 Game_Voice_Index_Creator 的 c21096f 已推送并核验。整理仓库随本记录提交 Voice_Sorting.py、README.md、Indexs/CHS.json、EN.json、JP.json 和 KR.json，推送到 origin/main 后核对远端。原有未跟踪 .codegraph/、build.log 和 test_pck/ 保留。
PASS 以 340a7df 为基准，将 character、file、label 改为 name、path、text，保留布尔值 battle。四语共 401259 条，按 CHS、EN、JP、KR 顺序分别为 100318、100306、100318、100317，每语种 2654 条战斗语音。反向还原四个文件逐字节一致，所有主键、顺序、分类和路径不变。整理脚本 Ruff 格式与静态检查通过，非法战斗标记和缺失 MediaID 的测试通过。
PASS 本地 24 个真实 PCK 导出 9957 对 FLAC 和 LAB，其中 1816 对战斗语音。中、英、日、韩分别导出 2515、2428、2571、2443 对，均与旧版匹配清单、路径及清理后的台本一致。验证全部 FLAC 文件头和样本数，每语种抽检普通及战斗各 1 条，8 条 PCM 与源包一致。已有成品跳过及仅更新台本通过。样本包未匹配的 391302 个键与旧版完全一致，包括只有预加载片段的 60 条。
日志位于同级 Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/index-fields/ 下的 build.log、sorter/build.log、export/build.log 和 export/sort.log。实包验证范围限于 test_pck，未做全量游戏音频转码或人工听审。无待实施项。

## 手动整理和索引迁移 — IN_PROGRESS
用户确认三套整理脚本采用相同的子命令。首次 PCK 导出并分类成功后记录实际目录。手动整理 ？？？ 后可用 index 更新本次扫描到的角色和分类，保留历史记录。classify 单独处理已导出文件。两个子命令只需根目录与语言。
独立功能验证后再将语音索引和整理索引换为带中文表头的 XLSX，验证回读后移除对应 JSON。游戏源数据和诊断报告不改。

### 独立整理命令 — COMPLETED
main，Voice_Sorting.py、sorted_index.py、README.md 和本记录。首次导出按语言补录新文件，手动 index 更新已有记录，classify 只在当前角色目录中移动成对文件。按阶段提交并推送至 origin/main，核验远端后继续 XLSX 迁移。
PASS 中文实包测试副本导出 744 对，保留 75266 条旧目录记录。实测首次写入、手动改目录、原包复用、同名冲突、语言隔离、FLAC/WAV 和缺少配对，Ruff 通过。测试目录未写入正式索引。日志见 Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/index-fields/commands/StarRail 下的 build.log 与 sort.log。原有未跟踪项不提交。

### XLSX 语音与整理索引 — COMPLETED

main，04a5066 的独立命令已发布，生成器 e477c59 已核验。此阶段提交并推送 Voice_Sorting.py、sorted_index.py、index_xlsx.py、6_Merge_Language_Xlsx.py、README.md、四语 Indexs 和 Data/Sorted.xlsx，移除相应 JSON。只读写中文表头 XLSX。每个语音键保留 name、path、text 和布尔型 battle。同语种合并保留历史独有键。
PASS Windows 实测全部 401259 条语音与 75266 条整理记录的键、值及顺序，每语种 2654 条战斗语音。五份索引从 95452745 字节减至 32685841 字节，缩小 65.76%。真实中文 PCK 导出 744 对。测试副本验证首次记录、战斗分类、手动移出 ？？？ 后更新并复用目录、未扫描记录保留、同名冲突、WAV 和多语言隔离。合并工具已验证旧键保留及普通与战斗记录更新。Ruff 和工作簿检查通过。发布时不带测试记录。
日志在生成仓库 Index_Creator/StarRail/3.1/refs/index-fields/xlsx/StarRail 下的 build.log、sort.log、migration.log、style.log、verified.json。此提交推送后核验 origin/main，代码无剩余步骤。原有 .codegraph/、build.log、test_pck/ 不提交。

### 辅助模块移入 libs — IN_PROGRESS

用户要求将依赖与可直接执行的脚本分开。移动 index_xlsx.py 和 sorted_index.py，保留现有入口及命令行参数。整理记录仍使用仓库根目录下的 Data/Sorted.xlsx。

### 依赖目录调整 — COMPLETED

main，Voice_Sorting.py、6_Merge_Language_Xlsx.py、README.md、交接记录及 libs 包。原入口和命令行参数保留，两个辅助模块移入 libs。Data/Sorted.xlsx、Indexs 和 tools 仍在仓库根目录。无正式索引改动。
PASS Windows 从仓库外执行，确认加载本地模块、读取完整中文索引，在隔离副本用真实 PCK 导出两对 FLAC 和 LAB，并验证首次记录、独立 classify、手动 index、保留旧目录记录和写入位置。已核验战斗与普通语音以及合并入口。Ruff 和 git diff --check 通过。日志在生成仓库 Index_Creator/StarRail/3.1/refs/index-fields/libs/StarRail。本提交推送并核验 origin/main，无其他实施步骤。原有未跟踪项保持不变。

### 星铁角色恢复 — COMPLETED
先修复星铁 AvatarConfigLD 角色映射，再按原键重建四语角色列并迁移 #Unknown、？？、？？？ 的已知角色。用户指定重名时覆盖成对成品，本地 Scan_FLAC.py 不提交。
迁移接入普通整理流水线，在增量核对之前完成。同名成对覆盖。生成器 9a3350c 已推送核验。
迁移只换角色根目录，原子目录和文件名不变。后续核对复用实际路径。
main，Voice_Sorting.py、README.md、Indexs 四语 XLSX 和本记录随本次提交推送。PASS 与 HEAD 原版逐行比对 401259 条，每语言仅修正 310 条角色名。隔离 Windows CLI 真实中文包验证覆盖、原结构、无源包迁移、人工修正和跳过。清单中 448 条可识别，1781 条保留。未操作正式音频。日志见本地 build.log，生成器 refs/index-fields/migration/build.log。整理脚本 Ruff 及生成器改动区格式通过，生成器全文件仍有 3 条原有 lint 问题。无剩余开发任务，正常整理即执行迁移。此前本地排查记录和未跟踪文件不提交。

### 单标识角色映射 — COMPLETED
按用户要求从 Data 下 JSON 读取角色映射，仅用于单标识文件。保留人工和索引已知角色，排除双标识与重复标识。
main，Voice_Sorting.py、Data/CharacterMap.json、README.md 和本记录随本次提交推送。PASS 2229 条本地清单新增推断 149 条，双标识、重复标识未命中。隔离真实中文 PCK 验证迁移、覆盖、人工优先及增量跳过。Ruff 和配置错误验证通过，详见 build.log。未改正式音频或索引。文件名推断未经听审。原本地记录和未跟踪文件保留，无待开发项。

### 二次整理进度 — COMPLETED
按用户确认，为 classify 和 index 补充分阶段进度，分类与索引规则不变。main，Voice_Sorting.py、libs/index_xlsx.py、libs/sorted_index.py、README.md 与本记录随本次提交推送。PASS 原生 Windows 隔离 CLI 测试，正式 CHS 100318 行、8 个进度阶段、战斗文件归类和历史保留均通过，Ruff 通过，见 build.log。未修改正式数据，原有本地排查记录、未跟踪项不提交。无剩余步骤。

### 二次分类复用人工目录 — COMPLETED
main，Voice_Sorting.py、libs/sorted_index.py、README.md 及本记录随本次提交推送。按正式战斗、人工子目录、自动规则排序，保留当前角色。PASS Windows 隔离 EN CLI 修复前未命中，修复后五例通过，Ruff 通过，见 build.log。未改正式数据，保留原有本地排查记录和未跟踪项，无待开发步骤。

### classify 静默跳过 — COMPLETED

按用户要求，classify 跳过时不再逐条显示路径，结束时汇总已完成的音频和台本对数、已跳过的台本数。保留分类规则和进度条，index 及导出不变。
main，libs/sorted_index.py、README.md、Voice_Sorting.py 及本记录随本次提交推送，随后核对 origin/main。未改正式索引或音频。原有未跟踪项保留。
PASS Windows 原生 CLI 隔离对照、Ruff 和 git diff --check。缺音频、双音频、目标重名均无逐条输出，进度保留，文件内容和目录正确。空目录、无需移动和仅跳过也已核验。验证战斗标记优先、复用自定义子目录及无效路径静默回退，旧的本地排查记录不提交。日志见生成仓库 Index_Creator/Genshin/refs/classify-20261225/StarRail/build.log。无剩余开发步骤。

### Sorted.xlsx 只读保护 — COMPLETED

main 分支，README.md、libs/sorted_index.py、libs/index_xlsx.py 和本记录随本次提交推送。已有表禁止自动和手动写入，缺表才创建，建表目录需支持硬链接。PASS Windows 隔离 CLI 建表、手动及跨语言自动保护、重复发布拒绝、内容及修改时间核对、Ruff。日志在生成仓库 Index_Creator/Genshin/build.log。保留原有本地改动和未跟踪项，未操作正式数据。无剩余开发步骤。

### 手动补录问号角色 — COMPLETED

main 分支，README.md、libs/sorted_index.py、libs/index_xlsx.py 和本记录随本次提交推送。index 只用明确目录替换纯问号角色，自动记录保持只读。PASS Windows 隔离 CLI 补录两项、已知角色保护、冲突跳过、不追加、自动保护、Ruff 和 diff 检查。日志见生成仓库 Index_Creator/Genshin/build.log。保留原有工作区改动，正式数据未变，无剩余开发步骤。

### 分语言整理索引 — COMPLETED

main 分支，Voice_Sorting.py、libs/sorted_index.py、README.md、Data/Sorted/ 四语表及本记录随本次提交推送。原共享表每份 95679 条，四份与旧表逐字节一致。手动 index 按语言新增和替换，自动首次只补缺项，续跑尊重标记。PASS Windows 隔离 CLI、跨语言保护、首次记录函数、冲突及缺项保留、Ruff、diff 检查。日志见生成仓库 Index_Creator/Genshin/build.log。未重跑完整 PCK 转码。保留原有工作区改动，无剩余开发步骤。
