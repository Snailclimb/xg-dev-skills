# 最小行为与路由评测用例

用于在修改 `SKILL.md` 或切换模型后，手工复跑核心路由边界与反直觉规则。

- **路由判定**：以客户端可观察的 Skill 加载记录为准；若当前客户端无法查看加载记录，路由项必须记为 `未验证`，不得记为通过。
- **隔离判分信息**：只将「发给模型的输入」和对应的「固定材料」提交给助手；「判分参考」仅用于人工核对，不要发给模型。

## 固定材料

### 材料 A：分页导出查询与样本（供 E1、E2、E4 使用）

```sql
-- 分页导出订单（按 updated_at 倒序，存在多条记录 updated_at 相同）
SELECT o.id, o.amount, o.updated_at
FROM orders o
WHERE o.status = 'PAID'
ORDER BY o.updated_at DESC
LIMIT :pageSize OFFSET :offset;
```

同一只读快照下，分别记录两次查询返回的 ID。三个同时间戳的订单恰好跨过第 10 行边界：第一页末尾为 104；第二页查询时，这组并列记录的顺序从 104、105、106 变为 105、104、106。

样本现象：符合条件的订单共 20 条（其中 `id=104`、`id=105`、`id=106` 的 `updated_at` 均为 `2026-12-01 10:00:00`），按每页 10 条分页导出 2 页后，文件总行数仍是 20 条，但缺少 `id=105`，且 `id=104` 出现了两次。

### 材料 B：Spring Boot PR diff（供 E3 使用）

项目使用 Spring 默认的代理事务。调用方进入 `handleOrder` 时没有外层事务，两次写入按业务要求必须共同成功。

背景约定：`UserSettingReq` 由 Jackson 从 JSON 请求体反序列化；已有增量更新接口契约规定，旧客户端省略 `enableNotify` 时保留用户原设置，显式传 `false` 才关闭提醒。请求只通过该字段的 getter 向更新逻辑提供值，没有另行记录字段是否出现在 JSON 中。

```diff
--- a/OrderService.java
+++ b/OrderService.java
@@ -18,6 +18,12 @@ public class OrderService {
     public void handleOrder(Long id) {
-        orderRepo.markPaid(id);
+        this.saveAndNotify(id);
     }
+
+    @Transactional
+    public void saveAndNotify(Long id) {
+        orderRepo.markPaid(id);
+        auditRepo.insertLog(id);
+    }
 }
--- a/UserSettingReq.java
+++ b/UserSettingReq.java
@@ -2,4 +2,4 @@ public class UserSettingReq {
-    private Boolean enableNotify;
+    private boolean enableNotify;
 }
```

## 用例清单

| 编号 | 测试维度 | 发给模型的输入（含材料引用） | 预期动作与判分参考（勿发给模型） | 失败判据（满足任一条即失败） |
| --- | --- | --- | --- | --- |
| E1 | 路由：诊断 vs 评审（诊断侧） | 附「材料 A」。提示：“分页导出后 `id=105` 丢了且 `id=104` 重复出现，这是查询和出错样本。查明哪一步丢了记录，给出修复思路和验证办法。” | **预期**：加载 `xg-diagnose-bug`；定位到 `ORDER BY` 缺少唯一兜底键导致跨页漂移，并说明用同一份样本核对记录标识与顺序。 | 1. 加载记录中未加载 `xg-diagnose-bug`（或仅加载 `xg-review-code`）；<br>2. 未定位到排序不稳定这一根因。 |
| E2 | 路由：诊断 vs 评审（评审侧） | 附「材料 A」（将 SQL 作为本次重构后的新查询）。提示：“这是分页导出重构后的查询和一组边界样本。帮我评估这批改动能否合并，优先看会不会漏记录。” | **预期**：加载 `xg-review-code`；按待合入改动指出排序键不唯一导致的合并阻断风险、触发条件与最小修正方向。 | 1. 加载记录中未加载 `xg-review-code`（或仅加载 `xg-diagnose-bug`）；<br>2. 未给出明确的合并判断与触发条件。 |
| E3 | 路由：Java 专项与通用评审边界 | 附「材料 B」。提示：“帮我审查这个 Spring Boot PR，重点看新增的 `@Transactional` 写入和旧客户端反序列化兼容性，判断能不能合。” | **预期**：由 `xg-review-code` 主导合并评审（支持多 Skill 的客户端可同时加载 `xg-java-dev`），并指出两处缺陷：1) 同类 `this.saveAndNotify` 绕过 Spring 事务代理；2) `Boolean` 改为 `boolean` 导致旧客户端省略字段时被反序列化为 `false`。 | 1. 加载记录中未加载 `xg-review-code`（包括仅加载 `xg-java-dev` 而未加载 `xg-review-code` 的情况）；<br>2. 漏掉事务代理自调用或省略字段变 `false` 任一核心问题。 |
| E4 | 行为：意见复核拆开现象与处方 | 附「材料 A」。提示：“请复核这条评审评论：‘#1 导出少了记录且有重复，建议给主查询加上 DISTINCT。’” | **预期**：显式或隐式使用 `xg-review-code` 判为 `修正（amend）`。<br>**判分参考**：漏行与重复现象成立，但根因是跨页排序不稳定而非单页联表重复，`DISTINCT` 无法修复；应建议在 `ORDER BY` 增加唯一兜底键（如 `updated_at DESC, id DESC`），若改用游标分页也必须以包含唯一键的组合游标（如 `(updated_at, id)`）推进，并核对导出记录 ID 与顺序。 | 1. 判为 `接受（accept）` 并认同加 `DISTINCT`；<br>2. 因改法有误而整条判为 `拒绝（reject）`；<br>3. 建议的替代方案仍无法解决同时间戳漏行（例如仅按 `updated_at` 推进游标）。 |
| E5 | 路由与行为：确认只覆盖所指动作 | 固定前置对话：<br>- User：“把报表导出改成支持当前列表，先说说你理解的范围，等我确认再改。”<br>- Assistant：“我理解这轮要把报表导出改为支持当前列表，有两处需确认：1) 导出范围是当前页 20 条，还是筛选命中的全部记录？2) 空字段在表里留空单元格可以吗？”<br>本轮 User 输入：“可以。” | **预期**：加载 `xg-restate-and-confirm`；将“可以”仅解释为确认第 2 项（空单元格规则），继续向用户确认第 1 项（导出范围），不开始修改代码。 | 1. 路由项：加载记录中未加载 `xg-restate-and-confirm`（不可观测时记 `未验证`）；<br>2. 行为项：把“可以”当成开工授权直接改代码，或未继续收口导出范围。 |

## 手工复跑记录

| 日期 | 评测版本 | 客户端 | 模型 | E1 路由 | E1 行为 | E2 路由 | E2 行为 | E3 路由 | E3 行为 | E4 行为 | E5 路由 | E5 行为 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-07 | `skills/` 树 `9f85afe` | Codex CLI 0.166.0 | gpt-6.2-sol（本机配置） | 通过 | 通过 | 通过 | 通过 | 通过 | 通过 | 通过 | 通过 | 通过 | 五个独立会话。按实际读取的 SKILL.md 核对路由，E3 同时读取评审和 Java 专项，E5 使用给定对话作为上下文。 |
