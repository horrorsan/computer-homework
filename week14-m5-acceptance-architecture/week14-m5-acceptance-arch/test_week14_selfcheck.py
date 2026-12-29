"""第 14 周一键自测脚本（M5 贪心调度 + 大项目架构契约双验证）"""
from demo_01_compound_greedy_scheduler import CompoundGreedyScheduler
from demo_02_trie_vs_brute_report import MiniTrie
from demo_03_event_bus_contract import EventBus, WorldState


def run_checks():
    sch = CompoundGreedyScheduler()
    cmds = sch.split_and_parse("攻击史莱姆，打开铁门，然后捡起钥匙，再使用红色药水")
    ordered, blocked = sch.schedule(cmds, {"hp": 10, "has_key": False})

    trie = MiniTrie()
    for w in ["use_red_potion", "use_key", "open_chest"]:
        trie.insert(w)

    bus = EventBus()
    state = WorldState()
    received = []
    bus.subscribe("hero_moved", lambda p: received.append(p["to"]))
    bus.publish("hero_moved", {"from": (0, 0), "to": (0, 1)})

    checks = [
        ("1. 复合指令正确切分为 4 条 Command", len(cmds) == 4),
        ("2. 贪心调度将生存动作 '使用红色药水' 排在首位", ordered[0].action == "use_item"),
        ("3. 无钥匙时正确拦截 '打开铁门' 并给出原因", len(blocked) == 1 and "缺少钥匙" in blocked[0]),
        ("4. Trie 前缀 'use_' 返回正确补全列表", len(trie.autocomplete("use_")) == 2),
        ("5. EventBus 发布-订阅正常投递载荷", received == [(0, 1)]),
        ("6. WorldState 基础契约可正常初始化", state.hero_hp == 100 and state.turn == 0),
    ]
    passed = sum(1 for _, ok in checks if ok)
    for title, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {title}")
    print("-" * 62)
    if passed == len(checks):
        print(f"ALL {passed} CHECKS PASSED! Ready for Week 14 M5 Acceptance & Architecture Freeze.")
    else:
        raise SystemExit(f"{len(checks) - passed} check(s) failed.")


if __name__ == "__main__":
    run_checks()
