import os
import google.generativeai as genai
import logging
from typing import List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResponseGenerator:
    
    def __init__(self, api_key: str = None, use_llm: bool = True):
        
        # Load API key from environment if not provided
        self.api_key = api_key or os.getenv('GEMINI_KEY')
        self.use_llm = use_llm
        self._model = None
        self._chat = None
        
        # Configure Gemini
        if self.api_key and use_llm:
            try:
                genai.configure(api_key=self.api_key)
                logger.info("Gemini API configured successfully")
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")
                self.use_llm = False
    
    def _load_model(self):
        """Lazy load the Gemini model"""
        if self._model is None and self.use_llm:
            try:
                logger.info("Loading Gemini model...")
                
                self._model = genai.GenerativeModel('models/gemini-flash-latest')
                
                # Configure generation settings
                self.generation_config = {
                    'temperature': 0.9,
                    'top_p': 0.95,
                    'top_k': 40,
                    'max_output_tokens': 200,
                }
                
                # Chat will be initialized with history when needed
                self._chat = None
                
                logger.info("Gemini model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load Gemini model: {e}")
                logger.info("Falling back to rule-based responses")
                self.use_llm = False
    
    def generate_response(
        self, 
        user_message: str, 
        conversation_history: Optional[List] = None,
        sentiment_label: Optional[str] = None
    ) -> str:
        
        if self.use_llm:
            self._load_model()
            
            if self._model:
                try:
                    return self._generate_gemini_response(
                        user_message, 
                        conversation_history,
                        sentiment_label
                    )
                except Exception as e:
                    logger.error(f"Gemini generation failed: {e}")
                    logger.info("Using fallback responses")
        
        return self._generate_empathetic_response(user_message, sentiment_label)
    
    def _generate_gemini_response(
        self, 
        user_message: str, 
        conversation_history: Optional[List] = None,
        sentiment_label: Optional[str] = None
    ) -> str:

        try:
            # Build chat history in Gemini format
            history = []
            
            # Add system instruction as first message pair if starting fresh
            if conversation_history and len(conversation_history) <= 1:
                history.append({
                    "role": "user",
                    "parts": ["You are a helpful, empathetic AI assistant. Be warm and supportive. Keep responses concise (2-3 sentences). Reference previous parts of our conversation when relevant."]
                })
                history.append({
                    "role": "model", 
                    "parts": ["I understand. I'll be a helpful, empathetic assistant who remembers our conversation and keeps responses concise."]
                })
            
            # Add conversation history
            if conversation_history:
                for msg in conversation_history[:-1]:  # Exclude current message
                    role = "user" if msg.role == "user" else "model"
                    history.append({
                        "role": role,
                        "parts": [msg.content]
                    })
            
            # Create new chat session with history
            self._chat = self._model.start_chat(history=history)
            
            # Prepare current message with sentiment hint
            current_message = user_message
            if sentiment_label == "negative":
                current_message = f"{user_message}\n[Note: User seems upset, be extra supportive]"
            elif sentiment_label == "positive":
                current_message = f"{user_message}\n[Note: User seems happy, match their energy]"
            
            # Generate response
            response = self._chat.send_message(
                current_message,
                generation_config=self.generation_config
            )
            
            bot_response = response.text.strip()
            
            # Clean up response
            if bot_response.startswith("Assistant:") or bot_response.startswith("Model:"):
                bot_response = bot_response.split(":", 1)[1].strip()
            
            if not bot_response or len(bot_response) < 5:
                return self._generate_empathetic_response(user_message, sentiment_label)
            
            # Truncate if too long
            if len(bot_response) > 250:
                sentences = bot_response.split('. ')
                bot_response = '. '.join(sentences[:2]) + '.'
            
            return bot_response
            
        except Exception as e:
            logger.error(f"Error in Gemini generation: {e}")
            return self._fallback_response(user_message, sentiment_label)
    
    def _fallback_response(
        self, 
        user_message: str, 
        sentiment_label: Optional[str] = None
    ) -> str:
        return "LLM is not responding right now, but you can still send messages for the record."
