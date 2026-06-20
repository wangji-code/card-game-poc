# 卡牌游戏详细设计文档（示例）

此文档为 `DESIGN.md` 的展开版本，包含示例数据模型、API 约定、状态机、随机策略与测试方案，供团队快速落地 PoC 与后续开发。

## 1. 目标

- 目标：实现一个可重复、易测试且可部署的卡牌对战引擎 PoC，用以验证回合流程、结算与同步策略。
- 范围：2 名玩家的基本出牌/攻击/生命结算；支持可复现随机数（seed）；提供 REST API 与事件消息模型。

## 2. 游戏概述（简要）

- 每名玩家有手牌、场上随从（卡牌实体）、生命值与法力/资源。
- 回合流程：回合开始 -> 增资源/抽牌 -> 玩家行动（出牌/攻击/技能）-> 结算瞬时效果 -> 回合结束。

## 3. 卡牌与数据模型示例

JSON 示例（卡牌定义）：

```json
{
  "id": "card_001",
  "name": "战士",
  "cost": 2,
  "attack": 3,
  "hp": 2,
  "type": "minion",
  "abilities": ["charge"]
}
```

Python dataclass 示例：

```python
from dataclasses import dataclass
from typing import List

@dataclass
class CardDef:
    id: str
    name: str
    cost: int
    attack: int
    hp: int
    type: str
    abilities: List[str]
```

游戏运行时实体（示例）：

```json
{
  "player_id": "p1",
  "hp": 20,
  "mana": 3,
  "hand": ["card_001", "card_002"],
  "board": [ {"instance_id":"i1","card_id":"card_001","atk":3,"hp":2} ]
}
```

## 4. 核心状态机与回合流程

- 状态枚举：`waiting` -> `turn_start` -> `action` -> `resolving` -> `turn_end` -> `finished`
- 每个 action 包含发起者、动作类型（play/attack/ability）、目标与时间戳。
- 结算采用同步顺序（服务器单线程事件队列）以确保确定性与可复现性。

状态转换示例：

- 当玩家 A 发起 `play_card`：
  - 验证资源与合法性
  - 扣除资源、移除手牌、创建 board 实例
  - 入队 `on_play` 触发效果到事件队列，依序执行

## 5. API 设计（REST + WebSocket 事件）

REST（控制类）示例：

- POST /api/v1/match  -> 创建新对局，返回 `match_id` 和初始状态
- POST /api/v1/match/{match_id}/action -> 提交动作（body 包含 player_id, action_type, payload）
- GET /api/v1/match/{match_id}/state -> 拉取当前同步状态

动作请求示例：

```json
POST /api/v1/match/abcd123/action
{
  "player_id": "p1",
  "action": "play_card",
  "payload": {"card_instance_id": "card_001"},
  "seed": 12345
}
```

WebSocket（事件推送）：

- 服务端在状态变化后推送事件：`{ "type": "state_update", "state": { ... } }`
- 关键事件类型：`action_accepted`, `action_rejected`, `state_update`, `match_end`。

设计注意：REST 用于授权/提交动作与查询，WebSocket 用于低延迟推送实时状态。

## 6. 随机性与一致性（seed 策略）

- 所有随机行为（例如抽牌顺序、技能随机目标）应来源可复现的 PRNG，服务器端在 `match` 创建时生成并记录 `seed`。
- 客户端可以传入 `seed` 段用于回放/调试，但生产环境由服务器负责控制。

示例：使用 `xorshift32` 或 `PCG`，每个动作可从主 PRNG 取得子流来避免交叉污染。

## 7. 错误处理与冲突解决

- 动作接收：先验证动作是否合法（资源、回合、目标），不合法返回 `action_rejected`。
- 同步执行队列保证动作按到达顺序处理；若检测到重放/延迟导致的冲突（例如已过期的动作），返回错误并提供最新 `state`。

## 8. 日志与事件追踪（审计）

- 每个 `action` 与 `state` 变更记录到事件日志（Append-only），用于回放与调试。
- 事件记录字段：`timestamp, match_id, seq_no, player_id, action, payload, result, seed`。

## 9. 测试策略

- 单元测试：对 `rules`、`card effects`、`edge cases` 做覆盖。
- 集成测试：整轮对局回放（包括随机 seed 可复现）
- 回归测试：对已知 bug 写入回归用例。

示例测试用例矩阵：

- 边界：0 生命、过载资源、空手出牌、重复触发效果
- 随机：使用固定 `seed` 的抽牌顺序回放
- 并发：模拟多个玩家快速提交动作，确认队列与序号一致性

自动化建议：在 CI 中加入：`
- pytest (单元/集成)`
- lint（flake8/ruff 或等价工具）
- type check（mypy 或 pyright）

## 10. 性能目标与监控指标

- PoC 目标：单实例每秒能处理 50-200 个动作（目标取决于规则复杂度）。
- 指标：动作处理时延（p95/p99）、事件队列长度、每分钟对局数、CPU/内存使用。

## 11. 部署与运维建议

- PoC：Docker 容器 + 简单单点服务
- 生产：Kubernetes（水平扩展对战分片），使用 Redis/Kafka 做事件持久化或消息总线（视规模）
- 备份：事件日志定期归档到对象存储

## 12. 安全与作弊防范

- 所有关键校验在服务器端执行，客户端仅作展示与输入收集。
- 使用签名或 token 确保动作来源，防止重放攻击（seq_no + ttl）。

## 13. 接口示例：实现细节（伪码）

动作处理伪码：

```python
def handle_action(match, action):
    if not valid_action(match, action):
        return reject(action, reason="invalid")
    seq = match.next_seq()
    event = apply_action(match, action)
    match.append_event(seq, event)
    broadcast_state(match)
    return accept(seq)
```

## 14. 验收准则（PoC）

- 能够在服务器端用固定 seed 完整回放一局对战且结果稳定。
- CI 能跑通单元与集成测试且主分支通过静态检查。

## 15. 开放问题（待决策）

- 是否支持客户端预测（client-side prediction）以降低感知延迟？
- 未来是否引入可编程卡牌脚本（DSL）来支持复杂效果？

---

附录：快速数据模型与 API 示例位于 `poC/` 目录中的示例实现，可作为起点。
