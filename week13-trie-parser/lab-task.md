# 第 13 周学生实践任务书：玩家指令解析器（M5-1 & M5-2）

## 1. 任务目标
在 HeroDungeon 中构建面向玩家的文字指令解析器，实现 **哈希表精确指令映射** 与 **Trie 前缀树自动补全**，并预演 **贪心多指令调度**，为第 14 周小项目 5（占总评 10%）验收和大项目集成做好准备。

## 2. 功能要求（三级任务）
### 基础必做
1. **CommandRegistry（哈希表映射）**：注册不少于 10 条指令模板（如“打开宝箱”“使用药水”“攻击怪物”“捡起钥匙”），支持 `register()`、`match()`，将输入文本转为统一 `Command(raw_text, action, target, priority)`。
2. **Trie 前缀树**：实现 `TrieNode` 与 `Trie`，提供 `insert(word)`、`starts_with(prefix)`、`autocomplete(prefix, limit=5)`。
3. **CommandParser 整合**：去除首尾空格与常见标点，有效指令返回结构化 `Command`，无效输入返回明确提示与补全建议（不得抛异常崩溃）。

### 进阶推荐
- 在词表规模为 1,000 / 5,000 / 10,000 条时，对比暴力前缀匹配（`startswith` 遍历）与 Trie 前缀补全的耗时，记录到 README。

### 挑战加分
- 支持中英文混合指令解析与补全（例如 `use red potion`、`open chest`、`攻击 史莱姆`）。

## 3. 观测清单（实验记录必填）
- [ ] 5 条有效指令（中/英文）正确解析为 `Command` 对象
- [ ] 3 条无效指令安全返回错误提示，不崩溃
- [ ] 输入前缀“打”“使”“use”均返回正确的 Top-5 补全候选
- [ ] 记录暴力匹配与 Trie 在大词表下的查询耗时对比

## 4. 本周产出清单
1. `command_registry.py`、`trie.py`、`parser.py`（或整合在 `parser_core.py`）。
2. 至少 20 条中英文测试指令集。
3. 一键自测通过截图。
