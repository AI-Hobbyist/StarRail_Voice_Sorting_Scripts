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
