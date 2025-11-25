# AI Chatbot with Sentiment Analysis

An AI-powered chatbot that performs real-time sentiment analysis on conversations using Google Gemini and Hugging Face transformers.

## How to Run

### Installation

1. Clone the repository
```bash
cd LiaPlus_Assignment
```

2. Create and activate virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run the application
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Chosen Technologies

### Frontend
- **Streamlit**: Web framework for building the UI
- **Plotly**: Interactive sentiment trend visualization

### AI/ML Models
- **Google Gemini (gemini-flash-latest)**: Conversational AI for generating context-aware, empathetic responses
- **CardiffNLP RoBERTa**: Pre-trained transformer model (`cardiffnlp/twitter-roberta-base-sentiment-latest`) for sentiment classification

### Backend
- **Python**: Core programming language
- **SQLite**: Database for persistent conversation storage
- **Transformers (Hugging Face)**: Library for sentiment model inference

## Explanation of Sentiment Logic

### Per-Message Sentiment Analysis

Each user message is analyzed individually using the RoBERTa transformer model:

1. **Input Processing**: User message is tokenized and passed to the RoBERTa model
2. **Classification**: Model outputs probabilities for three classes:
   - Positive
   - Negative
   - Neutral
3. **Result**: Returns the highest probability class with confidence score

### Conversation-Level Sentiment

Overall conversation sentiment is calculated by:

1. **Aggregation**: Collecting all user messages from the conversation
2. **Weighted Analysis**: Analyzing the combined text to determine overall emotional tone
3. **Result**: Single sentiment label representing the entire conversation

### Sentiment Trend Detection

Tracks sentiment changes over the course of a conversation:

1. **Per-Message Tracking**: Each user message gets a sentiment value (-1, 0, or 1)
2. **Trend Calculation**: Compares first half vs second half of conversation
3. **Classification**:
   - **Improving**: Sentiment became more positive over time
   - **Declining**: Sentiment became more negative over time
   - **Stable**: Sentiment remained consistent

## Status of Tier 2 Implementation

**Tier 1: Conversation-Level Sentiment** ✅ Complete
- Overall sentiment analysis of entire conversation
- Displays final sentiment with confidence score and emotional direction

**Tier 2: Per-Message Sentiment** ✅ Complete
- Real-time sentiment analysis on each user message
- Sentiment badge displayed next to every user message
- Sentiment trend visualization with interactive graph
- Message-by-message sentiment tracking

**Additional Features Implemented:**
- Persistent conversation history using SQLite database
- Past conversations viewable from sidebar

## Testing

Run unit tests:
```bash
pytest tests/ -v
```

6 tests covering:
- Message creation and storage (3 tests)
- Sentiment analysis accuracy (3 tests)
