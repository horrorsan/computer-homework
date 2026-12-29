# 第 13 周学生课堂实操指南（Windows + VS Code / PyCharm ）

> **原则**：概念演示代码直接点 ▶ 运行，不要照着敲！先跑通 → 看现象 → 微改 1 行看变化，把时间留给下半场写自己的 `CommandRegistry` 和 `Trie`。

## 0. 环境检查（1 分钟）
1. 用 **VS Code** 或 **PyCharm** 打开课程项目文件夹（本套脚本**仅使用 Python 标准库**，无需 `pip install`）。
2. 确认打开 `demos/week13-trie-parser/` 目录，能看到 6 个文件：`parser_core.py`、`demo_01_hash_registry.py`、`demo_02_trie_autocomplete.py`、`demo_03_brute_vs_trie_bench.py`、`demo_04_greedy_scheduler.py`、`test_week13_selfcheck.py`。

## 步骤 1：体验哈希指令注册表（5 分钟）
- **点哪里**：打开 `demo_01_hash_registry.py` → 点击右上角绿色运行按钮 **▶**。
- **看到什么算成功**：终端依次把“打开 宝箱”“使用 红色药水”“攻击 史莱姆”解析为结构化 `Command` 对象，无效指令“飞向月球”安全提示未识别并给出建议。

## 步骤 2：体验 Trie 前缀自动补全（5 分钟）
- **点哪里**：打开 `demo_02_trie_autocomplete.py` → 点击 **▶** 运行。
- **看到什么算成功**：输入前缀“打”返回 `['打开宝箱', '打开木门', '打击怪物']`，输入“use”返回英文药水/钥匙指令。
- **动手微改**：在 `TEST_PREFIXES` 列表中加入 `"捡"` 或 `"open"`，再点 **▶** 看结果。

## 步骤 3：对比暴力扫描与 Trie 的查询速度（5 分钟）
- **点哪里**：打开 `demo_03_brute_vs_trie_bench.py` → 点击 **▶** 运行。
- **看到什么算成功**：终端打印词表 1,000 / 5,000 条时暴力遍历与 Trie 的耗时对比表，可以看到词表越大，Trie 的加速比越明显。

## 步骤 4：预演贪心多指令调度（5 分钟）
- **点哪里**：打开 `demo_04_greedy_scheduler.py` → 点击 **▶** 运行。
- **看到什么算成功**：玩家输入“攻击史莱姆，捡起金币，使用红色药水”时，调度器按优先级把“使用红色药水（保命）”排到第一位执行。

## 步骤 5：运行第 13 周一键自测（提交前必做）
- **点哪里**：打开 `test_week13_selfcheck.py` → 点击 **▶** 运行。
- **看到什么算成功**：终端最后一行显示 `ALL 6 CHECKS PASSED! Ready for Week 13 Check.`。
