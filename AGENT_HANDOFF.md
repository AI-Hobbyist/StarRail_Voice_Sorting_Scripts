# JSON 语音索引迁移 · COMPLETED

main 分支。迁移 c92a749 和格式化 558c6a9 已推送。本次提交 Deprecated/ 下六个旧脚本的删除，并同步移除 README.md 中的备份说明。PASS — 现有 Python 脚本未引用这些文件。提交后推送 origin/main，无后续步骤。.codegraph/、本地 XLSX 和 build.log 保持未跟踪。

PASS — 两空格缩进，回读比对全部 372,543 条记录，值、类型和顺序均未变化。无需后续操作。

PASS — 372,543 条记录转换并回读一致，各语言主键唯一，各有 2,528 条战斗语音。四语言 --skip-unpack --dry-run 各匹配两份临时 WAV，未生成整理目录。详见本地 build.log。

没有剩余迁移步骤。未验证完整游戏音频，若需核对实际覆盖率，将音频放入 Data/wav 后运行 python Voice_Sorting.py -l CHS --skip-unpack --dry-run。独立的 XLSX 合并器仍输出 XLSX。
