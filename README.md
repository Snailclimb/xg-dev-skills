# xg-dev-skills

一组给 AI 编程助手用的中文开发 skill。覆盖从零方案设计与迭代拆解、需求确认、Java 开发、测试防回归、故障排查、代码评审到 Web 上线验收，按手头的任务选一个就能用。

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
| 希望在写代码前先定最小闭环、核心边界和分步实施计划（如从零起项目或做新功能） | [xg-design-and-plan](skills/xg-design-and-plan/SKILL.md) | “想从零做一个内部短链服务。先定第一版最小闭环、核心边界和分步计划，先不写代码。” |
| 需求里还有会影响交付的歧义，希望先确认再动手 | [xg-restate-and-confirm](skills/xg-restate-and-confirm/SKILL.md) | “报表要支持导出当前列表。先说说你理解的导出范围，等我确认再改。” |
| 在 Java 或 Spring Boot 模块里写功能、重构，或者弄清一段代码的行为 | [xg-java-dev](skills/xg-java-dev/SKILL.md) | “给设置接口加上关闭提醒的选项。旧客户端没传这个字段时，要保留用户原来的设置。” |
| 为新功能或薄弱模块设计测试策略、补写自动化测试，或改造只测实现的假测试 | [xg-test-design](skills/xg-test-design/SKILL.md) | “给优惠券核销接口补齐防回归测试，重点覆盖重复核销和越权，不要全 mock 持久层。” |
| 已经观察到错误结果、偶发失败或性能退化，需要定位原因 | [xg-diagnose-bug](skills/xg-diagnose-bug/SKILL.md) | “分页导出偶尔少一条，这是样本。查清哪些记录会丢，修好后用同一份数据验证。” |
| 准备合并代码，或要判断同事、工具给出的评审意见是否成立 | [xg-review-code](skills/xg-review-code/SKILL.md) | “先核实这三条评论，对应原编号回复；再独立看一遍 diff，有遗漏的合并阻断项单列。” |
| Web 功能准备发布，需要判断这个版本在目标环境能否放行 | [xg-release-check](skills/xg-release-check/SKILL.md) | “测试环境的定时提醒已经能送达。检查待发版本的队列和生产 worker 配置，判断这次能否开启提醒。” |

选 skill 时，看你希望拿到什么结果。同样是“先别直接写代码”，明确要求先复述理解并等你确认后再往下走，用 `xg-restate-and-confirm`；要求本轮直接给出一版最小闭环方案、核心边界和分步实施计划，用 `xg-design-and-plan`。同样是“导出少了一条”，手里有一份会出错的数据，想查出哪一步丢了记录，就用 `xg-diagnose-bug`；手里是一份分页重构的 diff，想判断它合入后会不会漏记录，就用 `xg-review-code`。
