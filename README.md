# Unfold Studio

**把复杂、抽象、零散的材料，变成看得懂、读得下去、方便回查的内容。**

Unfold Studio 是一个给 Codex 使用的知识展开技能。你把说明书、课程材料、会议记录、产品文档或一组零散链接交给它，它会先找读者最可能卡住的地方，再用白话、场景、比喻、图解和合理的阅读顺序把内容讲开。

HTML 只是常用载体之一。聊天回答、Markdown、PDF 和幻灯片都可以使用，具体选什么取决于读者要阅读、编辑、查找、打印还是听你讲解。

## 一个例子，先看它怎么工作

> **原句：**“缓存是位于 CPU 与内存之间的高速存储。”
>
> **展开后：**处理器要反复读同一段指令或数据。它先去离自己最近的小柜子拿副本；有就直接用，没有再去更大、更远的内存取，并把副本放回小柜子。它离处理器近，所以不用每次都跑到更远的内存，这就是“快”的原因。命中、未命中、容量淘汰和一致性边界，仍然要按真实机制讲清。

这段展开先补“谁在做什么”，再用熟悉的取物场景解释原因，最后回到真实术语和限制。只把“高速存储”改成“临时存储”，读者还是在猜。

```mermaid
flowchart LR
  A["一份难读的材料"] --> B["找到读者真正卡住的地方"]
  B --> C["先用一句人话说清它在做什么"]
  C --> D["用场景、正反例、比喻或图解展开"]
  D --> E["回到真实名称、条件、边界和结果"]
  E --> F["选择合适载体：聊天、Markdown、HTML、PDF 或幻灯片"]
```

场景、比喻和图都按需使用。它们要回答具体问题，不能为了“看起来丰富”重复正文。

## 成品是什么样

![Unfold Studio 示例：用报名表讲清收件、审核和名单变化](assets/registration-guide-preview.png)

这个示例把同一个报名场景拆成几层：先看一份表经过谁的手，再看缺一项为什么会改变结果，最后回到人数计算。图片用来回答关系问题，正文保留条件和结论。

[查看或下载示例 HTML](assets/registration-guide.html)；下载到本地后用浏览器打开，才能看到完整布局和交互。

## 直接开始

安装技能后，把材料交给 Codex。第一句先说读者是谁、看完要能做什么，再附上材料。

```text
使用 $unfold-studio，把这份材料讲给第一次接触这个领域的人。
多用具体场景、白话和比喻讲清底层原因；复杂关系需要时再配图解。
保留原文的条件、范围和操作结果。先直接回答，不必自动生成网页。
```

需要长期编辑时，把“HTML”换成 Markdown；需要分发时换成 PDF；需要现场讲解时换成幻灯片。

## 它适合哪些材料

- 每个字都认识，但连起来不知道在说什么的术语型文档。
- 角色、分支、状态和交接关系缠在一起的机制说明。
- 知道大概要做什么，却不知道先做什么、失败后怎么办的操作指南。
- 很长、很散，读者找不到重点也回不到原处的资料。
- 已经能看、但某些段落绕、重复或过时的页面。

它也会修改已有成品，但先找真实的理解、操作和查找问题。不为了缩短字数删掉必要解释，也不为了做出“成品感”改变原有功能。

## 能输出什么

| 载体 | 适合的场景 |
| --- | --- |
| 聊天回答 | 问题短，读者只需要眼前答案 |
| Markdown | 需要持续编辑、版本管理或继续进入其他工具 |
| HTML | 需要图解、目录、搜索、交互、离线阅读或较大阅读空间 |
| PDF | 需要固定分页、打印或对外分发 |
| 幻灯片 | 需要现场讲解并逐步呈现 |

载体可以变，目标不变：让读者少猜、少绕、少回找，而且没有把原意讲歪。

## 安装

先下载或克隆本仓库，再在仓库目录执行下面的命令。已经装过旧版的会先备份；旧名称 `html-quality` 也会移出技能目录，避免同时加载两套叫法。

<details>
<summary>展开安装命令</summary>

```sh
(
set -eu
skill_home="${CODEX_HOME:-$HOME/.codex}"
skill_target="$skill_home/skills/unfold-studio"
legacy_target="$skill_home/skills/html-quality"
mkdir -p "$skill_home/skills"

if [ -e "$skill_target" ] || [ -L "$skill_target" ]; then
  skill_backup=$(mktemp -d "$skill_home/unfold-studio-backup.XXXXXX")
  mv "$skill_target" "$skill_backup/unfold-studio"
  printf '旧版备份：%s\n' "$skill_backup/unfold-studio"
fi

if [ -e "$legacy_target" ] || [ -L "$legacy_target" ]; then
  legacy_backup=$(mktemp -d "$skill_home/html-quality-legacy.XXXXXX")
  mv "$legacy_target" "$legacy_backup/html-quality"
  printf '旧名称备份：%s\n' "$legacy_backup/html-quality"
fi

mkdir "$skill_target"
cp -R SKILL.md agents assets references scripts tests "$skill_target/"
)
```

</details>

使用自定义 `CODEX_HOME` 时，命令会装到对应位置。当前会话没有发现新技能时，新开一个会话再查看。

## 项目里有什么

当前版本为 **1.12.0**。技能的主线只有四件事：先看读者卡在哪里；不要把原意讲丢；用白话、场景、比喻和必要的图把难点讲开；最后按真实阅读再检查一遍。

| 文件 | 内容 |
| --- | --- |
| [技能说明](SKILL.md) | Codex 怎样找难点、选载体并把内容讲清楚 |
| [写作与成品指南](references/authoring-standard.md) | 白话、场景、比喻、图解、阅读顺序和成品的详细做法 |
| [理解样例](references/understanding-examples.md) | 从抽象术语展开到场景、反例、比喻边界和真实规则 |
| [图文去重样例](references/figure-text-examples.md) | 图、图注和正文各写什么，重复内容怎样合并 |
| [采用指南](references/adoption-guide.md) | 只借方法到其他项目时应该带走什么 |
| [提示词源文件](assets/unfold-prompt.txt) | 可以复制给其他 AI 的制作简报 |
| [报名表示例](assets/registration-guide.html) | 用同一个场景讲清分工、判断、补交和数量变化 |
| [HTML 起始模板](assets/starter.html) | 需要网页排版和交互时按需采用 |

## 维护

<details>
<summary>运行检查</summary>

导航脚本和测试只使用 Python 标准库：

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" .
```

只有 HTML 的目录或入口发生变化时，才对比修改前后的文件：

```sh
python3 scripts/audit_navigation.py before.html after.html --report navigation-report.json
```

返回码：`0` 表示静态检查通过；`1` 表示确定存在回退；`2` 表示需要人工复核或结构暂不支持。

静态检查不证明浏览器画面、键盘操作、窄屏或打印效果，未验证的部分应照实记录。

</details>

<details>
<summary>修改和同步</summary>

在源码仓库修改、测试、提交并推送：

```sh
git status
git add <本次修改的文件>
git commit -m "说明这次改进"
git push
```

仓库副本和已安装技能是两个目录。拉取或修改源码后，再执行前面的安装命令。

更新提示词或写作规范后，先同步 HTML 模板，再运行测试：

```sh
python3 scripts/sync_starter.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

</details>

<details>
<summary>技能触发方式</summary>

[agents/openai.yaml](agents/openai.yaml) 中的 `allow_implicit_invocation: true` 允许 Codex 根据任务自动选择这个技能；它不保证每条包含“解释”“知识”或“HTML”字样的请求都会触发。需要明确指定时，在提示词里写 `$unfold-studio`。

</details>

## 来源与边界

制作方法参考了 Diátaxis 对教程和任务指南的区分、Impeccable 的 clarify 做法、Vercel 界面规则，以及 Lieflat Charts 和 Lieflat Less AI Tone 对图文分工与保留信息的讨论。这里只吸收适合中文知识整理的判断，没有复制这些项目的整套模板、脚本或语料结论。

项目原名 `html-quality`。更名后，GitHub 旧地址会由 GitHub 重定向；安装新版时会把旧技能目录备份，避免重复加载。
