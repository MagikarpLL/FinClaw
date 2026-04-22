"""认知水平结果模型"""
from pydantic import BaseModel


COGNITIVE_LEVELS = {
    (1.0, 1.8): "基础",
    (1.8, 2.6): "一般",
    (2.6, 3.4): "良好",
    (3.4, 4.2): "优秀",
    (4.2, 5.0): "专业",
}


def get_cognitive_level(score: float) -> str:
    for (low, high), label in COGNITIVE_LEVELS.items():
        if low <= score < high:
            return label
    return "专业"


class CognitiveLevelResult(BaseModel):
    knowledge_score: float = 0.0
    information_score: float = 0.0
    understanding_score: float = 0.0
    overall_score: float = 0.0

    knowledge_level: str = ""
    information_level: str = ""
    understanding_level: str = ""
    overall_level: str = ""

    def calculate(self):
        self.knowledge_level = get_cognitive_level(self.knowledge_score)
        self.information_level = get_cognitive_level(self.information_score)
        self.understanding_level = get_cognitive_level(self.understanding_score)
        self.overall_level = get_cognitive_level(self.overall_score)

    def to_summary(self) -> str:
        return (
            f"投资知识: {self.knowledge_score:.1f}（{self.knowledge_level}）\n"
            f"信息获取: {self.information_score:.1f}（{self.information_level}）\n"
            f"理解能力: {self.understanding_score:.1f}（{self.understanding_level}）\n"
            f"综合认知: {self.overall_score:.1f}（{self.overall_level}）"
        )
