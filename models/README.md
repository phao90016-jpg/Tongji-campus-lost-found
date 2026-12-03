# 模型源文件

所有图的源文件放这里，**一图一 PR**。文档中引用渲染后的图，不贴截图。

## 目录

| 目录 | 内容 | 格式 |
|---|---|---|
| `usecase/` | 用例图（参与者边界图 + 分增量主链路） | PlantUML `.puml` |
| `class/` | 领域类图 | PlantUML `.puml` |
| `state/` | 状态图 | PlantUML `.puml`（文档内另用 Mermaid 便于 GitHub 直接渲染） |
| `sequence/` | 顺序图、活动图 | PlantUML `.puml` |

## 文件清单

| 文件 | 内容 | 对应文档 |
|---|---|---|
| `usecase/usecase-actors.puml` | 参与者与系统边界 | [用例图](../docs/03-需求分析模型/用例图.md) §3.1 |
| `usecase/usecase-v01.puml` | v0.1 主链路（发布→检索→认领→审核→交接） | 同上 §3.2 |
| `usecase/usecase-v02.puml` | v0.2 主链路（举报/通知/统计/权限） | 同上 §3.3 |
| `usecase/usecase-v03.puml` | v0.3 主链路（相似推荐与报表导出） | 同上 §3.4 |
| `class/domain.puml` | 领域类图（29 个分析类） | [类图与CRC](../docs/03-需求分析模型/类图与CRC.md) §2 |
| `state/item-state.puml` | 发布状态图 | [状态图与顺序图](../docs/03-需求分析模型/状态图与顺序图.md) §1.1 |
| `state/claim-state.puml` | 认领申请状态图 | 同上 §1.2 |
| [`sequence/sd01-submit-claim.puml`](sequence/sd01-submit-claim.puml) | SD-01 提交认领申请（UC-15） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd02-final-review.puml`](sequence/sd02-final-review.puml) | SD-02 审核员终审（UC-18） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd03-handover.puml`](sequence/sd03-handover.puml) | SD-03 领取人确认交接（UC-19） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd04-notify-fallback.puml`](sequence/sd04-notify-fallback.puml) | SD-04 通知投递与降级（UC-20、UC-28） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd05-first-review.puml`](sequence/sd05-first-review.puml) | SD-05 拾取者初审（UC-17） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd06-publish-found.puml`](sequence/sd06-publish-found.puml) | SD-06 发布招领（UC-06） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd07-withdraw-claim.puml`](sequence/sd07-withdraw-claim.puml) | SD-07 撤回与限次重申（UC-16、UC-15） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd08-supplement.puml`](sequence/sd08-supplement.puml) | SD-08 补交材料与到期处理（UC-17、UC-18） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd09-duty-takeover.puml`](sequence/sd09-duty-takeover.puml) | SD-09 超时跟进与值班接手（UC-32） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd10-close-unfulfilled.puml`](sequence/sd10-close-unfulfilled.puml) | SD-10 核实未交付后结束认领（UC-19） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd11-expire-and-close.puml`](sequence/sd11-expire-and-close.puml) | SD-11 公示到期与交接后自动关闭（UC-21） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| [`sequence/sd12-pickup-arrangement.puml`](sequence/sd12-pickup-arrangement.puml) | SD-12 更新与查看领取安排（UC-19） | [顺序图索引](../docs/03-需求分析模型/第12周-C-顺序图索引.md) |
| `sequence/act-uc06-publish-found.puml` | 活动图：发布招领 | [SRS](../docs/02-需求规约/SRS-v1.0.md) §4.1 |
| `sequence/act-uc15-submit-claim.puml` | 活动图：提交认领 | 同上 §4.2 |
| `sequence/act-uc18-final-review.puml` | 活动图：终审 | 同上 §4.3 |
| `sequence/act-uc19-handover.puml` | 活动图：领取人确认交接 | 同上 §4.4 |

## 渲染

```bash
# 单张
java -jar scripts/tools/plantuml.jar -tpng -charset UTF-8 models/usecase/usecase-v01.puml
# 全部（输出到 docs/assets/）
python scripts/render_models.py
```

> `scripts/tools/plantuml.jar` 不入库（22MB），首次使用按 [scripts/README.md](../scripts/README.md) 下载；
> 已渲染的 PNG 入库到 `docs/assets/`，保证评审时无需 Java 也能看图。

## 命名约定

```
<类型>-<编号>-<简述>.puml
例：usecase-v01.puml
    act-uc18-final-review.puml
    sd02-final-review.puml
```

## 为什么用源文件

- 可版本化、可 diff、可评审
- 改一个状态不用重画整张图
- 与"文档即代码"一致：图也是代码
- 渲染命令可复跑，评审时能当场验证"图是真的"

## 自查

- [x] 语法能渲染（CI 校验 `scripts/render_models.py --check`）
- [x] 与 SRS 编号一致（UC-、AC-、REQ-）
- [x] 与追溯矩阵对应
- [x] 图与文档文字描述一致（改图同步改文，反之亦然）
