import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from flask import Flask
from threading import Thread

load_dotenv()
TOKEN = os.getenv("TOKEN")

guild_id_value = os.getenv("GUILD_ID", "").strip()
try:
    guild_id = int(guild_id_value)
except ValueError as e:
    raise RuntimeError("GUILD_ID doit être défini dans .env avec l'identifiant numérique du serveur Discord.") from e

if guild_id <= 0:
    raise RuntimeError("GUILD_ID doit être un identifiant numérique positif.")

GUILD_ID = discord.Object(id=guild_id)

# Le module MMR lit sa clé API à l'import : charger .env avant de l'importer.
from src.web import mmr_web


# Serveur Flask pour garder le bot éveillé sur Render (via UptimeRobot)
app = Flask('')

app.register_blueprint(mmr_web)

@app.route('/health')
def home():
    return "Bot en ligne"
 
def run():
    app.run(host='0.0.0.0', port=8080)
 
Thread(target=run).start()
 
intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # nécessaire pour le ban
 
bot = commands.Bot(command_prefix="$", intents=intents)
 
EXTENSIONS = [
    "src.mmr_markov",
]

@bot.event
async def on_ready():
    for ext in EXTENSIONS:
        try:
            await bot.load_extension(ext)
        except Exception as e:
            print(f"Erreur lors du chargement de {ext} : {e}")

    if bot.get_guild(GUILD_ID.id) is None:
        connected_guild_ids = ", ".join(str(guild.id) for guild in bot.guilds) or "aucun"
        print(
            f"Le bot n'est pas membre du serveur configuré ({GUILD_ID}). "
            f"Serveurs accessibles : {connected_guild_ids}. "
            "Vérifie GUILD_ID et l'installation du bot avec le scope applications.commands."
        )
        return

    # 1. Copier les commandes vers la guild AVANT de toucher au global
    bot.tree.copy_global_to(guild=GUILD_ID)
    try:
        synced = await bot.tree.sync(guild=GUILD_ID)
    except discord.Forbidden as e:
        print(
            f"Discord refuse la synchronisation des commandes dans le serveur {GUILD_ID} "
            f"(403 Missing Access). Vérifie que le bot est installé dans ce serveur "
            f"avec le scope applications.commands. Détail : {e}"
        )
        return
    print(f"{len(synced)} commandes slash synchronisées.")

    # 2. Nettoyer les anciennes commandes globales APRÈS (résidu du bug précédent)
    bot.tree.clear_commands(guild=None)
    await bot.tree.sync()

    print(f"Connecté en tant que {bot.user}")

bot.run(TOKEN)