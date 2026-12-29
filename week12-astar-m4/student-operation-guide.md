# 第 12 周学生课堂实操指南（Windows + VS Code / PyCharm ）

> **原则**：概念演示代码直接运行，不要照着敲！先跑通 → 看现象 → 改 1 行看变化，把时间留给下半场写自己的 `AStarPlanner` 和调试验收。

## 0. 环境准备（1 分钟）
1. 用 **VS Code** 或 **PyCharm** 打开课程项目文件夹（本套演示脚本**仅使用 Python 标准库**，不需要 `pip install`）。
2. 确认打开 `demos/week12-astar-m4/` 目录，能看到以下 5 个文件：
   - `demo_01_dijkstra_vs_astar.py`
   - `demo_02_heuristic_impact.py`
   - `demo_03_ascii_animation.py`
   - `demo_04_benchmark_dashboard.py`
   - `test_week12_selfcheck.py`

---

## 步骤 1：对比 Dijkstra 与 A* 的搜索范围（5 分钟）
- **点哪里**：在左侧文件树双击打开 `demo_01_dijkstra_vs_astar.py` → 点击编辑器右上角绿色运行按钮 **▶**（Run Python File）。
- **看到什么算成功**：
  - 终端打印出两张 ASCII 地图（`·` 表示探索过的格子，`*` 表示最终路径）。
  - 底部汇总显示：**两者路径总代价完全相同**，但 **A* 的扩展节点数明显少于 Dijkstra**。

---

## 步骤 2：微改 1 行代码，观察启发式的影响（5 分钟）
- **点哪里**：打开 `demo_02_heuristic_impact.py`，直接点击右上角 **▶** 运行。
- **看到什么算成功**：
  - 终端依次输出 3 组结果：`w=0.0`（退化为 Dijkstra）、`w=1.0`（标准曼哈顿 A*）、`w=5.0`（过度夸大启发式）。
  - 你会看到：`w=5.0` 虽然扩展节点很少，但**路径总代价变大了**（不再是最优解）。
- **动手微改**：把代码中 `WEIGHTS = [0.0, 1.0, 5.0]` 改成 `WEIGHTS = [0.0, 1.0, 1.5, 5.0]`，再点 **▶**，观察 `w=1.5` 的表现。

---

## 步骤 3：观看零依赖终端路径动画（5 分钟）
- **点哪里**：打开 `demo_03_ascii_animation.py`，点击右上角 **▶** 运行。
- **看到什么算成功**：
  - 终端会逐帧刷新（每 0.05 秒一帧），依次演示 BFS、Dijkstra、A* 的搜索波前扩散过程，最后高亮显示最终路径。
- **排错提示**：如果 PyCharm 底部控制台不支持清屏动画，可在 PyCharm 右上角运行配置里勾选 **Emulate terminal in output console**，或在 VS Code 中直接运行。

---

## 步骤 4：生成三算法性能基准表（5 分钟）
- **点哪里**：打开 `demo_04_benchmark_dashboard.py`，点击右上角 **▶** 运行。
- **看到什么算成功**：
  - 终端输出一张对齐的 Markdown 对比表（含路径步数、总代价、扩展节点数、耗时 ms）。
  - 直接复制这张表格结构，作为你小项目 4 `README.md` 的性能对比模板。

---

## 步骤 5：运行一键自测（提交验收前必做）
- **点哪里**：打开 `test_week12_selfcheck.py`，点击右上角 **▶** 运行。
- **看到什么算成功**：
  - 终端最后一行打印：`ALL 6 CHECKS PASSED! Ready for M4 Demo.`
  - 如果有 `[FAIL]`，根据提示信息检查你的 `AStarPlanner`（常见原因：漏加地形权重、不可达未返回 `found=False`）。
