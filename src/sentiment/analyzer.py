from typing import List, Optional
from transformers import pipeline
import logging

from .models import SentimentResult

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SentimentAnalyzer:    
    def __init__(self, model_name: str = "cardiffnlp/twitter-roberta-base-sentiment-latest"):
        self.model_name = model_name
        self._pipeline = None
        logger.info(f"Initialized with model: {model_name}")
    
    def _load_model(self):
        # lazy load to save memory
        if self._pipeline is None:
            logger.info("Loading sentiment model...")
            try:
                self._pipeline = pipeline(
                    "sentiment-analysis",
                    model=self.model_name,
                    top_k=None
                )
                logger.info("Model loaded")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                raise
    
    def analyze_text(self, text: str) -> Optional[SentimentResult]:
        if not text or not text.strip():
            logger.warning("Empty text provided")
            return None
        
        self._load_model()
        
        try:
            # limit to 512 chars for efficiency
            results = self._pipeline(text[:512])[0]
            
            # get highest scoring sentiment
            top_result = max(results, key=lambda x: x['score'])
            label = top_result['label'].lower()
            score = top_result['score']
            
            # map model labels to standard ones
            label_mapping = {
                'positive': 'positive',
                'negative': 'negative',
                'neutral': 'neutral',
                'label_2': 'positive',
                'label_1': 'neutral',
                'label_0': 'negative'
            }
            
            standardized_label = label_mapping.get(label, 'neutral')
            emotional_direction = self._get_emotional_direction(standardized_label, score)
            
            return SentimentResult(
                label=standardized_label,
                score=score,
                emotional_direction=emotional_direction
            )
            
        except Exception as e:
            logger.error(f"Error analyzing text: {e}")
            return None
    
    def analyze_conversation(self, messages: List[dict]) -> Optional[SentimentResult]:
        if not messages:
            logger.warning("No messages provided")
            return None
        
        # only analyze user messages for more accurate user sentiment
        user_messages = [msg['content'] for msg in messages if msg.get('role') == 'user']
        
        if not user_messages:
            logger.warning("No user messages found")
            return None
        
        full_conversation = " ".join(user_messages)
        logger.info(f"Analyzing conversation with {len(user_messages)} user messages")
        
        return self.analyze_text(full_conversation)
    
    def analyze_message_list(self, messages: List[dict]) -> List[tuple[dict, Optional[SentimentResult]]]:
        results = []
        
        for message in messages:
            if message.get('role') == 'user':
                sentiment = self.analyze_text(message['content'])
                results.append((message, sentiment))
            else:
                results.append((message, None))  # skip bot messages
        
        return results
    
    def _get_emotional_direction(self, label: str, score: float) -> str:
        high_threshold = 0.75
        
        if label == "positive":
            if score >= high_threshold:
                return "strong satisfaction and positive experience"
            else:
                return "generally positive interaction"
                
        elif label == "negative":
            if score >= high_threshold:
                return "general dissatisfaction and frustration expressed"
            else:
                return "mild concerns or disappointment"
                
        else:  # neutral
            if score >= high_threshold:
                return "purely informational exchange"
            else:
                return "balanced conversation with mixed emotions"
    
    def get_sentiment_trend(self, sentiment_results: List[SentimentResult]) -> str:
        if len(sentiment_results) < 2:
            return "Insufficient data for trend analysis"
        
        # convert to numbers for comparison
        label_values = {"negative": -1, "neutral": 0, "positive": 1}
        values = [label_values[result.label] for result in sentiment_results]
        
        # compare first half vs second half
        first_half_avg = sum(values[:len(values)//2]) / (len(values)//2)
        second_half_avg = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
        
        if second_half_avg > first_half_avg + 0.3:
            return "Improving: Sentiment became more positive over time"
        elif second_half_avg < first_half_avg - 0.3:
            return "Declining: Sentiment became more negative over time"
        else:
            return "Stable: Sentiment remained relatively consistent"
