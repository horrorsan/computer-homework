"""动手 4：贪心多指令调度器（按优先级决定执行顺序）"""
from parser_core import GreedyScheduler, build_default_parser


def main():
    parser = build_default_parser()
    raw_inputs = ["攻击史莱姆", "打开宝箱", "捡起钥匙", "使用红色药水"]
    cmds = [parser.parse(t) for t in raw_inputs]

    print("原始输入顺序:", [f"{c.raw_text}(prio={c.priority})" for c in cmds])
    ordered = GreedyScheduler.schedule(cmds)
    print("贪心调度顺序:", [f"{c.raw_text}(prio={c.priority})" for c in ordered])


if __name__ == "__main__":
    main()
