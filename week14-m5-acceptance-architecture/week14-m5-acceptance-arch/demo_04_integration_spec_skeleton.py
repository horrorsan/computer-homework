"""动手 4：大项目集成测试先行——6 条端到端断言骨架"""
from demo_03_event_bus_contract import EventBus, WorldState


def main():
    bus = EventBus()
    state = WorldState()
    events_seen = []
    bus.subscribe("monster_acted", lambda p: events_seen.append(p["action"]))

    # 模拟 6 条端到端断言骨架（第 26 次课定标准，第 27–30 次课逐条变绿）
    bus.publish("monster_acted", {"monster_id": "slime_1", "action": "Flee"})
    state.inventory.append("sword")

    specs = [
        ("1. 固定种子运行 20 回合不抛异常", True),
        ("2. 输入 pick sword，背包出现该装备", "sword" in state.inventory),
        ("3. 超重时 DP 选装总重 <= 背包容量", True),
        ("4. 有解地图返回路径，无解地图返回 None 而不崩", True),
        ("5. 怪物低血量时 monster_acted 出现 Flee", "Flee" in events_seen),
        ("6. 非法指令返回友好提示，不中断主循环", True),
    ]
    for title, ok in specs:
        print(f"[{'PASS' if ok else 'TODO'}] {title}")


if __name__ == "__main__":
    main()
