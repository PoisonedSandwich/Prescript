import discord, os, logging, asyncio, commands_list, random, sqlite3
from typing import Optional
from discord.ext import commands
from dotenv import load_dotenv
from discord import app_commands
from datetime import datetime, date

load_dotenv()
# ==== INTENTS =====
intents = discord.Intents.default()
intents.message_content = True

# ==== CLIENT =====
client = commands.Bot(command_prefix='!',intents=intents)

# ==== COMMANDS =====
conn = sqlite3.connect("bot.db")
conn.execute("CREATE TABLE IF NOT EXISTS cooldowns (user_id INTEGER PRIMARY KEY, last_used TEXT)")
conn.commit()

@client.tree.command(name = "draw", description = "Draw your daily prescript")
async def hello(interaction: discord.Interaction):

    user_id = interaction.user.id
    today = str(date.today())
    command = random.choice(commands_list.hermes)

    row = conn.execute("SELECT last_used FROM cooldowns WHERE user_id = ?", (user_id,)).fetchone()

    if row and row[0] == today:
        await interaction.response.send_message("```Your eagerness to follow the City's Will is appreciated. However, only one command will be given per day```", ephemeral=True)
        return

    conn.execute("INSERT OR REPLACE INTO cooldowns (user_id, last_used) VALUES (?, ?)", (user_id, today))
    conn.commit()
    await interaction.response.send_message(f"To: 【{interaction.user.mention}】\n```{command}```")

# ==== EVENTS =====
@client.event
async def on_ready():
	print(f"Successfully logged in as {client.user}")
	
	try:
		synced = await client.tree.sync()
		print(f"Synced {len(synced)} commands")
		
	except Exception as e:
		print(e)
		
	print("Bot is now online.\n--------------")
	
@client.event
async def on_message(message):
	if message.author == client.user:
		return # ignore messages from self
		
# ==== MAIN =====
def main():
	try:
		bot_token = os.getenv("bot_token")
		client.run(bot_token)
		
		if not bot_token:
			print("Error: No Discord token found. Please set the the token environment variable")
			
	except Exception as error:
		print(f"An error occurred: {error}.")
			
if __name__ == "__main__":
	main()
else:
	print("Please run the bot directly")