# Unfold Studio

**把厚资料展开成能看懂、能操作、能回查的内容。**

Unfold Studio 是一个给 Codex 使用的技能。你给它说明书、课程材料、会议记录、产品文档或一组零散链接，它会先守住原意，再用白话、场景、比喻、图解和清楚的结构，把知识变成读者真正能用的形式。

HTML 是一个常用成品，但不是唯一答案。需要长期编辑时可以用 Markdown，需要固定分发时可以用 PDF，需要讲演时可以用幻灯片；短问题直接在聊天里说清也完全可以。

## 它解决什么问题

| 你手上有 | 读者需要 | Unfold Studio 会怎么处理 |
| --- | --- | --- |
| 一份术语很多的文档 | 先听懂底层逻辑 | 用真实场景和比喻解释术语，再指出比喻到哪里停止 |
| 一组操作说明 | 跟着做出结果 | 按任务顺序重排，写清准备、动作、成功信号和失败回转 |
| 多个产品或方案 | 做选择 | 用相同维度比较条件、代价和适用边界 |
| 很多散落的资料 | 日后快速查找 | 建立清楚的名称、入口和就近解释，同时保留完整上下文 |
| 一份已经能用的页面 | 改得更好懂 | 保留有效内容与功能，定位难懂、重复或难找的地方再改 |
| 一个复杂机制 | 看清关系和变化 | 根据卡点分别画交接、分支、状态或空间结构，不让一张图硬塞全部关系 |

核心判断不是“做了多少张卡片”，而是读者能不能复述机制、做出下一步、找到条件，并且看完后没有丢掉原意。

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

格式可以变，四件事不变：读者任务、原意保真、解释机制和实际验收。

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

当前规则版本为 **1.11.0**。主要做法是四张可检查的小合约：读者要完成什么、原资料哪些事实和条件不能丢、每个难点用什么解释、最后拿什么证据验收。影响含义的改写还要留下逐项内容证据。

| 从哪里看 | 能看到什么 |
| --- | --- |
| [技能说明](SKILL.md) | Codex 选择成品、解释知识和交付检查的主流程 |
| [制作规范](references/authoring-standard.md) | 内容保真、局部阅读负担、图解、HTML 排版交互和验收细则 |
| [内容证据账本](references/change-contract.md) | 改稿时逐项记录原文、成品、改变依据和脚本检查结果 |
| [理解样例](references/understanding-examples.md) | 同一场景怎样依次回答分工、判断、状态和数量问题 |
| [图文去重样例](references/figure-text-examples.md) | 图、图注和正文各写什么，哪些重复可以合并 |
| [采用指南](references/adoption-guide.md) | 只把方法借到其他项目时，应该带走什么 |
| [提示词源文件](assets/unfold-prompt.txt) | 给其他 AI 的可填写制作简报 |
| [报名表示例](assets/registration-guide.html) | 用同一张表讲清收件、审核、补交和人数变化 |
| [HTML 起始模板](assets/starter.html) | 需要网页排版和交互时可按需采用，不要求整套复制 |
| [目录检查说明](references/navigation-regression.md) | 合并或重排 HTML 后，怎样确认旧入口仍能找到答案 |

## 只借方法时，先带这四样

1. 写清读者、用途、完成信号和材料范围。
2. 改稿前列出不能丢的名称、条件、顺序、可选程度、状态和结果。
3. 每个复杂难点写清“读者问题—图中证据—正文保留的边界”。
4. 影响含义的改写逐项记录原文证据、成品证据，并分开记录脚本、真实渲染、交互和人工阅读状态。

配色、模板、样例和全部规则都是按需资源。整套复制容易变成规则墙；真正有用的是让模型交付可检查的对象、场景、图和证据。

HTML 发生章节合并、重排、删除、入口移动或跳转变化时，才需要额外带走导航脚本；其他文本格式不套用这个检查。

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

已有材料发生会影响含义或操作的改写时，再运行内容合同检查：

```sh
python3 scripts/audit_change_contract.py change-contract.json \
  --output after.html \
  --report change-report.json
```

这里也有返回码：`0` 账本结构和字面证据通过；`1` 确定缺少证据或格式错误；`2` 需要人工复核。返回码 `0` 不证明语义相同、页面正常或读者一定看得懂。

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
