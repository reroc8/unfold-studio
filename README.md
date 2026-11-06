# Unfold Studio

**把复杂、抽象、零散的知识，变成看得懂、读得下去的内容。**

Unfold Studio 是一个给 Codex 使用的技能。你给它说明书、课程材料、会议记录、产品文档或一组零散链接，它会先找出读者最可能卡住的地方，再用白话、场景、比喻、图解和合理的阅读顺序，把内容重新讲明白。

HTML 是一个常用成品，但不是唯一答案。需要长期编辑时可以用 Markdown，需要固定分发时可以用 PDF，需要讲演时可以用幻灯片；短问题直接在聊天里说清也完全可以。

## 它解决什么问题

| 你手上有 | 常见难懂点 | Unfold Studio 会怎么处理 |
| --- | --- | --- |
| 一份术语很多的文档 | 每个字都认识，连起来不知道在说什么 | 先把术语放回真实场景，再说明它解决什么问题 |
| 一组操作说明 | 知道要做什么，但顺序和目标不清楚 | 按读者的操作顺序讲清准备、动作、结果和失败时怎么办 |
| 一个复杂机制 | 角色、分支和状态混在一起 | 用多张不同作用的图分别讲交接、判断和变化 |
| 一份很长很散的资料 | 找不到重点，也很难回头查 | 先给理解路线，再把常用名称和入口放到容易找到的位置 |
| 多个产品或方案 | 不知道差别是否影响自己 | 用同一组实际条件比较，不只罗列功能 |
| 一份已经能看的页面 | 有些地方绕、重复或过时 | 保留有用的内容和功能，只改真正增加阅读负担的地方 |

核心判断不是用了多少术语、画了多少图、做了多少张卡片，而是读者看完后能不能说出“它在讲什么、为什么这样、接下来做什么”。比喻和图都要服务这件事。

## 怎么让 Codex 使用它

安装后，把原始材料和读者任务交给 Codex。格式由任务决定；需要时再明确指定。

**解释一份难懂的资料：**

```text
使用 $unfold-studio，把这份文档讲给第一次接触这个领域的人。
多用具体场景、白话和比喻讲清底层原因，保留原文的条件和边界。
先直接回答，不必自动生成网页。
```

**做成可以反复查阅的 HTML：**

```text
使用 $unfold-studio，把这份产品资料做成 HTML。
读者是准备上线的新同事。需要目录、关键流程图和常见错误速查；
保留原版并另存新版，说明实际检查了什么。
```

**改进已有材料：**

```text
使用 $unfold-studio，评审并改进这份指南。
先找出理解、操作和查找上的真实问题，不要为了缩短字数删掉必要解释。
```

也可以直接说“把这份资料讲明白”“整理成教程”“做成图解说明”或“把长文档变成容易查阅的版本”，让 Codex 自动选择这个技能。希望明确指定时，写上 `$unfold-studio`。

## 成品怎么选

| 成品 | 什么时候合适 |
| --- | --- |
| 聊天回答 | 问题短，读者只需要眼前答案 |
| Markdown | 要持续编辑、进 Git、方便其他工具继续处理 |
| HTML | 需要图解、目录、搜索、交互、离线阅读或较大的阅读空间 |
| PDF | 需要固定分页、打印或对外分发 |
| 幻灯片 | 需要现场讲解和逐步呈现 |

格式可以变，目标不变：让读者少猜、少绕、少回找，并且没有把原意讲歪。

## 安装

先把仓库下载或克隆到电脑。下面的命令适用于 macOS / Linux；在终端进入仓库目录后执行。已有同名技能会先备份，旧版 `html-quality` 也会移出技能目录，避免 Codex 同时加载两种叫法。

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

使用自定义 `CODEX_HOME` 时，命令会装到对应位置。如果当前会话没有发现新技能，新开一个会话再查看。

## 里面有什么

当前规则版本为 **1.12.0**。主要方法是四句话：先弄懂读者卡在哪里；不要把原意讲丢；用场景、白话、比喻和图解把难点讲开；最后按真实阅读再检查一遍。

| 从哪里看 | 能看到什么 |
| --- | --- |
| [技能说明](SKILL.md) | Codex 怎样找难点、选形式并把知识讲清楚 |
| [写作与成品指南](references/authoring-standard.md) | 白话、场景、比喻、图解、阅读顺序和成品的详细做法 |
| [理解样例](references/understanding-examples.md) | 怎样把一个抽象概念从一句人话展开到正常场景、反例、比喻边界和真实规则，另含同一场景回答分工、判断、状态和数量问题的示范 |
| [图文去重样例](references/figure-text-examples.md) | 图、图注和正文各写什么，哪些重复可以合并 |
| [采用指南](references/adoption-guide.md) | 只把方法借到其他项目时，应该带走什么 |
| [提示词源文件](assets/unfold-prompt.txt) | 给其他 AI 的可填写制作简报 |
| [报名表示例](assets/registration-guide.html) | 用同一张表讲清收件、审核、补交和人数变化 |
| [HTML 起始模板](assets/starter.html) | 需要网页排版和交互时可按需采用，不要求整套复制 |
| [目录检查说明](references/navigation-regression.md) | 合并或重排 HTML 后，怎样确认旧入口仍能找到答案 |

## 最短使用原则

1. **先问读者卡在哪里。** 是术语不懂、关系太乱、步骤不连续，还是资料太长找不到？
2. **先讲人话，再补术语。** 用一个真实场景说明谁在做什么、哪个条件会改变结果。
3. **图只回答一个具体问题。** 关系、分支或状态用文字难以一次串清时再画图。
4. **改完按读者的路线重读。** 看是否更顺、少回找，也没有把条件、范围和操作结果改丢。

配色、模板和完整规则都是按需资源。最有用的不是规则数量，而是模型真的能把一个抽象概念落到具体场景，把一段混乱关系讲出前后因果。

HTML 改目录或入口时，再参考[导航调整检查](references/navigation-regression.md)；普通写作和解释不需要套用这些维护步骤。

## 维护

<details>
<summary>运行检查</summary>

导航脚本和测试只使用 Python 标准库：

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" .
```

只有 HTML 导航发生变化时，才对比修改前后的文件：

```sh
python3 scripts/audit_navigation.py before.html after.html --report navigation-report.json
```

返回码：`0` 静态通过；`1` 确定存在回退；`2` 需要人工复核或结构暂不支持。

静态检查不证明浏览器画面、键盘操作、窄屏或打印效果。未验证的部分照实记录。

</details>

<details>
<summary>修改、同步与安装</summary>

在源码仓库修改、测试、提交并推送：

```sh
git status
git add <本次修改的文件>
git commit -m "说明这次改进"
git push
```

仓库副本和已安装技能是两个目录。拉取或修改源码后，再运行前面的安装命令。

更新提示词或规范时：

```sh
python3 scripts/sync_starter.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

同步脚本会让 HTML 模板中的提示词预览、复制、TXT 下载和 Markdown 规范下载保持一致。

</details>

## 来源与边界

制作方法参考了 Diátaxis 对教程和任务指南的区分、Impeccable 的 clarify 做法、Vercel 界面规则，以及 Lieflat Charts 和 Lieflat Less AI Tone 对图文分工与保留信息的讨论。这里只吸收适合中文知识整理的判断，没有复制这些项目的整套模板、脚本或语料结论。

项目原名 `html-quality`。更名后，GitHub 旧地址会由 GitHub 重定向；已安装的旧技能目录会在安装新版时备份，避免重复加载。

[agents/openai.yaml](agents/openai.yaml) 中的 `allow_implicit_invocation: true` 允许 Codex 自动选择本技能；它不保证每条包含“解释”“知识”或“HTML”字样的请求都会触发。
