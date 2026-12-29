"""HeroDungeon M5 玩家指令解析核心模块（零依赖，仅使用 Python 标准库）"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Command:
    raw_text: str
    action: str
    target: str = ""
    priority: int = 1
    valid: bool = True
    suggestions: List[str] = field(default_factory=list)


class TrieNode:
    def __init__(self):
        self.children: Dict[str, "TrieNode"] = {}
        self.is_end: bool = False
        self.word: Optional[str] = None


class Trie:
    """前缀树：支持 O(L) 插入、前缀判断与 Top-K 自动补全"""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word.strip().lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.word = word.strip()

    def _find_node(self, prefix: str) -> Optional[TrieNode]:
        node = self.root
        for ch in prefix.strip().lower():
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def starts_with(self, prefix: str) -> bool:
        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, limit: int = 5) -> List[str]:
        start_node = self._find_node(prefix)
        if start_node is None:
            return []
        results: List[str] = []

        def dfs(curr: TrieNode):
            if len(results) >= limit:
                return
            if curr.is_end and curr.word is not None:
                results.append(curr.word)
            for ch in sorted(curr.children.keys()):
                dfs(curr.children[ch])
                if len(results) >= limit:
                    return

        dfs(start_node)
        return results


class CommandRegistry:
    """哈希表指令注册表：动词前缀/精确键 -> (action, priority)"""

    def __init__(self):
        self._table: Dict[str, Tuple[str, int]] = {}

    def register(self, keyword: str, action: str, priority: int = 1) -> None:
        self._table[keyword.strip().lower()] = (action, priority)

    def lookup(self, keyword: str) -> Optional[Tuple[str, int]]:
        return self._table.get(keyword.strip().lower())

    @property
    def keywords(self) -> List[str]:
        return list(self._table.keys())


class CommandParser:
    """统一指令解析器：整合哈希注册表 + Trie 自动补全"""

    PUNCT = "，。！？,.!?;；"

    def __init__(self, registry: CommandRegistry, trie: Trie):
        self.registry = registry
        self.trie = trie

    def normalize(self, text: str) -> str:
        cleaned = text.strip()
        for ch in self.PUNCT:
            cleaned = cleaned.replace(ch, " ")
        return " ".join(cleaned.split())

    def parse(self, raw_text: str) -> Command:
        norm = self.normalize(raw_text)
        if not norm:
            return Command(raw_text=raw_text, action="invalid", valid=False)

        # 1) 英文/空格分词优先精确查哈希表
        parts = norm.split(" ", 1)
        hit = self.registry.lookup(parts[0])
        if hit:
            action, prio = hit
            target = parts[1] if len(parts) > 1 else ""
            return Command(raw_text=raw_text, action=action, target=target, priority=prio, valid=True)

        # 2) 中文无空格指令按 2 字动词前缀查哈希表
        if len(norm) >= 2:
            hit2 = self.registry.lookup(norm[:2])
            if hit2:
                action, prio = hit2
                return Command(raw_text=raw_text, action=action, target=norm[2:], priority=prio, valid=True)

        # 3) 未命中时用 Trie 给出自动补全建议
        suggestions = self.trie.autocomplete(norm[:2], limit=5)
        return Command(raw_text=raw_text, action="unknown", valid=False, suggestions=suggestions)


class GreedyScheduler:
    """贪心多指令调度器：按优先级从高到低依次执行"""

    @staticmethod
    def schedule(commands: List[Command]) -> List[Command]:
        valid_cmds = [c for c in commands if c.valid]
        return sorted(valid_cmds, key=lambda c: c.priority, reverse=True)


def build_default_parser() -> CommandParser:
    reg = CommandRegistry()
    templates = [
        ("闪避", "dodge", 8),        
        ("休息", "rest", 2),
        ("rest", "rest", 2),
        ("使用", "use_item", 10),
        ("use", "use_item", 10),
        ("喝下", "use_item", 10),
        ("捡起", "pickup", 7),
        ("pickup", "pickup", 7),
        ("打开", "open", 6),
        ("open", "open", 6),
        ("攻击", "attack", 5),
        ("attack", "attack", 5),
        ("移动", "move", 3),
        ("go", "move", 3),
    ]
    for kw, act, prio in templates:
        reg.register(kw, act, prio)

    trie = Trie()
    vocab = [
        "闪避突袭","休息回血","打开宝箱", "打开木门", "打开铁门", "打击怪物",
        "使用红色药水", "使用蓝色药水", "使用铜钥匙",
        "攻击史莱姆", "攻击骷髅兵", "捡起金币", "捡起钥匙",
        "use red potion", "use blue potion", "use key",
        "open chest", "open door", "attack slime", "go north","rest a while"
    ]
    for w in vocab:
        trie.insert(w)
    return CommandParser(reg, trie)
