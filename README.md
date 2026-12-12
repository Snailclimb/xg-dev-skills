# xg-dev-skills

一组给 AI 编程助手用的中文开发 skill。覆盖方案设计、需求确认、Java 开发、测试、故障排查、代码评审和 Web 上线验收。可以单独安装，也可以按任务组合使用。

## 安装

在要使用这些 skill 的项目里打开你的 coding agent（例如 Codex），把下面这句话直接发给它就行：

> 请按你支持的安装方式，把这个仓库里的所有 skill 安装到当前项目，装好后列出它们的名称。仓库地址是 https://github.com/Snailclimb/xg-dev-skills

只想装一个时，直接告诉助手要装哪个。例如：

> 请按你支持的安装方式，从 https://github.com/Snailclimb/xg-dev-skills 只安装 `xg-review-code` 到当前项目。

也可以自己运行命令。以 Codex 为例，准备好 Node.js 和 npx，在**要使用这些 skill 的项目根目录**运行。全量安装用这条命令：

```bash
npx --yes skills add https://github.com/Snailclimb/xg-dev-skills --agent codex --skill '*' -y
```

只安装代码评审用这条命令：

```bash
npx --yes skills add https://github.com/Snailclimb/xg-dev-skills --agent codex --skill xg-review-code -y
```

如果已经把仓库克隆到本地，也可以把命令中的 GitHub 地址换成本地仓库路径，例如 `../xg-dev-skills`。如果使用其他客户端，可以把 `--agent` 后的 `codex` 换成对应的客户端标识（例如 `claude-code`、`cursor` 或 `antigravity`）。

以 Codex 为例，安装完成后当前项目的 `.agents/skills/` 下会出现选中的 `xg-*` 目录。打开项目并新建对话，输入 `$xg-review-code` 并写上要审的范围。例如：

> 用 $xg-review-code 审查当前分支相对 main 的改动。优先看旧数据还能不能读，先把问题和触发条件列出来。

如果使用 Claude Code，可用 `/xg-review-code` 调用（其他客户端按各自支持的方式调用或直接用自然语言触发）：

> /xg-review-code 审查当前分支相对 main 的改动。优先看旧数据还能不能读，先把问题和触发条件列出来。

## 每个 skill 什么时候用

| 手头的任务 | 用哪个 skill | 可以这样问 |
| --- | --- | --- |
| 从零设计项目，或给已有系统制定分步改造方案 | [xg-design-and-plan](skills/xg-design-and-plan/SKILL.md) | “想做一个内部短链服务。帮我定一下第一版做什么、分几步做、每步怎么验收，先不写代码。” |
| 需求里还有会影响交付的歧义，希望先确认再动手 | [xg-restate-and-confirm](skills/xg-restate-and-confirm/SKILL.md) | “报表要支持导出当前列表。先说说你理解的导出范围，等我确认再改。” |
| 在 Java 或 Spring Boot 模块里写功能、重构，或者弄清一段代码的行为 | [xg-java-dev](skills/xg-java-dev/SKILL.md) | “给设置接口加上关闭提醒的选项。旧客户端没传这个字段时，要保留用户原来的设置。” |
| 设计或补写自动化测试，核实用例是否真的测到了目标行为 | [xg-test-design](skills/xg-test-design/SKILL.md) | “给优惠券核销接口补齐防回归测试，重点覆盖重复核销和越权，不要全 mock 持久层。” |
| 已经观察到错误结果、偶发失败或性能退化，需要定位原因 | [xg-diagnose-bug](skills/xg-diagnose-bug/SKILL.md) | “分页导出偶尔少一条，这是样本。查清哪些记录会丢，修好后用同一份数据验证。” |
| 准备合并代码，或要判断同事、工具给出的评审意见是否成立 | [xg-review-code](skills/xg-review-code/SKILL.md) | “先按原编号核实这三条评论，再独立审一遍分支改动，单列遗漏的合并阻断项。” |
| Web 功能准备发布，需要判断这个版本在目标环境能否放行 | [xg-release-check](skills/xg-release-check/SKILL.md) | “测试环境的定时提醒已经能送达。检查待发版本的队列和生产 worker 配置，判断这次能否开启提醒。” |

## 相似的请求怎么选

- “先给方案，确认后再写代码”用 `xg-design-and-plan`，这轮先拿到完整方案。“先复述，确认后再出方案”用 `xg-restate-and-confirm`，这轮只核对理解。
- “分页导出少了一条，查清原因”用 `xg-diagnose-bug`。“这份分页重构会不会漏记录，能合吗”用 `xg-review-code`。本地同一个文件改了几次，可以指定“只审已暂存的部分”或“只看还没暂存的编辑”。
- “这次构建里核销用例跑了吗”用 `xg-test-design`。“灰度版本的核销功能能否全量开放”用 `xg-release-check`，需要检查实际命中该版本的业务结果。

## 复跑评测

在本仓库运行 `python3 evals/prompt.py E8` 可以取出单条问题和配套材料。如何检查助手选了哪个 skill、有没有越过约定的停止点，见[行为与路由评测](evals/cases.md)。
