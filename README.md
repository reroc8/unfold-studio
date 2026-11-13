<p align="center">
  <picture>
    <source media="(max-width: 700px)" srcset="assets/readme-hero-mobile.svg">
    <img src="assets/readme-hero.svg" alt="Unfold Studio：把复杂材料讲成一条看得懂的路" width="100%">
  </picture>
</p>

<h1 align="center">Unfold Studio</h1>

<p align="center">
  <strong>让复杂、抽象、零散的材料，变得好懂、好读、方便回查。</strong>
</p>

<p align="center">
  <kbd>Codex Skill</kbd>&nbsp;&nbsp;
  <kbd>v1.12.0</kbd>&nbsp;&nbsp;
  <kbd>中文</kbd>&nbsp;&nbsp;
  <kbd>HTML 只是可选载体</kbd>
</p>

<p align="center">
  <a href="#user-content-example">先看例子</a> ·
  <a href="#user-content-start">直接开始</a> ·
  <a href="#user-content-outputs">选择载体</a> ·
  <a href="#user-content-install">安装技能</a>
</p>

---

Unfold Studio 是一个给 Codex 使用的知识展开技能。你给它说明书、课程材料、会议记录、产品文档或一组零散链接，它会先找读者最可能卡住的地方，再用白话、场景、比喻、图解和合理的阅读顺序把内容讲开。

聊天回答、Markdown、HTML、PDF 和幻灯片都可以作为成品。具体选什么，取决于读者要阅读、编辑、查找、打印还是听你讲解。

<a name="example"></a>

## 同一句话，怎样变得好懂

下面还是讲 CPU 缓存，但先让人看见“处理器去近处取副本”的过程，再回到命中、淘汰和一致性这些真实规则。

| 原来的定义 | 展开后的理解 |
| --- | --- |
| “缓存是位于 CPU 与内存之间的高速存储。” | 处理器要反复读同一段指令或数据。它先去离自己最近的小柜子拿副本；有就直接用，没有再去更大、更远的内存取，并把副本放回小柜子。它离处理器近，所以不用每次都跑到更远的内存，这就是“快”的原因。 |

白话没有替代技术内容。命中、未命中、容量淘汰和一致性边界仍然要按真实机制讲清；只把“高速存储”改成“临时存储”，读者还是在猜。

<p align="center">
  <picture>
    <source media="(max-width: 700px)" srcset="assets/readme-flow-mobile.svg">
    <img src="assets/readme-flow.svg" alt="Unfold Studio 的四步理解路径：找到卡点、先说人话、把关系摊开、回到真实规则" width="100%">
  </picture>
</p>

场景、比喻和图按需出现。它们要回答具体问题，不能为了看起来丰富而重复正文。

## 成品是什么样

<p align="center">
  <img src="assets/registration-guide-preview.png" alt="Unfold Studio 示例：用报名表讲清收件、审核和名单变化" width="92%">
</p>

同一个报名场景被拆成几层：先看一份表经过谁的手，再看缺一项为什么会改变结果，最后回到人数计算。图负责呈现关系，正文保留条件和结论。

<p align="center">
  <a href="assets/registration-guide.html"><strong>查看完整示例 HTML</strong></a>
</p>

下载到本地后用浏览器打开，才能看到完整布局和交互。

<a name="start"></a>

## 直接开始

安装技能后，把材料交给 Codex。第一句先说读者是谁、看完要能做什么，再附上材料。

```text
使用 $unfold-studio，把这份材料讲给第一次接触这个领域的人。
多用具体场景、白话和比喻讲清底层原因；复杂关系需要时再配图解。
保留原文的条件、范围和操作结果。先直接回答，不必自动生成网页。
```

需要长期编辑时，把 HTML 换成 Markdown；需要分发时换成 PDF；需要现场讲解时换成幻灯片。

### 它适合哪些材料

- 每个字都认识，但连起来不知道在说什么的术语型文档。
- 角色、分支、状态和交接关系缠在一起的机制说明。
- 知道大概要做什么，却不知道先做什么、失败后怎么办的操作指南。
- 很长、很散，读者找不到重点也回不到原处的资料。
- 已经能看、但某些段落绕、重复或过时的页面。

修改已有成品时，它先找真实的理解、操作和查找问题。不为了缩短字数删掉必要解释，也不为了做出“成品感”改变原有功能。

<a name="outputs"></a>

## 能输出什么

| 载体 | 适合的场景 |
| --- | --- |
| 聊天回答 | 问题短，读者只需要眼前答案 |
| Markdown | 需要持续编辑、版本管理或继续进入其他工具 |
| HTML | 需要图解、目录、搜索、交互、离线阅读或较大阅读空间 |
| PDF | 需要固定分页、打印或对外分发 |
| 幻灯片 | 需要现场讲解并逐步呈现 |

载体可以变，目标不变：让读者少猜、少绕、少回找，而且没有把原意讲歪。

<a name="install"></a>

## 安装

先下载或克隆本仓库，再在仓库目录执行安装命令。已经装过旧版的会先备份；旧名称 `html-quality` 也会移出技能目录，避免同时加载两套叫法。

<details>
<summary><strong>展开安装命令</strong></summary>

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

## 继续查看

| 想看什么 | 去哪里 |
| --- | --- |
| 一份抽象概念怎样讲开 | [理解样例](references/understanding-examples.md) |
| 图、图注和正文怎样分工 | [图文去重样例](references/figure-text-examples.md) |
| 怎样写成完整教程或指南 | [写作与成品指南](references/authoring-standard.md) |
| 页面成品能做成什么样 | [报名表示例](assets/registration-guide.html) |
| 想从一个现成页面开始 | [HTML 起始模板](assets/starter.html) |
