"""动手 1：体验哈希指令注册表与结构化 Command 解析"""
from parser_core import build_default_parser


def main():
    parser = build_default_parser()
    samples = [
        "打开宝箱",
        "使用红色药水",
        "攻击 史莱姆",
        "use red potion",
        "open chest",
        "飞向月球",
    ]
    for text in samples:
        cmd = parser.parse(text)
        if cmd.valid:
            print(f"[OK]   输入='{text}' -> action={cmd.action}, target='{cmd.target}', priority={cmd.priority}")
        else:
            print(f"[MISS] 输入='{text}' -> 未识别，补全建议={cmd.suggestions}")


if __name__ == "__main__":
    main()
