import google.generativeai as genai
import telebot
import sqlite3
from datetime import datetime
import langdetect

API_KEY = ""  
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-pro')  

TELEGRAM_TOKEN = "YOUR_TELEGRAM_TOKEN"  
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# connect and create database
def init_db():
    conn = sqlite3.connect('D:/telegram_chatbot/chat_history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (chat_id INTEGER, user_message TEXT, bot_response TEXT, timestamp TEXT, language TEXT)''')
    conn.commit()
    conn.close()

# save to db
def save_message(chat_id, user_message, bot_response, language):
    conn = sqlite3.connect('D:/telegram_chatbot/chat_history.db')
    c = conn.cursor()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO messages (chat_id, user_message, bot_response, timestamp, language) VALUES (?, ?, ?, ?, ?)",
              (chat_id, user_message, bot_response, timestamp, language))
    conn.commit()
    conn.close()

# delete chat
@bot.message_handler(commands=['clear_history'])
def clear_history(message):
    chat_id = message.chat.id
    conn = sqlite3.connect('D:/telegram_chatbot/chat_history.db')
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
    conn.commit()
    conn.close()
    bot.send_message(chat_id, "Lịch sử trò chuyện của bạn đã được xóa.")

# History
@bot.message_handler(commands=['history'])
def show_history(message):
    chat_id = message.chat.id
    conn = sqlite3.connect('D:/telegram_chatbot/chat_history.db')
    c = conn.cursor()
    c.execute("SELECT user_message, bot_response, timestamp, language FROM messages WHERE chat_id = ? ORDER BY timestamp DESC LIMIT 5", (chat_id,))
    history = c.fetchall()
    conn.close()

    if history:
        response = "Lịch sử trò chuyện (5 tin nhắn gần nhất):\n"
        for user_msg, bot_msg, timestamp, lang in history:
            response += f"[{timestamp}] Ngôn ngữ: {lang}\nBạn: {user_msg}\nBot: {bot_msg}\n\n"
        bot.send_message(chat_id, response[:4096])  # Giới hạn độ dài
    else:
        bot.send_message(chat_id, "Chưa có lịch sử trò chuyện.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_input = message.text
    chat_id = message.chat.id

    try:
        language = langdetect.detect(user_input)
        prompt = f"Respond in {language}: {user_input}"
        response = model.generate_content(prompt)
        bot_response = response.text[:4096]  # Giới hạn 4096 ký tự
        bot.send_message(chat_id, bot_response)
        save_message(chat_id, user_input, bot_response, language)
    except Exception as e:
        bot_response = f"Đã xảy ra lỗi: {str(e)}"
        bot.send_message(chat_id, bot_response)
        save_message(chat_id, user_input, bot_response, language)

init_db()

if __name__ == "__main__":
    print("Bot đang chạy trên máy tính của bạn...")
    bot.polling(none_stop=True)