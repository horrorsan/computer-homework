"""第 13 周一键自测脚本（M5-1 & M5-2 核心验证）"""
from parser_core import GreedyScheduler, build_default_parser


def run_checks():
    parser = build_default_parser()

    valid_cases = ["打开宝箱", "使用红色药水", "攻击史莱姆", "use red potion", "open chest"]
    invalid_cases = ["", "   ", "飞向月球"]

    valid_ok = all(parser.parse(t).valid for t in valid_cases)
    invalid_ok = all(not parser.parse(t).valid for t in invalid_cases)

    cands_cn = parser.trie.autocomplete("打", limit=5)
    cands_en = parser.trie.autocomplete("use", limit=5)

    cmds = [parser.parse(t) for t in ["攻击史莱姆", "使用红色药水", "打开宝箱"]]
    ordered = GreedyScheduler.schedule(cmds)

    checks = [
        ("1. 5 条中英文有效指令全部解析成功", valid_ok),
        ("2. 3 条无效/空白输入安全返回 valid=False", invalid_ok),
        ("3. 中文前缀 '打' 自动补全返回候选", len(cands_cn) >= 2 and "打开宝箱" in cands_cn),
        ("4. 英文前缀 'use' 自动补全返回候选", len(cands_en) >= 2 and "use red potion" in cands_en),
        ("5. 不存在的前缀安全返回空列表", parser.trie.autocomplete("xyz_none") == []),
        ("6. 贪心调度将高优先级 '使用红色药水' 排在首位", ordered[0].action == "use_item"),
    ]

    passed = 0
    for title, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {title}")
        if ok:
            passed += 1

    print("-" * 52)
    if passed == len(checks):
        print(f"ALL {passed} CHECKS PASSED! Ready for Week 13 Check.")
    else:
        raise SystemExit(f"{len(checks) - passed} check(s) failed.")


if __name__ == "__main__":
    run_checks()
