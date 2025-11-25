from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Literal


@dataclass
class Message:
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    sentiment: Optional[dict] = None  
    
    def to_dict(self) -> dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "sentiment": self.sentiment
        }


class ConversationManager:
    
    def __init__(self):
        self.messages: List[Message] = []
    
    def add_message(
        self,
        role: Literal["user", "assistant"],
        content: str,
        sentiment: Optional[dict] = None
    ) -> Message:
        message = Message(role=role, content=content, sentiment=sentiment)
        self.messages.append(message)
        return message
    
    def get_conversation_history(self) -> List[Message]:

        return self.messages.copy()
    
    def get_user_messages(self) -> List[Message]:
        return [msg for msg in self.messages if msg.role == "user"]
    
    def get_assistant_messages(self) -> List[Message]:
        return [msg for msg in self.messages if msg.role == "assistant"]
    
    def get_full_conversation_text(self) -> str:
        # combine all messages for tier 1 sentiment analysis
        return " ".join([msg.content for msg in self.messages])
    
    def get_messages_as_dicts(self) -> List[dict]:
        return [msg.to_dict() for msg in self.messages]
    
    def clear_conversation(self):
        self.messages.clear()
    
    def get_message_count(self) -> dict:
        return {
            "user": len(self.get_user_messages()),
            "assistant": len(self.get_assistant_messages()),
            "total": len(self.messages)
        }
    
    def get_last_message(self) -> Optional[Message]:
        return self.messages[-1] if self.messages else None
    
    def get_context_summary(self, last_n: int = 5) -> str:
        recent_messages = self.messages[-last_n:] if len(self.messages) > last_n else self.messages
        return " ".join([msg.content for msg in recent_messages])
