import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
PREFIX = os.getenv("SET_PREFIX", "!")

bot = commands.Bot(
    command_prefix=PREFIX,
    self_bot=True
)

@bot.event
async def on_ready():
    print(f"Conectado como {bot.user}")

async def load_cogs():
    if not os.path.isdir("./cogs"):
        print("No existe la carpeta cogs")
        return

    for file in os.listdir("./cogs"):
        if file.endswith(".py") and not file.startswith("__"):
            cog = f"cogs.{file[:-3]}"
            try:
                await bot.load_extension(cog)
                print(f"Cog cargado: {cog}")
            except Exception as e:
                print(f"Error cargando {cog}: {e}")

@bot.event
async def setup_hook():
    await load_cogs()

# 🔑 CLAVE EN SELFBOT
bot.run(TOKEN)

