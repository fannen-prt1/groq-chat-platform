# 💬 Groq Chat Platform

A simple and elegant chat interface powered by Groq's API, built with Streamlit.

## Features

- 🚀 Fast responses using Groq's API
- 💬 Chat interface with message history
- 🔄 Streaming responses for real-time interaction
- 🗑️ Clear chat history option
- 📱 Responsive design

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/groq-chat-platform.git
cd groq-chat-platform
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your Groq API key:
   - Get your API key from [Groq Console](https://console.groq.com/)
   - Set it as an environment variable:
     ```bash
     # Windows
     set GROQ_API_KEY=your_api_key_here
     
     # Linux/Mac
     export GROQ_API_KEY=your_api_key_here
     ```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## Configuration

You can modify the model parameters in `app.py`:
- `temperature`: Controls randomness (0-2)
- `max_completion_tokens`: Maximum response length
- `model`: The Groq model to use

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Powered by [Groq](https://groq.com/)
