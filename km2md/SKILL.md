---
name: km2md
description: 把 kityminder / DesktopNaotu 的 .km 脑图与 FreeMind 的 .mm 脑图（思维导图）转换为大纲式 Markdown。当用户提到 .km / .mm 文件、脑图/思维导图转 markdown、kityminder、DesktopNaotu、FreeMind、把脑图导出成大纲或 Obsidian 笔记时使用；支持单文件与目录批量，节点转多级标题、叶子转有序/无序列表、备注与链接进正文。
---

# km2md：脑图 → 大纲式 Markdown

DesktopNaotu 自带的 md 导出被官方禁用（`app/src/lib/dialog.ts:128` 注释「目前导出 md 文件有问题，暂时跳过」），
kityminder-core 的 `protocol/markdown.js` 只做「整树标题化」、没有列表。
本技能用 `scripts/km2md.py`（Python 3.10+ 标准库、零依赖）补齐这件事。

## 执行流程

1. **确认输入**：用户给 `.km` / `.mm` 文件或目录。目录则递归其中全部 `.km` 与 `.mm`；给的是 DesktopNaotu 安装目录时，先找该目录下真实脑图文件，别拿示例配置当输入。
2. **转换**（Windows PowerShell；bash 用 `$HOME/.dsh/skills/km2md/scripts/km2md.py`）：

   ```powershell
   python "$env:USERPROFILE\.dsh\skills\km2md\scripts\km2md.py" 计划.km
   python "$env:USERPROFILE\.dsh\skills\km2md\scripts\km2md.py" 脑图目录 -o "D:\Vault\Notebook"
   python "$env:USERPROFILE\.dsh\skills\km2md\scripts\km2md.py" 脑图目录 -o 输出目录 --extract-images
   ```

3. **验收**（不要只报“转换完成”，要打开输出文件核对）：
   - 一级标题 = 根节点文本，标题层级逐级 +1 且无跳级
   - 每个非叶子节点都有对应标题；每个叶子都落在其父标题下的列表里（不是散落在子章节之间）
   - 备注在所属标题/列表项下的正文位置；链接 URL 完整可点
   - 文件为 UTF-8（无 BOM）、行尾 LF；输出名形如 `<源文件名>-yyyymmdd.km.md`，其中日期是**源文件日期**（不是转换当天）
   - 命令行报 `跳过 N 张内嵌图片` 时，告知用户可加 `--extract-images` 重新转换

## 转换规则

| 脑图元素 | 输出 |
| --- | --- |
| 非叶子节点 | 多级标题：根 `#`、一级分支 `##`……逐级 +1 |
| 深度 >5（超出 H6） | 退化为嵌套加粗列表项 `- **文本**`，子树继续用嵌套列表 |
| 叶子节点 | 父标题正文处的列表项：同一父节点下**全部**叶子都以序号开头 → 有序列表并去掉原序号，否则无序 `- ` |
| 序号识别 | `1.` `1、` `1)` `(1)` `①…⑳` `一、`（`3.14`、`第2章` 不误判） |
| 备注 `note` | 纯正文段落；行首 `#`/`>`/``` ``` ```/`-`/`1.`/`---` 自动加 `\` 转义防污染大纲 |
| 链接 `hyperlink` | 正文独立一行 `[hyperlinkTitle 或节点文本](url)` |
| 图片 `image` | `![imageTitle 或节点文本](url)`；HTTP 图片内联引用，base64 图片默认跳过 |
| FreeMind `.mm` | `TEXT`→文本、`LINK`→链接、`richcontent TYPE=NOTE`→备注、`TYPE=NODE`→文本；图标/颜色/箭头连线不转换 |
| `priority`/`progress`/字体样式 | 不转换 |

每个标题下的顺序固定为：**节点自身正文（备注 → 链接 → 图片）→ 直接叶子列表 → 非叶子子章节**。

## 输出与退出码

- 输出名 `<源文件名>-yyyymmdd.km.md`（.mm 源为 `<源文件名>-yyyymmdd.mm.md`）；yyyymmdd 取**源文件日期** =「创建时间」与「最后修改时间」中较早者（拷贝会重置创建时间，别用转换当天）；同源同日重跑覆盖
- 源文件名末尾**重复后缀**（如 `高级学科.km.km`）去掉一层 → `高级学科-yyyymmdd.km.md`
- 默认写到源文件同目录；`-o 目录` 指定输出目录，目录输入时保留相对结构
- `--extract-images`：内嵌 base64 图片导出到 `<源文件名>.km.assets/img-NNN.<ext>` 并在正文引用
- 退出码 `0` 全部成功、`1` 有失败；批量时单个文件失败不中断其余

## 坑

1. 别用 DesktopNaotu 自带 md 导出兜底 —— 它被官方注释掉了，kityminder-core 的 markdown 协议没有列表概念
2. 有序列表必须**整组**判定：混合 `-`/`1.` 会被 Markdown 解析成两个列表；用户要逐条有序时，改写节点文本
3. 备注行首有序标记的转义是 `1\.`（反斜杠在分隔符前），写成 `\1.` 会渲染出反斜杠
4. 中文控制台下 Python stdout 可能 GBK、日志显示乱码，**输出文件本身是 UTF-8 不受影响**；要看清日志用 `chcp 65001` + `set PYTHONIOENCODING=utf-8`
5. 兼容老 v1.1.3 格式（顶层 `{data, children}`）；解析失败会明确报错，不要静默改数据

## 维护

- 源码与测试在 `D:\Work\kityminder2md`（`km2md.py` + `tests/`，`python -m unittest discover -s tests`，9 用例）
- 本技能的 `scripts/km2md.py` 是随技能分发的副本；改逻辑时两边同步，先改项目（有测试）再复制过来
