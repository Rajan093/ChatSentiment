from dataclasses import dataclass
from typing import Literal


@dataclass
class SentimentResult:
    label: Literal["positive", "negative", "neutral"]
    score: float
    emotional_direction: str
    
    def __post_init__(self):
        # validate inputs
        if not 0 <= self.score <= 1:
            raise ValueError(f"Score must be between 0 and 1, got {self.score}")
        
        if self.label not in ["positive", "negative", "neutral"]:
            raise ValueError(f"Invalid label: {self.label}")
    
    def to_dict(self) -> dict:
        return {
            "label": self.label,
            "score": self.score,
            "emotional_direction": self.emotional_direction
        }
    
    def format_display(self) -> str:
        emoji = {
            "positive": "😊",
            "negative": "😞",
            "neutral": "😐"
        }
        return f"{emoji.get(self.label, '')} {self.label.upper()} (confidence: {self.score:.2%}) - {self.emotional_direction}"
