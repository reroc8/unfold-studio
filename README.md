# html-quality

**让 Codex 做出来的 HTML 更好懂、更好读，也更方便查找。**

这是一个给 Codex 用的技能，可以理解为一套能反复使用的制作要求。你提供资料，说清楚给谁看、要解决什么问题，Codex 就能参考这套要求制作或修改页面。

普通指南通常交付为一个 `.html` 文件，用浏览器就能打开，也方便保存和转发。

## 能用它做什么

| 你的需求 | 它会指导 Codex 怎么做 |
| --- | --- |
| 把资料做成新手教程 | 先交代要准备什么，再按顺序讲操作，并说明做到什么程度算成功 |
| 讲清一个复杂流程 | 关系难说明白的地方画图；参数用表格，简单说明保留文字 |
| 整理经常要翻的资料 | 给常查内容安排清楚的名称和目录，让读者能直接找到答案 |
| 改进已有 HTML | 保留原本讲得好的部分，调整难懂、重复或难找的地方；改文案时不顺手改功能 |

排版、图解、目录、复制按钮和搜索，都按内容和使用需要安排。

## 怎么让 Codex 使用它

安装后，在 Codex 中提供材料，并像下面这样提出要求。

**做一篇新指南：**

```text
使用 $html-quality，把这份软件安装说明做成 HTML。
给第一次使用的人看，按操作顺序写清步骤，说明每一步成功后会看到什么。
```

**改进已有页面：**

```text
使用 $html-quality，优化这个 HTML。
有些段落太长，目录也不好找。保留原版，另存一份，并说明改了哪里、为什么。
```

也可以直接说“把这份资料做成 HTML”或“优化这篇 HTML”，让 Codex 按任务选择技能；希望明确指定时，就写上 `$html-quality`。

## 安装

先将仓库下载或克隆到电脑。下面的命令适用于 macOS / Linux：在终端进入仓库目录后执行，即可复制到 Codex 的技能目录。已有同名技能会先备份。

<details>
<summary>展开安装命令</summary>

```sh
(
set -eu
skill_home="${CODEX_HOME:-$HOME/.codex}"
skill_target="$skill_home/skills/html-quality"
mkdir -p "$skill_home/skills"
if [ -e "$skill_target" ] || [ -L "$skill_target" ]; then
  skill_backup=$(mktemp -d "$skill_home/html-quality-backup.XXXXXX")
  mv "$skill_target" "$skill_backup/html-quality"
  printf '旧版备份：%s\n' "$skill_backup/html-quality"
fi
mkdir "$skill_target"
cp -R SKILL.md agents assets references scripts tests "$skill_target/"
)
```

</details>

使用自定义 `CODEX_HOME` 时，命令会安装到对应位置。如果当前会话未发现新安装的技能，在新会话中确认技能列表。

## 想了解具体规则

当前规范版本为 **1.9.12**。讲一个陌生机制，先把读者带进具体场景。谁把什么交给谁？少一个条件会怎样？用不同的图分别回答，再用熟悉的事情打比方，讲清为什么。每组图文先对照读者问题、图中证据和正文必须保留的条件，图注只补读图方法、范围或关键差异。一句话已讲清且没有关系、分支或空间定位时保留文字即可。交付时能指到具体的图和例子。导航变更仍须给出实际命令、退出码和报告。

| 从哪里看 | 能看到什么 |
| --- | --- |
| [技能说明](SKILL.md) | Codex 制作和修改 HTML 时遵循的主要要求 |
| [质量规范](references/quality-standard.md) | 内容、排版、图解、交互和交付的详细要求 |
| [图文样例](references/figure-text-examples.md) | 图、图注和正文怎样分工，哪些重复可合并、哪些条件不能删 |
| [可直接打开的报名表示例](assets/registration-guide.html) | 跟着同一张表看收件、审核、补签和人数变化 |
| [起始模板](assets/starter.html) | 下载后可用浏览器打开，作为排版和交互参考 |
| [目录检查说明](references/navigation-regression.md) | 合并或重排内容后，如何检查原来的目录入口还能找到答案 |

模板按需要选用。规范里提到的早期作品是设计来源，使用本技能不需要这些文件。

## 维护这个项目

以下内容供修改技能或检查脚本的人使用。

<details>
<summary>运行检查</summary>

[目录检查脚本](scripts/audit_navigation.py)和[测试](tests/test_navigation.py)只使用 Python 标准库，无需安装第三方包。运行测试：

```sh
python3 -m unittest discover -s tests -p 'test_navigation.py'
```

只有合并、重排、删除章节或调整导航时才需要对比前后 HTML：

```sh
python3 scripts/audit_navigation.py before.html after.html --report navigation-report.json
```

返回码：`0` 静态通过；`1` 确定存在回退；`2` 需要人工复核或结构暂不支持。多个目录、入口迁移等情况见[导航验收说明](references/navigation-regression.md)。

静态检查不证明浏览器画面、键盘操作、窄屏或打印效果。未验证的部分需要如实记录。

</details>

<details>
<summary>修改、同步与更新已安装技能</summary>

以这个仓库作为源码，在这里修改、测试、提交，然后同步 GitHub：

```sh
git status
git add <本次修改的文件>
git commit -m "说明这次改进"
git push
```

另一台电脑先克隆仓库；已有克隆使用 `git pull --ff-only` 更新。仓库副本与已安装技能是两个目录，拉取或修改源码后，再运行上面的安装命令让 Codex 使用新版。没有配置后台自动推送。

更新质量规范时，同步模板中可下载的规范附件；保持提示词预览、复制和下载内容一致。技能规则的修改应来自实际任务，不把某个样本的特殊情况变成通用限制。

本次写作改进参考 shiujan 的 [Lieflat Less AI Tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone/tree/fe13f1a0712cd2c138b6cdc500a77927d5bf04ec) 对局部改写和保留信息的讨论，以中文指南需要重新编写条款与例子，未引入其脚本、规则表或研究数值。原项目采用 [CC BY-NC 4.0](https://github.com/larashero3-dotcom/lieflat-less-ai-tone/blob/fe13f1a0712cd2c138b6cdc500a77927d5bf04ec/LICENSE)，本项目未独立复核其语料结论。

[agents/openai.yaml](agents/openai.yaml) 中的 `allow_implicit_invocation: true` 允许 Codex 自动选择本技能；它不保证每条包含 HTML 的请求都会触发。

</details>
