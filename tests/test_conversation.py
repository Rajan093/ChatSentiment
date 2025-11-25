import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot import ConversationManager, Message


def test_message_creation():
    """Test creating user and assistant messages"""
    user_msg = Message(role="user", content="Hello!")
    assert user_msg.role == "user"
    assert user_msg.content == "Hello!"
    
    bot_msg = Message(role="assistant", content="Hi there!")
    assert bot_msg.role == "assistant"


def test_add_and_retrieve_messages():
    """Make sure we can add messages and get them back"""
    manager = ConversationManager()
    
    manager.add_message("user", "First message")
    manager.add_message("assistant", "Second message")
    manager.add_message("user", "Third message")
    
    assert len(manager.messages) == 3
    history = manager.get_conversation_history()
    assert history[0].content == "First message"
    assert history[2].content == "Third message"


def test_conversation_stats():
    """Check if message counting works correctly"""
    manager = ConversationManager()
    
    manager.add_message("user", "User 1")
    manager.add_message("user", "User 2")
    manager.add_message("assistant", "Bot 1")
    manager.add_message("user", "User 3")
    
    counts = manager.get_message_count()
    
    assert counts["user"] == 3
    assert counts["assistant"] == 1
    assert counts["total"] == 4
    
    # test clear
    manager.clear_conversation()
    assert len(manager.messages) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
