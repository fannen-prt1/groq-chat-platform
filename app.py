import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
import json
from datetime import datetime
import glob

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(page_title="Groq Chat", page_icon="💬", layout="wide")

# Initialize Groq client
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("⚠️ GROQ_API_KEY not found. Please set it in your .env file.")
    st.stop()
    
client = Groq(api_key=api_key)

# Create conversations directory if it doesn't exist
CONVERSATIONS_DIR = "saved_conversations"
os.makedirs(CONVERSATIONS_DIR, exist_ok=True)

# Helper functions
def save_conversation(messages, conversation_id=None):
    """Save conversation to file"""
    if not messages:
        return None
    
    if conversation_id is None:
        conversation_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    conversation_data = {
        "id": conversation_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messages
    }
    
    filepath = os.path.join(CONVERSATIONS_DIR, f"{conversation_id}.json")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(conversation_data, f, indent=2, ensure_ascii=False)
    
    return conversation_id

def load_conversation(conversation_id):
    """Load conversation from file"""
    filepath = os.path.join(CONVERSATIONS_DIR, f"{conversation_id}.json")
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_all_conversations():
    """Get all saved conversations"""
    conversations = []
    for filepath in glob.glob(os.path.join(CONVERSATIONS_DIR, "*.json")):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                conversations.append({
                    "id": data.get("id"),
                    "timestamp": data.get("timestamp"),
                    "preview": data.get("messages", [{}])[0].get("content", "")[:50] + "..." if data.get("messages") else "Empty"
                })
        except:
            pass
    return sorted(conversations, key=lambda x: x["timestamp"], reverse=True)

def delete_conversation(conversation_id):
    """Delete a conversation"""
    filepath = os.path.join(CONVERSATIONS_DIR, f"{conversation_id}.json")
    if os.path.exists(filepath):
        os.remove(filepath)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None

# Title
st.title("💬 Groq Chat Platform")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("What's your question?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Display assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Stream response from Groq
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
            ],
            temperature=1,
            max_completion_tokens=8192,
            top_p=1,
            reasoning_effort="medium",
            stream=True,
            stop=None
        )
        
        for chunk in completion:
            if chunk.choices[0].delta.content:
                full_response += chunk.choices[0].delta.content
                message_placeholder.markdown(full_response + "▌")
        
        message_placeholder.markdown(full_response)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})
    
    # Auto-save conversation
    st.session_state.current_conversation_id = save_conversation(
        st.session_state.messages, 
        st.session_state.current_conversation_id
    )

# Sidebar
with st.sidebar:
    st.title("💬 Conversations")
    
    # New conversation button
    if st.button("➕ New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.current_conversation_id = None
        st.rerun()
    
    st.divider()
    
    # Display saved conversations
    st.subheader("📚 Saved Conversations")
    conversations = get_all_conversations()
    
    if conversations:
        for conv in conversations:
            col1, col2 = st.columns([4, 1])
            with col1:
                # Load conversation button
                if st.button(
                    f"🕒 {conv['timestamp']}\n{conv['preview']}", 
                    key=f"load_{conv['id']}",
                    use_container_width=True
                ):
                    loaded = load_conversation(conv['id'])
                    if loaded:
                        st.session_state.messages = loaded['messages']
                        st.session_state.current_conversation_id = conv['id']
                        st.rerun()
            with col2:
                # Delete button
                if st.button("🗑️", key=f"del_{conv['id']}"):
                    delete_conversation(conv['id'])
                    if st.session_state.current_conversation_id == conv['id']:
                        st.session_state.messages = []
                        st.session_state.current_conversation_id = None
                    st.rerun()
    else:
        st.info("No saved conversations yet")
    
    st.divider()
    
    # Export options
    if st.session_state.messages:
        st.subheader("💾 Export Current")
        
        conversation_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "messages": st.session_state.messages
        }
        
        json_str = json.dumps(conversation_data, indent=2, ensure_ascii=False)
        st.download_button(
            label="📥 JSON",
            data=json_str,
            file_name=f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
        
        text_conversation = f"Conversation - {conversation_data['timestamp']}\n{'='*50}\n\n"
        for msg in st.session_state.messages:
            role = msg['role'].upper()
            text_conversation += f"{role}:\n{msg['content']}\n\n{'-'*50}\n\n"
        
        st.download_button(
            label="📥 Text",
            data=text_conversation,
            file_name=f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    st.divider()
    st.caption("Powered by Groq")
