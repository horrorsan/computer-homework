"""动手 3：大项目 EventBus 发布-订阅解耦演示（同层模块不相互 import）"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable, Dict, List


@dataclass
class WorldState:
    turn: int = 0
    hero_hp: int = 100
    inventory: List[str] = field(default_factory=list)
    log: List[str] = field(default_factory=list)


class EventBus:
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: Callable) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event_name: str, payload: dict) -> None:
        for h in self._handlers.get(event_name, []):
            h(payload)


def main():
    bus = EventBus()
    state = WorldState(turn=1)

    # 订阅方 1：日志模块
    bus.subscribe("item_picked", lambda p: state.log.append(f"[LOG] 拾取道具 {p['item_id']}"))
    # 订阅方 2：装备推荐模块（M2）
    bus.subscribe("item_picked", lambda p: state.log.append(f"[M2]  已将 {p['item_id']} 加入装备检索索引"))
    # 订阅方 3：引擎统一更新 WorldState
    bus.subscribe("item_picked", lambda p: state.inventory.append(p["item_id"]))

    # 发布方（M1）：只发事件，完全不知道谁在监听
    bus.publish("item_picked", {"item_id": "iron_sword", "weight": 4})

    print("WorldState.inventory:", state.inventory)
    for line in state.log:
        print(" ", line)


if __name__ == "__main__":
    main()
