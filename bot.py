import os
import sqlite3
import asyncio
import threading
from datetime import datetime
from flask import Flask, request, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.error import Conflict

# ========== DATABASE ==========
conn = sqlite3.connect('camera_bot.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    name TEXT,
    banned INTEGER DEFAULT 0,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')
c.execute('''CREATE TABLE IF NOT EXISTS banned_users (
    user_id INTEGER PRIMARY KEY
)''')
c.execute('''CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    victim_id TEXT,
    photo_data TEXT,
    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')
conn.commit()

# ========== CONFIG ==========
BOT_TOKEN = "8889495037:AAF3VL4PGK5U7cLbWi_fAK-16U98UzepAHk"
OWNER_ID = 8586849798
PORT = int(os.environ.get("PORT", 5000))

flask_app = Flask(__name__)

# ========== STYLISH FONT ==========
def stylish(text):
    s_map = {
        'A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆',
        'H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍',
        'O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔',
        'V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙',
        'a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠',
        'h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧',
        'o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮',
        'v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳',
        '0':'𝟎','1':'𝟏','2':'𝟐','3':'𝟑','4':'𝟒','5':'𝟓','6':'𝟔','7':'𝟕','8':'𝟖','9':'𝟗'
    }
    return ''.join(s_map.get(c, c) for c in text)

def is_admin(user_id):
    return user_id == OWNER_ID

def is_banned(user_id):
    c.execute('SELECT 1 FROM banned_users WHERE user_id = ?', (user_id,))
    return c.fetchone() is not None

def add_user(user_id, username, name):
    c.execute('INSERT OR IGNORE INTO users (user_id, username, name) VALUES (?, ?, ?)', (user_id, username, name))
    conn.commit()

# ========== FLASK HEALTH CHECK ==========
@flask_app.route('/')
@flask_app.route('/health')
def health():
    return "✅ Bot is running!", 200

def run_flask():
    flask_app.run(host='0.0.0.0', port=PORT)

# ========== TELEGRAM BOT HANDLERS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or "NoUsername"
    name = update.effective_user.first_name or "User"
    
    add_user(user_id, username, name)
    
    if is_banned(user_id) and not is_admin(user_id):
        await update.message.reply_text(
            f"{stylish('🚫 You Have Been Banned')}\n\n"
            f"{stylish('Contact @venomx_here for support')}"
        )
        return
    
    welcome = f"""{stylish('🔐 VENOM X CAMERA SECURITY TEST')}

{stylish(f'Welcome {name}!')}

{stylish('📌 Your User ID:')} `{user_id}`

{stylish('⚠️ This tool is for EDUCATIONAL PURPOSE only')}
{stylish('Use only on your own devices')}

━━━━━━━━━━━━━━━━━━
{stylish('🔰 Powered by @venomx_here')}"""
    
    await update.message.reply_text(welcome, parse_mode='HTML')
    
    # Send welcome photo
    try:
        await update.message.reply_photo(
            photo="https://i.ibb.co/3mx7HVSx/file-141.jpg",
            caption=f"{stylish('VENOM X CAMERA TOOL')}\n\n{stylish('Click below to generate camera link')}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📸 Generate Camera Link", callback_data="gen_link")],
                [InlineKeyboardButton("ℹ️ About", callback_data="about")]
            ])
        )
    except:
        await update.message.reply_text(
            f"{stylish('Select an option:')}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📸 Generate Link", callback_data="gen_link")]
            ])
        )

async def gen_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if is_banned(user_id) and not is_admin(user_id):
        await query.edit_message_text(f"{stylish('🚫 You Are Banned')}")
        return
    
    # Generate fake link (educational demo)
    fake_link = f"https://venom-x-camera.onrender.com/capture?id={user_id}"
    
    msg = f"""{stylish('✅ LINK GENERATED!')}

{stylish('📸 Camera Link:')}
`{fake_link}`

{stylish('⚠️ This is a DEMO link for educational purposes')}
{stylish('No actual camera access occurs without permission')}

━━━━━━━━━━━━━━━━━━
{stylish('🔰 Powered by @venomx_here')}
━━━━━━━━━━━━━━━━━━

{stylish('⚠️ EDUCATIONAL PURPOSE ONLY!')}
{stylish('Do not use on others without consent')}"""
    
    await query.edit_message_text(msg, parse_mode='HTML')
    
    # Fake claim button
    await query.message.reply_text(
        f"{stylish('🎁 Claim 200+ Methods')}",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🎁 Claim Now", url="https://t.me/venomx_here")]
        ])
    )

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        f"{stylish('🔐 VENOM X CAMERA BOT')}\n\n"
        f"{stylish('Version: 1.0')}\n"
        f"{stylish('Purpose: Educational Security Testing')}\n\n"
        f"{stylish('⚠️ This tool demonstrates how camera access works')}\n"
        f"{stylish('Always get permission before testing on others')}\n\n"
        f"{stylish('🔰 Powered by @venomx_here')}"
    )

# ========== ADMIN COMMANDS ==========
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text(f"{stylish('❌ You are not authorized!')}")
        return
    
    if not context.args:
        await update.message.reply_text(f"{stylish('Usage: /ban USER_ID')}")
        return
    
    target = int(context.args[0])
    c.execute('INSERT OR IGNORE INTO banned_users (user_id) VALUES (?)', (target,))
    conn.commit()
    await update.message.reply_text(f"{stylish(f'✅ User {target} banned successfully!')}")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text(f"{stylish('❌ You are not authorized!')}")
        return
    
    if not context.args:
        await update.message.reply_text(f"{stylish('Usage: /unban USER_ID')}")
        return
    
    target = int(context.args[0])
    c.execute('DELETE FROM banned_users WHERE user_id = ?', (target,))
    conn.commit()
    await update.message.reply_text(f"{stylish(f'✅ User {target} unbanned successfully!')}")

async def users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text(f"{stylish('❌ You are not authorized!')}")
        return
    
    c.execute('SELECT user_id, username, name, joined_at FROM users ORDER BY joined_at DESC LIMIT 20')
    users_list = c.fetchall()
    
    msg = f"{stylish('📋 RECENT USERS')}\n\n"
    for u in users_list:
        msg += f"🆔 `{u[0]}` | @{u[1]} | {u[2]}\n"
    
    await update.message.reply_text(msg, parse_mode='HTML')

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text(f"{stylish('❌ You are not authorized!')}")
        return
    
    c.execute('SELECT COUNT(*) FROM users')
    total_users = c.fetchone()[0]
    
    c.execute('SELECT COUNT(*) FROM banned_users')
    banned_count = c.fetchone()[0]
    
    await update.message.reply_text(
        f"{stylish('📊 BOT STATS')}\n\n"
        f"{stylish('Total Users:')} {total_users}\n"
        f"{stylish('Banned Users:')} {banned_count}\n"
        f"{stylish('Active Users:')} {total_users - banned_count}\n\n"
        f"{stylish('🔰 Powered by @venomx_here')}"
    )

# ========== SETUP APPLICATION ==========
app = Application.builder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("ban", ban))
app.add_handler(CommandHandler("unban", unban))
app.add_handler(CommandHandler("users", users))
app.add_handler(CommandHandler("stats", stats))
app.add_handler(CallbackQueryHandler(gen_link, pattern="gen_link"))
app.add_handler(CallbackQueryHandler(about, pattern="about"))

# ========== RUN ==========
def run_bot():
    print("🤖 Starting bot...")
    print(f"Bot Token: {BOT_TOKEN[:15]}...")
    print("Bot is polling...")
    app.run_polling()

def run_flask_thread():
    flask_app.run(host='0.0.0.0', port=PORT, debug=False, use_reloader=False)

if __name__ == "__main__":
    # Start Flask in background thread
    flask_thread = threading.Thread(target=run_flask_thread)
    flask_thread.start()
    
    # Start bot in main thread
    run_bot()