import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.sentiment import SentimentAnalyzer, SentimentResult


def test_positive_sentiment():
    """Check if positive text is detected correctly"""
    analyzer = SentimentAnalyzer()
    text = "This is absolutely amazing! I love it so much. Best experience ever!"
    result = analyzer.analyze_text(text)
    
    assert result is not None
    assert result.label == "positive"
    assert result.score > 0.5


def test_negative_sentiment():
    """Check if negative text is detected"""
    analyzer = SentimentAnalyzer()
    text = "This is terrible. I'm very disappointed and frustrated. Worst service ever."
    result = analyzer.analyze_text(text)
    
    assert result is not None
    assert result.label == "negative"
    assert result.score > 0.5


def test_conversation_sentiment():
    """Test analysis on full conversation"""
    analyzer = SentimentAnalyzer()
    messages = [
        {"role": "user", "content": "Hello, I need help."},
        {"role": "assistant", "content": "Sure, how can I help?"},
        {"role": "user", "content": "Your service is terrible and disappointing."},
        {"role": "assistant", "content": "I apologize for that."},
        {"role": "user", "content": "I'm very frustrated with this experience."}
    ]
    
    result = analyzer.analyze_conversation(messages)
    
    # should be negative overall
    assert result is not None
    assert result.label == "negative"
    assert result.score > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
