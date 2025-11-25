from typing import Any, Optional
import streamlit as st


class SessionStorage:
    
    @staticmethod
    def initialize():
        if 'conversation_manager' not in st.session_state:
            from ..chatbot import ConversationManager
            st.session_state.conversation_manager = ConversationManager()
        
        if 'response_generator' not in st.session_state:
            from ..chatbot import ResponseGenerator
            st.session_state.response_generator = ResponseGenerator()
        
        if 'sentiment_analyzer' not in st.session_state:
            from ..sentiment import SentimentAnalyzer
            st.session_state.sentiment_analyzer = SentimentAnalyzer()
        
        if 'database_storage' not in st.session_state:
            from .database_storage import DatabaseStorage
            st.session_state.database_storage = DatabaseStorage()
        
        if 'conversation_active' not in st.session_state:
            st.session_state.conversation_active = True
        
        if 'analysis_complete' not in st.session_state:
            st.session_state.analysis_complete = False
        
        if 'overall_sentiment' not in st.session_state:
            st.session_state.overall_sentiment = None
        
        if 'viewing_history' not in st.session_state:
            st.session_state.viewing_history = False
        
        if 'current_conversation_id' not in st.session_state:
            st.session_state.current_conversation_id = None
    
    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        return st.session_state.get(key, default)
    
    @staticmethod
    def set(key: str, value: Any):
        st.session_state[key] = value
    
    @staticmethod
    def clear_conversation():
        if 'conversation_manager' in st.session_state:
            st.session_state.conversation_manager.clear_conversation()
        
        st.session_state.conversation_active = True
        st.session_state.analysis_complete = False
        st.session_state.overall_sentiment = None
    
    @staticmethod
    def has_messages() -> bool:
        if 'conversation_manager' in st.session_state:
            return len(st.session_state.conversation_manager.messages) > 0
        return False
    
    @staticmethod
    def export_conversation() -> dict:
        if 'conversation_manager' not in st.session_state:
            return {}
        
        conv_manager = st.session_state.conversation_manager
        
        return {
            "messages": conv_manager.get_messages_as_dicts(),
            "message_count": conv_manager.get_message_count(),
            "overall_sentiment": st.session_state.get('overall_sentiment'),
        }
    
    @staticmethod
    def save_to_database() -> Optional[int]:
        if 'conversation_manager' not in st.session_state:
            return None
        
        db = st.session_state.get('database_storage')
        if not db:
            return None
        
        conv_manager = st.session_state.conversation_manager
        messages = conv_manager.get_messages_as_dicts()
        
        sentiment = st.session_state.get('overall_sentiment')
        sentiment_dict = None
        if sentiment:
            sentiment_dict = {
                'label': sentiment.label,
                'score': sentiment.score,
                'emotional_direction': sentiment.emotional_direction
            }
        
        conversation_id = db.save_conversation(messages, sentiment_dict)
        st.session_state.current_conversation_id = conversation_id
        return conversation_id
    
    @staticmethod
    def load_from_database(conversation_id: int):
        db = st.session_state.get('database_storage')
        if not db:
            return
        
        conversation = db.get_conversation_by_id(conversation_id)
        if not conversation:
            return
        
        from ..chatbot import ConversationManager, Message
        from ..sentiment import SentimentResult
        
        conv_manager = ConversationManager()
        for msg_dict in conversation['messages']:
            conv_manager.add_message(
                msg_dict['role'],
                msg_dict['content'],
                sentiment=msg_dict.get('sentiment')
            )
        
        st.session_state.conversation_manager = conv_manager
        st.session_state.viewing_history = True
        st.session_state.conversation_active = False
        st.session_state.analysis_complete = True
        
        if conversation['sentiment'] and conversation['sentiment']['label']:
            sentiment_result = SentimentResult(
                label=conversation['sentiment']['label'],
                score=conversation['sentiment']['score'],
                emotional_direction=conversation['sentiment']['emotional_direction']
            )
            st.session_state.overall_sentiment = sentiment_result

