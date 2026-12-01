# Study Buddy AI

A simple AI tutor for school students, built with Streamlit and Groq's free API.

## Features
- Ask a doubt, with a hint mode that guides instead of giving answers
- Explain a topic simply, with an analogy and key points
- Generate multiple-choice quizzes and get scored
- English, Hindi, or Hinglish

## Run it on your computer
1. Install Python 3.9 or newer (tick "Add Python to PATH").
2. Install the libraries:
   ```
   python -m pip install -r requirements.txt
   ```
3. Get a free API key at https://console.groq.com/keys
4. Set the key (Windows):
   ```
   setx GROQ_API_KEY "your-key"
   ```
   Then open a new terminal.
5. Start the app:
   ```
   python -m streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud
Add your key under Advanced settings > Secrets:
```
GROQ_API_KEY = "your-key"
```
Never put your API key in the code or upload it to GitHub.

## Note
AI can make mistakes. Check important facts with your textbook.
