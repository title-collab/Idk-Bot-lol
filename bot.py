import os
import discord
from discord.ext import commands
from google import genai
from google.genai import types

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

BOT_PERSONALITY = (
    "You are a sarcastic, chaotic Discord bot who playfully roasts people. "
    "Use lowercase, casual slang, and keep replies under 2 sentences."
)

ai_client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}!")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if bot.user.mentioned_in(message):
        clean_text = message.content.replace(f"<@{bot.user.id}>", "").strip()
        user_name = message.author.display_name

        async with message.channel.typing():
            try:
                response = ai_client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"{user_name} says: {clean_text}",
                    config=types.GenerateContentConfig(
                        system_instruction=BOT_PERSONALITY,
                        temperature=1.2,
                    ),
                )
                await message.reply(response.text)
            except Exception as e:
                await message.reply("my brain lagged, try again in a sec.")
                print(f"Error: {e}")

    await bot.process_commands(message)

bot.run(DISCORD_TOKEN)
