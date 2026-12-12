# JSON 语音索引迁移 · COMPLETED

main 分支。四份 Indexs/*.json、Voice_Sorting.py 和 README.md 随本记录提交，提交后推送 origin/main 并核对远端。原 XLSX 保留。已有 Deprecated 删除、.codegraph/ 和 Excel 锁文件不纳入提交。

PASS — 372,543 条记录转换并回读一致，各语言主键唯一，各有 2,528 条战斗语音。四语言 --skip-unpack --dry-run 各匹配两份临时 WAV，未生成整理目录。详见本地 build.log。

没有剩余迁移步骤。未验证完整游戏音频，若需核对实际覆盖率，将音频放入 Data/wav 后运行 python Voice_Sorting.py -l CHS --skip-unpack --dry-run。独立的 XLSX 合并器仍输出 XLSX。
