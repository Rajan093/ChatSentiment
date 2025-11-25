
import streamlit as st
import plotly.graph_objects as go
from src.storage import SessionStorage
from datetime import datetime


st.set_page_config(
    page_title="Sentiment Analysis Chatbot",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    
    .message-role {
        font-weight: bold;
        font-size: 0.9rem;
        margin-bottom: 0.3rem;
    }
    
    .message-content {
        font-size: 1rem;
        line-height: 1.5;
    }
    
    .message-time {
        font-size: 0.75rem;
        color: #666;
        margin-top: 0.3rem;
    }
    
    .sentiment-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.85rem;
        font-weight: bold;
        margin-top: 0.5rem;
    }
    
    .sentiment-positive {
        background-color: #c8e6c9;
        color: #2e7d32;
    }
    
    .sentiment-negative {
        background-color: #ffcdd2;
        color: #c62828;
    }
    
    .sentiment-neutral {
        background-color: #e0e0e0;
        color: #424242;
    }
    
    .sentiment-box {
        padding: 2rem;
        border-radius: 15px;
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        margin: 2rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .sentiment-box-positive {
        background: linear-gradient(135deg, #a8e6cf 0%, #81c784 100%);
        color: #1b5e20;
    }
    
    .sentiment-box-negative {
        background: linear-gradient(135deg, #ffccbc 0%, #ef5350 100%);
        color: #b71c1c;
    }
    
    .sentiment-box-neutral {
        background: linear-gradient(135deg, #e0e0e0 0%, #9e9e9e 100%);
        color: #212121;
    }
    
    .stats-container {
        display: flex;
        justify-content: space-around;
        margin: 1rem 0;
    }
    
    .stat-box {
        text-align: center;
        padding: 1rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #667eea;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

def display_header():
    st.markdown("""
    <div class="main-header">
        <h1>AI Sentiment Chatbot</h1>
        <p>Have a conversation with real-time sentiment analysis!</p>
    </div>
    """, unsafe_allow_html=True)

def get_sentiment_badge_html(sentiment_result):
    if not sentiment_result:
        return ""
    
    label = sentiment_result.label
    score = sentiment_result.score
    
    emoji_map = {
        "positive": "😊",
        "negative": "😞",
        "neutral": "😐"
    }
    
    return f'''
    <div class="sentiment-badge sentiment-{label}">
        {emoji_map.get(label, '')} {label.upper()} ({score:.0%})
    </div>
    '''

def display_message(message, show_sentiment=True):
    role_emoji = "" if message.role == "user" else ""
    role_name = "You" if message.role == "user" else "Assistant"
    

    if message.role == "user":
        bg_color = "#e3f2fd"
        border_color = "#2196f3"
    else:
        bg_color = "#f3e5f5"
        border_color = "#9c27b0"
    

    timestamp_str = message.timestamp.strftime("%I:%M %p")
    

    with st.container():
        st.markdown(f"""
        <div style="
            background-color: {bg_color};
            border-left: 4px solid {border_color};
            border-radius: 10px;
            padding: 1rem;
            margin-bottom: 1rem;
        ">
            <div style="font-weight: bold; font-size: 0.9rem; margin-bottom: 0.3rem;">
                {role_emoji} {role_name}
            </div>
            <div style="font-size: 1rem; line-height: 1.5;">
                {message.content}
            </div>
        </div>
        """, unsafe_allow_html=True)
        

        col1, col2 = st.columns([3, 1])
        
        with col1:

            if show_sentiment and message.role == "user" and message.sentiment:
                from src.sentiment import SentimentResult
                sentiment_obj = SentimentResult(**message.sentiment)
                
                label = sentiment_obj.label
                score = sentiment_obj.score
                

                if label == "positive":
                    badge_color = "#c8e6c9"
                    text_color = "#2e7d32"
                    emoji = "😊"
                elif label == "negative":
                    badge_color = "#ffcdd2"
                    text_color = "#c62828"
                    emoji = "😞"
                else:
                    badge_color = "#e0e0e0"
                    text_color = "#424242"
                    emoji = "😐"
                
                st.markdown(f"""
                <span style="
                    display: inline-block;
                    padding: 0.25rem 0.75rem;
                    border-radius: 15px;
                    font-size: 0.85rem;
                    font-weight: bold;
                    background-color: {badge_color};
                    color: {text_color};
                    margin-top: -0.5rem;
                ">
                    {emoji} {label.upper()} ({score:.0%})
                </span>
                """, unsafe_allow_html=True)
        
        with col2:

            st.markdown(f"<small style='color: #666; font-size: 0.75rem;'>{timestamp_str}</small>", unsafe_allow_html=True)

def display_conversation(show_message_sentiment=False):
    conv_manager = SessionStorage.get('conversation_manager')
    
    if conv_manager and conv_manager.messages:
        st.markdown("### Conversation History")
        
        for message in conv_manager.messages:
            display_message(message, show_sentiment=show_message_sentiment)
    else:
        st.info("Start the conversation by typing a message below!")

def create_sentiment_trend_chart(messages):

    user_messages_with_sentiment = [
        msg for msg in messages 
        if msg.role == "user" and msg.sentiment is not None
    ]
    
    if len(user_messages_with_sentiment) < 2:
        return None
    

    message_numbers = list(range(1, len(user_messages_with_sentiment) + 1))
    

    sentiment_scores = []
    sentiment_labels = []
    colors = []
    
    for msg in user_messages_with_sentiment:
        label = msg.sentiment['label']
        sentiment_labels.append(label.upper())
        
        if label == 'positive':
            sentiment_scores.append(1)
            colors.append('#4caf50')
        elif label == 'negative':
            sentiment_scores.append(-1)
            colors.append('#f44336')
        else:
            sentiment_scores.append(0)
            colors.append('#9e9e9e')
    

    fig = go.Figure()
    

    fig.add_trace(go.Scatter(
        x=message_numbers,
        y=sentiment_scores,
        mode='lines+markers',
        name='Sentiment',
        line=dict(color='#667eea', width=3),
        marker=dict(
            size=12,
            color=colors,
            line=dict(color='white', width=2)
        ),
        text=sentiment_labels,
        hovertemplate='<b>Message %{x}</b><br>Sentiment: %{text}<extra></extra>'
    ))
    

    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    

    fig.update_layout(
        title={
            'text': 'Sentiment Trend Over Conversation',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#667eea'}
        },
        xaxis_title="Message Number",
        yaxis_title="Sentiment",
        yaxis=dict(
            tickmode='array',
            tickvals=[-1, 0, 1],
            ticktext=['😞 Negative', '😐 Neutral', '😊 Positive'],
            range=[-1.5, 1.5]
        ),
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial", size=12),
        height=400,
        margin=dict(l=40, r=40, t=60, b=40)
    )
    

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    
    return fig

def display_sentiment_analysis(sentiment_result, show_trend=False):
    if not sentiment_result:
        st.warning("Unable to analyze sentiment. Please try again.")
        return
    

    sentiment_class = f"sentiment-box-{sentiment_result.label}"
    
    emoji_map = {
        "positive": "😊",
        "negative": "😞",
        "neutral": "😐"
    }
    
    emoji = emoji_map.get(sentiment_result.label, "😐")
    
    st.markdown(f"""
    <div class="sentiment-box {sentiment_class}">
        <h2 style="text-align: center; margin-bottom: 1rem;">
            {emoji} Overall Conversation Sentiment
        </h2>
        <h3 style="text-align: center; margin-bottom: 1rem;">
            {sentiment_result.label.upper()}
        </h3>
        <p style="text-align: center; font-size: 1.1rem; margin-bottom: 0.5rem;">
            <strong>Confidence:</strong> {sentiment_result.score:.1%}
        </p>
        <p style="text-align: center; font-size: 1.1rem;">
            <strong>Emotional Direction:</strong> {sentiment_result.emotional_direction}
        </p>
    </div>
    """, unsafe_allow_html=True)
    

    if show_trend:
        conv_manager = SessionStorage.get('conversation_manager')
        if conv_manager and conv_manager.messages:
            fig = create_sentiment_trend_chart(conv_manager.messages)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
                

                from src.sentiment import SentimentAnalyzer
                analyzer = SessionStorage.get('sentiment_analyzer')
                

                user_sentiments = []
                for msg in conv_manager.messages:
                    if msg.role == "user" and msg.sentiment:
                        from src.sentiment import SentimentResult
                        user_sentiments.append(SentimentResult(**msg.sentiment))
                
                if len(user_sentiments) > 1:
                    trend = analyzer.get_sentiment_trend(user_sentiments)
                    st.info(f"**Sentiment Trend:** {trend}")

def display_statistics():
    conv_manager = SessionStorage.get('conversation_manager')
    
    if conv_manager:
        stats = conv_manager.get_message_count()
        
        st.markdown("""
        <div class="stats-container">
            <div class="stat-box">
                <div class="stat-number">{}</div>
                <div class="stat-label">Total Messages</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{}</div>
                <div class="stat-label">Your Messages</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{}</div>
                <div class="stat-label">Bot Responses</div>
            </div>
        </div>
        """.format(stats['total'], stats['user'], stats['assistant']), unsafe_allow_html=True)

def handle_user_input(user_input: str, tier_2_mode: bool = False):
    conv_manager = SessionStorage.get('conversation_manager')
    response_generator = SessionStorage.get('response_generator')
    sentiment_analyzer = SessionStorage.get('sentiment_analyzer')
    
    if not user_input.strip():
        return
    

    sentiment_data = None
    if tier_2_mode:
        with st.spinner("Analyzing sentiment..."):
            sentiment_result = sentiment_analyzer.analyze_text(user_input)
            if sentiment_result:
                sentiment_data = sentiment_result.to_dict()
    

    conv_manager.add_message("user", user_input, sentiment=sentiment_data)
    

    with st.spinner("Thinking..."):
        sentiment_label = sentiment_data['label'] if sentiment_data else None
        bot_response = response_generator.generate_response(
            user_input,
            conversation_history=conv_manager.messages,
            sentiment_label=sentiment_label
        )
    

    conv_manager.add_message("assistant", bot_response)

def analyze_conversation():
    conv_manager = SessionStorage.get('conversation_manager')
    sentiment_analyzer = SessionStorage.get('sentiment_analyzer')
    
    if not conv_manager.messages:
        st.warning("No messages to analyze. Start a conversation first!")
        return
    

    with st.spinner("Analyzing overall conversation sentiment..."):
        messages_dict = conv_manager.get_messages_as_dicts()
        sentiment_result = sentiment_analyzer.analyze_conversation(messages_dict)
    
    if sentiment_result:
        SessionStorage.set('overall_sentiment', sentiment_result)
        SessionStorage.set('analysis_complete', True)
        SessionStorage.set('conversation_active', False)
        
        SessionStorage.save_to_database()
    else:
        st.error("Failed to analyze sentiment. Please try again.")

def main():
    

    SessionStorage.initialize()
    

    display_header()
    

    tier_2_enabled = True
    SessionStorage.set('tier_2_enabled', tier_2_enabled)
    

    if SessionStorage.get('analysis_complete'):
        st.success("Conversation Analysis Complete!")
        
        if SessionStorage.get('viewing_history'):
            if st.button("Back to New Conversation", type="primary", use_container_width=True):
                SessionStorage.clear_conversation()
                SessionStorage.set('viewing_history', False)
                st.rerun()
            st.markdown("---")
        

        sentiment_result = SessionStorage.get('overall_sentiment')
        tier_2_enabled = SessionStorage.get('tier_2_enabled', False)
        display_sentiment_analysis(sentiment_result, show_trend=tier_2_enabled)
        

        st.markdown("### Conversation Statistics")
        display_statistics()
        

        display_conversation(show_message_sentiment=tier_2_enabled)
        

        if not SessionStorage.get('viewing_history'):
            if st.button("Start New Conversation", type="primary", use_container_width=True):
                SessionStorage.clear_conversation()
                st.rerun()
    
    else:

        tier_2_enabled = SessionStorage.get('tier_2_enabled', False)
        display_conversation(show_message_sentiment=tier_2_enabled)
        

        st.markdown("---")
        

        user_input = st.chat_input(
            "Type your message here...",
            key="user_input",
            disabled=not SessionStorage.get('conversation_active')
        )
        
        if user_input:
            handle_user_input(user_input, tier_2_mode=tier_2_enabled)
            st.rerun()
        

        st.markdown("###")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button(
                "End Conversation & Analyze Sentiment",
                type="primary",
                use_container_width=True,
                disabled=not SessionStorage.has_messages()
            ):
                analyze_conversation()
                st.rerun()
        
        with col2:
            if st.button(
                "Clear Chat",
                use_container_width=True,
                disabled=not SessionStorage.has_messages()
            ):
                SessionStorage.clear_conversation()
                st.rerun()
    

    with st.sidebar:
        st.markdown("### Past Conversations")
        
        db = SessionStorage.get('database_storage')
        if db:
            conversations = db.get_all_conversations()
            
            if conversations:
                for conv in conversations:
                    sentiment_emoji = ""
                    if conv['sentiment_label']:
                        emoji_map = {
                            'positive': '😊',
                            'negative': '😞',
                            'neutral': '😐'
                        }
                        sentiment_emoji = emoji_map.get(conv['sentiment_label'], '')
                    
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        if st.button(
                            f"{conv['title']} {sentiment_emoji}",
                            key=f"load_{conv['id']}",
                            use_container_width=True
                        ):
                            SessionStorage.load_from_database(conv['id'])
                            st.rerun()
                    
                    with col2:
                        if st.button(
                            "Delete",
                            key=f"delete_{conv['id']}",
                            type="secondary"
                        ):
                            db.delete_conversation(conv['id'])
                            st.rerun()
            else:
                st.info("No past conversations yet")
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        A chatbot that analyzes sentiment in conversations.
        
        **How to use:**
        1. Type messages to chat with the bot
        2. Each message shows its sentiment 
        3. Click "End Conversation & Analyze" to see results
        4. View overall sentiment and trend graph
        
        **Tech used:**
        - Google Gemini Pro (chat responses)
        - CardiffNLP RoBERTa (sentiment analysis)
        - Streamlit + Plotly (interface)
        """)
        

        if SessionStorage.has_messages() and not SessionStorage.get('viewing_history'):
            st.markdown("---")
            st.markdown("### Current Session")
            conv_manager = SessionStorage.get('conversation_manager')
            stats = conv_manager.get_message_count()
            st.metric("Messages", stats['total'])

if __name__ == "__main__":
    main()
