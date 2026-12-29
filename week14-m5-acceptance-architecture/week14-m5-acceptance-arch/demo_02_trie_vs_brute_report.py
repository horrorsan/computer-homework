"""动手 2：M5 验收用暴力匹配 O(N·L) vs Trie O(L+K) 性能对比表"""
import time
from typing import Dict, List


class MiniTrie:
    def __init__(self):
        self.root: Dict = {}

    def insert(self, word: str):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["#"] = word

    def autocomplete(self, prefix: str, limit: int = 5) -> List[str]:
        node = self.root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        res: List[str] = []

        def dfs(curr: Dict):
            if len(res) >= limit:
                return
            if "#" in curr:
                res.append(curr["#"])
            for k, v in curr.items():
                if k != "#":
                    dfs(v)

        dfs(node)
        return res


def brute_search(vocab: List[str], prefix: str, limit: int = 5) -> List[str]:
    out = []
    for w in vocab:
        if w.startswith(prefix):
            out.append(w)
            if len(out) >= limit:
                break
    return out


def main():
    print("| 词表规模 | 暴力扫描 300 次 (ms) | Trie 查询 300 次 (ms) | 加速比 |")
    print("| --- | --- | --- | --- |")
    for n in [100, 1000, 10000]:
        vocab = [f"cmd_{i:05d}_item" for i in range(n)] + ["use_red_potion", "use_blue_potion", "use_key"]
        trie = MiniTrie()
        for w in vocab:
            trie.insert(w)

        t0 = time.perf_counter()
        for _ in range(300):
            brute_search(vocab, "use_", 5)
        tb = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        for _ in range(300):
            trie.autocomplete("use_", 5)
        tt = (time.perf_counter() - t1) * 1000
        print(f"| {n:<8d} | {tb:<20.3f} | {tt:<21.3f} | {tb / max(tt, 1e-6):.1f}x |")


if __name__ == "__main__":
    main()
