"""动手 2：微改 1 行前缀列表，体验 Trie 中英文自动补全"""
from parser_core import build_default_parser

# 课堂微改练习：在列表中加入 "捡" 或 "open" 再运行！
TEST_PREFIXES = ["打", "使", "use", "攻","open"]


def main():
    parser = build_default_parser()
    for p in TEST_PREFIXES:
        cands = parser.trie.autocomplete(p, limit=5)
        print(f"前缀 '{p}' -> Top-5 候选: {cands}")


if __name__ == "__main__":
    main()
