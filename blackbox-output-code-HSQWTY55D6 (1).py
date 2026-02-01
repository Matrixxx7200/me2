import discord
from discord import app_commands
import json
import os
from typing import Optional

# Bot setup
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# JSON file for data storage (like a "wallet" for user data)
DATA_FILE = 'bot_data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {'auto_line_rooms': [], 'user_lines': {}}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

data = load_data()

@bot.event
async def on_ready():
    await tree.sync()
    print(f'Bot is ready as {bot.user}')

# Command: Set Line (for a user, e.g., add to a queue)
@tree.command(name="set_line", description="تحديد خط لمستخدم")
@app_commands.describe(user="المستخدم الذي تريد تحديد الخط له", line_type="نوع الخط (مثل عادي)")
async def set_line(interaction: discord.Interaction, user: discord.Member, line_type: str = "normal"):
    user_id = str(user.id)
    if user_id not in data['user_lines']:
        data['user_lines'][user_id] = []
    data['user_lines'][user_id].append({'type': line_type, 'channel': interaction.channel.id})
    save_data(data)
    await interaction.response.send_message(f"تم تحديد الخط لـ {user.mention} كـ {line_type}.")

# Command: Remove Line
@tree.command(name="remove_line", description="إزالة خط لمستخدم")
@app_commands.describe(user="المستخدم الذي تريد إزالة الخط له")
async def remove_line(interaction: discord.Interaction, user: discord.Member):
    user_id = str(user.id)
    if user_id in data['user_lines'] and data['user_lines'][user_id]:
        removed = data['user_lines'][user_id].pop()
        save_data(data)
        await interaction.response.send_message(f"تم إزالة الخط لـ {user.mention}: {removed}")
    else:
        await interaction.response.send_message(f"لا توجد خطوط لإزالتها لـ {user.mention}.")

# Command: Set Auto Line Room (set a channel for auto line management)
@tree.command(name="set_auto_line_room", description="تحديد روم الخط التلقائي")
@app_commands.describe(channel="الروم الذي تريد تحديده كروم خط تلقائي")
async def set_auto_line_room(interaction: discord.Interaction, channel: discord.TextChannel):
    if channel.id not in data['auto_line_rooms']:
        data['auto_line_rooms'].append(channel.id)
        save_data(data)
        await interaction.response.send_message(f"تم تحديد {channel.mention} كروم خط تلقائي.")
    else:
        await interaction.response.send_message(f"{channel.mention} هو بالفعل روم خط تلقائي.")

# Command: Remove Auto Line Room
@tree.command(name="remove_auto_line_room", description="إزالة روم الخط التلقائي")
@app_commands.describe(channel="الروم الذي تريد إزالته")
async def remove_auto_line_room(interaction: discord.Interaction, channel: discord.TextChannel):
    if channel.id in data['auto_line_rooms']:
        data['auto_line_rooms'].remove(channel.id)
        save_data(data)
        await interaction.response.send_message(f"تم إزالة {channel.mention} من رومات الخط التلقائي.")
    else:
        await interaction.response.send_message(f"{channel.mention} ليس روم خط تلقائي.")

# Command: View Auto Line Rooms
@tree.command(name="view_auto_line_rooms", description="رؤية الرومات المتفعل فيها الخط التلقائي")
async def view_auto_line_rooms(interaction: discord.Interaction):
    if data['auto_line_rooms']:
        rooms = [f"<#{room_id}>" for room_id in data['auto_line_rooms']]
        await interaction.response.send_message(f"الرومات المتفعل فيها الخط التلقائي: {', '.join(rooms)}")
    else:
        await interaction.response.send_message("لا توجد رومات متفعلة للخط التلقائي.")

# Command: Normal Line (add a normal line, perhaps a shortcut)
@tree.command(name="normal_line", description="إضافة خط عادي لنفسك")
async def normal_line(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    if user_id not in data['user_lines']:
        data['user_lines'][user_id] = []
    data['user_lines'][user_id].append({'type': 'normal', 'channel': interaction.channel.id})
    save_data(data)
    await interaction.response.send_message(f"تم إضافة خط عادي لـ {interaction.user.mention}.")

# Run the bot (replace 'YOUR_TOKEN' with your actual bot token)
bot.run('OTgyOTY5OTU5NTkwMjY0ODMy.GbP9iP.XT6mcKJJr4DqtC0Q3dEQFxqMLBCmTer9nKoWig')
