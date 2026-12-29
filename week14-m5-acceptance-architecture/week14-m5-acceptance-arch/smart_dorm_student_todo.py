"""第 26 次课课堂微实验（学生挖空版）：智能宿舍“懒人模式”微小架构框架
目标：15 分钟亲手跑通 WorldState + EventBus + 接口冻结 + 集成测试先行
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable, Dict, List


# =====================================================================
# 层 1 基础层：DormState（宿舍唯一总账本，模块只读，只有引擎/订阅回调写）
# =====================================================================
@dataclass
class DormState:
    light_on: bool = True
    ac_temp: int = 24
    alarm_time: str = ""
    logs: List[str] = field(default_factory=list)


# =====================================================================
# 层 3 编排层：EventBus（宿舍智能中枢广播站）
# =====================================================================
class EventBus:
    def __init__(self) -> None:
        self._handlers: Dict[str, List[Callable]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: Callable) -> None:
        self._handlers[event_name].append(handler)

    def publish(self, event_name: str, payload: dict) -> None:
        for fn in self._handlers.get(event_name, []):
            fn(payload)


# =====================================================================
# 层 2 能力层：语音助手模块（只管发广播，完全不知道有几个电器在听）
# =====================================================================
class VoiceAssistant:
    def __init__(self, bus: EventBus) -> None:
        self.bus = bus

    def trigger_sleep_mode(self, target_temp: int, wake_up: str) -> None:

        self.bus.publish("sleep_mode_on", {"temp": target_temp, "wake_up": wake_up})
        


# =====================================================================
# 层 4 表现层 & 集成测试先行（先定 3 条验收断言，再把它们从红变绿！）
# =====================================================================
def run_smart_dorm() -> None:
    state = DormState()
    bus = EventBus()

    # 订阅方 1：灯光模块（收到睡眠指令 -> 关掉主灯）
    def on_sleep_light(payload: dict) -> None:
        state.light_on = False
        state.logs.append("[灯光] 主灯已关闭")

    # 订阅方 2：空调模块（收到睡眠指令 -> 调至冻结载荷中的 temp 温度）
    def on_sleep_ac(payload: dict) -> None:
        
        state.ac_temp = payload["temp"]
        state.logs.append(f"[空调] 已调整至 {payload['temp']}℃")
        

    # 订阅方 3：闹钟模块（收到睡眠指令 -> 设定早八闹钟 wake_up）
    def on_sleep_alarm(payload: dict) -> None:
        state.alarm_time = payload["wake_up"]
        state.logs.append(f"[闹钟] 已设定明早 {payload['wake_up']} 闹钟")

    # 向 EventBus 注册订阅
    bus.subscribe("sleep_mode_on", on_sleep_light)
    bus.subscribe("sleep_mode_on", on_sleep_ac)

    bus.subscribe("sleep_mode_on", on_sleep_alarm)

    # 触发动作：晚上 11 点喊一句“小爱同学，我要睡觉了”
    assistant = VoiceAssistant(bus)
    assistant.trigger_sleep_mode(target_temp=26, wake_up="07:30")

    # 集成测试先行（3 条端到端断言）
    assert state.light_on is False, "FAIL: 主灯未关闭！"
    assert state.ac_temp == 26, f"FAIL: 空调温度应为 26，实际为 {state.ac_temp}"
    assert state.alarm_time == "07:30", f"FAIL: 闹钟应为 07:30，实际为 {state.alarm_time}"
    print("ALL 3 CHECKS PASSED! 智能宿舍已进入懒人睡眠模式：")
    for line in state.logs:
        print(" ", line)


if __name__ == "__main__":
    run_smart_dorm()
