"""动手 1：复合指令切分 + 状态过滤 + 贪心调度（M5-3 验收样板）"""
from dataclasses import dataclass
import re
from typing import Dict, List, Tuple


@dataclass
class ParsedCmd:
    raw: str
    action: str
    target: str
    priority: int
    requires_key: bool = False


class CompoundGreedyScheduler:
    SPLIT_PATTERN = re.compile(r"[，,;；]+|然后|再|(?i:\bthen\b)|(?i:\band\b)")
    RULES = {
        "使用": ("use_item", 10, False),
        "喝下": ("use_item", 10, False),
        "捡起": ("pickup", 7, False),
        "拾取": ("pickup", 7, False),
        "打开": ("open", 6, True),
        "攻击": ("attack", 5, False),
    }

    def split_and_parse(self, text: str) -> List[ParsedCmd]:
        parts = [p.strip().lstrip("先") for p in self.SPLIT_PATTERN.split(text) if p.strip()]
        cmds: List[ParsedCmd] = []
        for p in parts:
            kw = p[:2]
            if kw in self.RULES:
                act, prio, req_key = self.RULES[kw]
                need_key = req_key and ("门" in p)
                cmds.append(ParsedCmd(p, act, p[2:], prio, need_key))
        return cmds

    def schedule(self, cmds: List[ParsedCmd], hero_state: Dict) -> Tuple[List[ParsedCmd], List[str]]:
        has_key = hero_state.get("has_key", False)
        executable: List[ParsedCmd] = []
        blocked_reasons: List[str] = []

        for c in cmds:
            if c.requires_key and not has_key:
                blocked_reasons.append(f"[跳过] '{c.raw}' -> 缺少钥匙，无法开门")
            else:
                executable.append(c)

        executable.sort(key=lambda x: x.priority, reverse=True)
        return executable, blocked_reasons


def main():
    scheduler = CompoundGreedyScheduler()
    raw = "攻击史莱姆，打开铁门，然后捡起钥匙，再使用红色药水"
    cmds = scheduler.split_and_parse(raw)
    hero_state = {"hp": 15, "has_key": False}

    ordered, blocked = scheduler.schedule(cmds, hero_state)
    print("原始复合指令:", raw)
    print("贪心执行序列:", [f"{c.raw}(prio={c.priority})" for c in ordered])
    for r in blocked:
        print(" ", r)


if __name__ == "__main__":
    main()
