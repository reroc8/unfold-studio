# html-quality

面向中文 HTML 指南、教程、目录、方案对比和交互文档的 Codex 技能。当前规范版本为 **1.7**。

它关注读者是否能理解关系、完成操作、找回细节：按任务选择图解或文字，检查局部阅读负担，并在合并章节时保留有效的查阅入口。模板是可选资源，不要求每个页面采用同一种布局。

## 文件

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | 技能入口、适用场景与工作原则 |
| [agents/openai.yaml](agents/openai.yaml) | 展示信息与自动调用设置 |
| [references/quality-standard.md](references/quality-standard.md) | 当前质量规范 |
| [references/navigation-regression.md](references/navigation-regression.md) | 内容合并时的导航验收说明 |
| [assets/starter.html](assets/starter.html) | 可离线打开的单文件起始模板 |
| [scripts/audit_navigation.py](scripts/audit_navigation.py) | 静态导航回归检查器 |
| [tests/test_navigation.py](tests/test_navigation.py) | 检查器的行为测试 |

规范提到的早期 HTML 作品和核对记录是设计来源，不随仓库分发，也不是使用依赖。仓库不包含原项目里的业务文档、账号信息或测试产物。

## 安装与使用

在仓库目录执行下面的命令，将技能复制到 Codex 技能目录。已有同名安装会先备份到技能目录之外；自定义 `CODEX_HOME` 时使用对应位置。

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

技能保持 `allow_implicit_invocation: true`。可以自然地提出“把这份资料做成 HTML”“优化这篇 HTML”，也可以显式写：

```text
使用 $html-quality 优化这篇 HTML。保留原版，另存一份；说明实际改进、代价和未验证项。
```

如果当前会话未发现新安装的技能，在新会话中确认技能列表。开启自动调用表示允许模型按请求选用，不保证每条包含 HTML 的请求都会触发。

## 检查

导航脚本和测试只使用 Python 标准库，无需安装第三方包。运行已有行为测试：

```sh
python3 -m unittest discover -s tests -p 'test_navigation.py'
```

只有合并、重排、删除章节或调整导航时才需要对比前后 HTML：

```sh
python3 scripts/audit_navigation.py before.html after.html --report navigation-report.json
```

返回码：`0` 静态通过；`1` 确定存在回退；`2` 需要人工复核或结构暂不支持。多个目录、入口迁移等情况见[导航验收说明](references/navigation-regression.md)。

这些测试不能证明读者理解、浏览器画面、键盘操作、窄屏或打印效果。需要按实际任务单独验证，未做的如实记录。

## 后续维护

以这个仓库作为源码，在这里修改、测试、提交，然后同步 GitHub：

```sh
git status
git add <本次修改的文件>
git commit -m "说明这次改进"
git push
```

另一台电脑先克隆仓库；已有克隆使用 `git pull --ff-only` 更新。仓库副本与已安装技能是两个目录，拉取或修改源码后，再运行上面的安装命令让 Codex 使用新版。没有配置后台自动推送。

更新质量规范时，同步模板中可下载的规范附件；保持提示词预览、复制和下载内容一致。技能规则的修改应来自实际任务，不把某个样本的特殊情况变成通用限制。
