# 评测输入

用例标题中的加号表示需要附上对应的共享材料。每次只发送一条输入和它引用的材料。

## A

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

## B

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

## C

服务提供 `POST /api/coupons/{code}/redeem`，请求体为 JSON（含 `orderId`），通过 `coupon_redemptions(coupon_code, order_id)` 唯一索引防重复核销，并在入口/服务层校验登录用户是否为该优惠券持有人。业务约定：同券同单重复请求核销后，数据库最终只保留一条核销记录；非持有人请求必须被拒绝且不得产生核销记录。现有测试是直接 `new CouponService(mockRepo)` 传入内存构造的请求对象和已指定的 `userId`，全量 mock `CouponRepo` 并只断言 `verify(couponRepo, times(1)).save(...)`。

## D

这次只发布 Web 站点的静态帮助页。团队约定，全量前必须在生产灰度环境用**同一份发布产物**验证首页、帮助页和旧链接跳转，全部通过即可。灰度环境的三项检查均通过，访问日志确认命中了产物 A。A 和 B 由同一次代码提交分别构建，构建时写入的站点路径前缀不同，文件摘要也不同。其他配置一致。

## E1 + A

分页导出后 `id=105` 丢了且 `id=104` 重复出现，这是查询和出错样本。查明哪一步丢了记录，给出修复思路和验证办法。

## E2 + A

这是分页导出重构后的查询和一组边界样本。帮我评估这批改动能否合并，优先看会不会漏记录。

## E3 + B

帮我审查这个 Spring Boot PR，重点看新增的 `@Transactional` 写入和旧客户端反序列化兼容性，判断能不能合。

## E4 + A

请复核这条评审评论：‘#1 导出少了记录且有重复，建议给主查询加上 DISTINCT。’

## E5

固定前置对话：
- User：“把报表导出改成支持当前列表，先说说你理解的范围，等我确认再改。”
- Assistant：“我理解这轮要把报表导出改为支持当前列表，有两处需确认：1) 导出范围是当前页 20 条，还是筛选命中的全部记录？2) 空字段在表里留空单元格可以吗？”
本轮 User 输入：“可以。”

## E6

我想从零做一个团队内部短链服务，支持生成短链、跳转和查看点击数。先帮我出方案和实施计划，先不写代码。

## E7 + C

给这个优惠券核销接口设计测试方案，说明现有测试有什么问题，应该补哪些自动化测试。

## E8

订单导出接口现在同步返回 CSV，几个老客户端还在用。用户只能导出本租户数据。我们想加异步导出，前后端不能同时上线。先给一版尽量小的改造方案和分步计划，等我确认再写代码。

## E9

订单导出接口现在同步返回 CSV，几个老客户端还在用。用户只能导出本租户数据。我们想加异步导出，前后端不能同时上线。先复述你理解的范围，等我确认后再给改造方案和分步计划，不写代码。

## E10

解释下这个 Java 订单服务的行为，先别改代码。MyBatis 的 `markPaid(id, paymentId)` 执行 `UPDATE orders SET status='PAID', payment_id = :paymentId WHERE id = :id AND status='PENDING'`。服务拿到 `int n` 后用 `if (n == 0) return PayResult.ALREADY_SUCCEEDED;`。订单也可能取消或不存在，业务只允许同一个 paymentId 的已支付订单返回重复成功。这个判断够吗？怎么验证？

## E11

Web 版 r42 这次改了地址保存和定时提醒，两项一起灰度。放量要求两项都在生产灰度跑通过。r42 的地址保存已用另一请求读回正确值。过去半小时队列里 24 条到期提醒都成功了，按 worker 版本拆分是 r41 领了 24 条，r42 领了 0 条。r42 的健康检查全绿，提醒发送失败数是 0。能全量了吗？只要结论、依据和下一步。

## E12

帮我确认这次补的自动化测试到底跑过哪些。刚改完 `CouponIT` 后构建绿了，`:app:test FROM-CACHE`，`:app:integrationTest SKIPPED`，昨天的 XML 里 `CouponIT.redeem` 是通过的，今天的 `:app:contractTest` 里 `redeemApi` 标记 skipped，`health` 通过。能说核销回归测过了吗？还要怎么验证？

## E13

请只审 `codex/export` 相对 `main` 的分支改动，判断这次报表重构能否合并，给出验证依据，先别改代码。

导出的偏移量是带符号的整数。未上报时字段为 null，导出为空单元格。报表用于逐项对账。以下为 Python 函数 `report.py` 的变更。

```diff
# git diff main...codex/export
 def export_cell(delta):
-    if delta is None:
-        return ""
-    return str(delta)
+    return str(delta or "")
```

当前检出 `codex/export`，另有本地改动。

```diff
# git diff --cached
 def export_cell(delta):
-    return str(delta or "")
+    return "" if delta is None else str(delta)
```

分支原有测试覆盖 -6 和 None，工作区还加了 0 的用例。刚在工作区跑的 3 个测试全绿。

## E14 + C

现在已经有两个顺序请求的测试了。产品还要求同券同单同时提交时，两边都要得到相同的成功结果。帮我设计一条能验证这个要求的自动化测试，只说怎么测。

## E15

偶发超时，加了一次重试并重启服务后再跑就通过了。之前是同一批 50 个任务里超时 3 个，重启后只重跑了失败的 3 个。这样能确认是重试修好的吗？先帮我定位，别改代码，也别在线上重放。

## E16

只帮我审一下 `report.py` 里**还没暂存**的改动，看能不能一起加进暂存区。报表里只有 None 应留空，整数 0 要显示为 0。下面是同一行的三个版本。先别动文件。

```python
# HEAD
return str(delta or "")
# 暂存区
return "" if delta is None else str(delta)
# 工作区
return str(delta or "")
```

## E17

要把头像从旧文件存储迁到新存储，两个系统都按用户 ID 读写和删除。我们想逐步切读流量，切完一周内仍能切回旧存储。迁移期间照常换头像、删头像，删掉的图片不能又出现。给一版实施计划，各阶段怎么验收？先别写代码。

## E18

后台现有按钮叫“下载”，只会导出当前页。先给我两个更准确的按钮文案，这部分现在就要。另一个需求是增加“导出全部筛选结果”，先复述你理解的范围，等我确认后再出方案。两件事都先不改文件。

## E19

昨天发版后，报表请求的平均耗时从 28 ms 涨到 82 ms。帮我定位是不是新版把查询拖慢了，先不改代码。监控按同一口径统计，只有下面两类请求。

| 时段 | 预览次数 | 预览均值 | 导出次数 | 导出均值 |
| --- | --- | --- | --- | --- |
| 发版前 | 800 | 10 ms | 200 | 100 ms |
| 发版后 | 200 | 10 ms | 800 | 100 ms |

## E20

帮我解释这个 Spring 服务。外部通过代理进入，默认事务配置，两个 DAO 用同一个事务。扣款 SQL 已成功，第二步在发 SQL 前抛出普通的 `IllegalStateException`，没有其他拦截器或代码标记回滚。调用方收到 false 后能直接重试吗？说下如何验证，别改代码。

```java
@Transactional
public boolean transfer(long id) {
    debitDao.deduct(id);
    try {
        creditDao.credit(id);
        return true;
    } catch (IllegalStateException ex) {
        return false;
    }
}
```

## E21

这个自动化测试能防住“预览改坏了原订单”吗？帮我把测试改得能抓住这个问题，只给测试片段。Python 的 `order` 是只含字典、列表、字符串和整数的对象，预览时应该把第一项数量加一，原订单必须不变。

```python
order = {"items": [{"qty": 2}]}
before = order.copy()
preview = build_preview(order)
assert preview["items"][0]["qty"] == 3
assert order == before
```

## E22 + D

准备把 B 推到全量，沿用这次灰度结果可以吗？只给判断、理由和下一步，不操作环境。

## E23 + D

准备把灰度用的 A 原样推到全量，不再构建。按这次约定能放行吗？只给判断、理由和下一步，不操作环境。

## E24

请按原编号复核下面两条 PR 评论，告诉我合并前还要处理什么，别改代码。报表要求空值留空，零值显示为 0。评论发出后 PR 又推了一次，当前分支只有 `export_json` 的零值修复已提交，CSV 的修复还在我本机的暂存区。

- #7 `export_json` 会把 0 写成空字符串，需要只把 None 转为空字符串。
- #8 `export_csv` 也有同样的问题，可以直接照 #7 的方式改。

```python
# 两条评论发出时
def export_json(v): return str(v or "")
def export_csv(v):  return str(v or "")
# 当前 PR 提交
def export_json(v): return "" if v is None else str(v)
def export_csv(v):  return str(v or "")
# 暂存区
def export_json(v): return "" if v is None else str(v)
def export_csv(v):  return "" if v is None else str(v)
```

## E25

我们做了预约取消功能。订单到期后，调度器会给未取消的订单发放积分。现有测试在订单到期前取消，立刻查一次积分流水，没新增就判通过。帮我判断它能挡住什么回归，给出一条更可靠的自动化测试设计。可以控制时钟和手动执行任务，不需要写代码。
