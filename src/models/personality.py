"""性格特质结果模型（包含大五人格和行为偏差）"""
from pydantic import BaseModel


PERSONALITY_LEVELS = {
    (1.0, 1.8): "非常低",
    (1.8, 2.6): "较低",
    (2.6, 3.4): "中等",
    (3.4, 4.2): "较高",
    (4.2, 5.0): "非常高",
}

BIAS_LEVELS = {
    (1.0, 1.8): "几乎没有",
    (1.8, 2.6): "轻度",
    (2.6, 3.4): "中度",
    (3.4, 4.2): "较重",
    (4.2, 5.0): "严重",
}


def get_personality_level(score: float) -> str:
    for (low, high), label in PERSONALITY_LEVELS.items():
        if low <= score < high:
            return label
    return "非常高"


def get_bias_level(score: float) -> str:
    for (low, high), label in BIAS_LEVELS.items():
        if low <= score < high:
            return label
    return "严重"


class PersonalityResult(BaseModel):
    # 大五人格
    openness: float = 0.0
    conscientiousness: float = 0.0
    extraversion: float = 0.0
    agreeableness: float = 0.0
    neuroticism: float = 0.0

    openness_desc: str = ""
    conscientiousness_desc: str = ""
    extraversion_desc: str = ""
    agreeableness_desc: str = ""
    neuroticism_desc: str = ""

    # 行为偏差
    loss_aversion: float = 0.0
    time_preference: float = 0.0
    overconfidence: float = 0.0
    herding: float = 0.0
    anchoring: float = 0.0
    disposition: float = 0.0

    loss_aversion_desc: str = ""
    time_preference_desc: str = ""
    overconfidence_desc: str = ""
    herding_desc: str = ""
    anchoring_desc: str = ""
    disposition_desc: str = ""

    bias_total_score: float = 0.0
    bias_alert_level: str = ""

    def calculate(self):
        self.openness_desc = get_personality_level(self.openness)
        self.conscientiousness_desc = get_personality_level(self.conscientiousness)
        self.extraversion_desc = get_personality_level(self.extraversion)
        self.agreeableness_desc = get_personality_level(self.agreeableness)
        self.neuroticism_desc = get_personality_level(self.neuroticism)

        self.loss_aversion_desc = get_bias_level(self.loss_aversion)
        self.time_preference_desc = get_bias_level(self.time_preference)
        self.overconfidence_desc = get_bias_level(self.overconfidence)
        self.herding_desc = get_bias_level(self.herding)
        self.anchoring_desc = get_bias_level(self.anchoring)
        self.disposition_desc = get_bias_level(self.disposition)

        self.bias_total_score = (
            self.loss_aversion + self.time_preference + self.overconfidence +
            self.herding + self.anchoring + self.disposition
        ) / 6

        self.bias_alert_level = get_bias_level(self.bias_total_score)

    def get_bias_warnings(self) -> list[str]:
        warnings = []
        if self.loss_aversion >= 3.5:
            warnings.append("损失厌恶较重：注意不要因恐惧而过早止损")
        if self.overconfidence >= 3.5:
            warnings.append("过度自信：避免高估自己的判断准确率")
        if self.herding >= 3.5:
            warnings.append("从众心理：注意独立思考，不要盲目跟风")
        if self.disposition >= 3.5:
            warnings.append("处置效应：避免盈利时过早卖出，亏损时死守")
        if self.anchoring >= 3.5:
            warnings.append("锚定效应：不要被买入价或目标价束缚")
        if self.time_preference >= 3.5:
            warnings.append("即时偏好：尝试延迟满足，追求长期收益")
        return warnings

    def to_summary(self) -> str:
        return (
            f"【大五人格】\n"
            f"开放性: {self.openness:.1f}（{self.openness_desc}）\n"
            f"责任心: {self.conscientiousness:.1f}（{self.conscientiousness_desc}）\n"
            f"外向性: {self.extraversion:.1f}（{self.extraversion_desc}）\n"
            f"宜人性: {self.agreeableness:.1f}（{self.agreeableness_desc}）\n"
            f"情绪稳定性: {self.neuroticism:.1f}（{self.neuroticism_desc}）\n\n"
            f"【行为偏差】\n"
            f"损失厌恶: {self.loss_aversion:.1f}（{self.loss_aversion_desc}）\n"
            f"时间偏好: {self.time_preference:.1f}（{self.time_preference_desc}）\n"
            f"过度自信: {self.overconfidence:.1f}（{self.overconfidence_desc}）\n"
            f"从众心理: {self.herding:.1f}（{self.herding_desc}）\n"
            f"锚定效应: {self.anchoring:.1f}（{self.anchoring_desc}）\n"
            f"处置效应: {self.disposition:.1f}（{self.disposition_desc}）"
        )
