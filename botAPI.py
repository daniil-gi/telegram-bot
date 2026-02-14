import os
import telebot
from telebot.types import Message
from telebot import types

bot = telebot.TeleBot("8586600075:AAHolWMM46V7gNw6ztfmOj1zwgwlriUHXcw")
folder = os.path.expanduser("~/Cloud")
if not os.path.exists(folder):
    os.makedirs(folder)

def get_file_list():
    files = sorted(os.listdir(folder))
    return "\n".join([f"- {file}" for file in files]) if files else "None files available"

msg_intro = """
ARCH CLOUD TELEGRAM BOT

Available commands:
- /list - List all stored files in cloud
- /get [filename] - Download a file from cloud
- /upload - You'll get prompted to upload a file to cloud
- /delete [filename] - Delete a file in cloud
- /help - Show this menu
"""

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, msg_intro)

@bot.message_handler(commands=["help"])
def help(message):
    bot.reply_to(message, msg_intro)

@bot.message_handler(commands=["upload"])
def request_upload(message):
    msg = bot.reply_to(message, "Send the file you want to store")
    bot.register_next_step_handler(msg, process_file)
def process_file(message):
    try:
        if not (message.document or message.photo or message.video or message.audio):
            bot.reply_to(message, "That is not a valid file")
            return
        if message.document:
            file_info = bot.get_file(message.document.file_id)
            file_name = message.document.file_name or f"document_{message.message_id}"
        elif message.photo:
            file_info = bot.get_file(message.photo[-1].file_id)
            file_name = f"photo_{message.message_id}"
        elif message.video:
            file_info = bot.get_file(message.video.file_id)
            file_name = message.video.file_name or f"video_{message.message_id}"
        elif message.audio:
            file_info = bot.get_file(message.audio.file_id)
            file_name = message.audio.file_name or f"audio_{message.message_id}"
        downloaded_file = bot.download_file(file_info.file_path)
        file_path = os.path.join(folder, file_name)
        with open(file_path, "wb") as new_file:
            new_file.write(downloaded_file)
        bot.reply_to(message, "Successfully stored the file in cloud")
    except Exception as e:
        bot.reply_to(message, f"Error occured: {str(e)}")

@bot.message_handler(commands=["list"])
def list_files(message):
    files = get_file_list()
    bot.reply_to(message, f"Files available:\n\n{files}")

@bot.message_handler(commands=["get"])
def get_file(message):
    try:
        parts = message.text.split()
        if len(parts) < 2 or len(parts) > 2:
            bot.reply_to(message, """This format is invalid, please use "/get [filename]" format""")
            return
        file_name = parts[1]
        file_path = os.path.join(folder, file_name)
        if not os.path.exists(file_path):
            bot.reply_to(message, "This file does not exist in the cloud")
            return
        with open(file_path, "rb") as file:
            bot.send_document(message.chat.id, file, caption="Found file")
    except Exception as e:
        bot.reply_to(message, f"Error occured: {str(e)}")

@bot.message_handler(commands=["delete"])
def delete_file(message):
    try:
        parts = message.text.split()
        if len(parts) < 2 or len(parts) > 2:
            bot.reply_to(message, """This format is invalid, please use "/delete [filename]" format""")
            return
        file_name = parts[1]
        file_path = os.path.join(folder, file_name)
        if not os.path.exists(file_path):
            bot.reply_to(message, "This file does not exist in the cloud")
            return
        os.remove(file_path)
        bot.reply_to(message, "File deleted")
    except Exception as e:
        bot.reply_to(message, f"Error occured: {str(e)}")

print("Running")
bot.infinity_polling()
