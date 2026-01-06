import discord
from discord.ext import commands
from discord.ui import View, Button, Select
import config
import asyncio
from flask import Flask
from threading import Thread

# ===== REPLIT KEEP ALIVE =====
app = Flask('')

@app.route('/')
def home():
    return "Bot en ligne !"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ===== BOT SETUP =====
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
ticket_count = 0

# ===== VIEW FERMETURE =====
class CloseTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔒 Fermer le ticket", style=discord.ButtonStyle.danger)
    async def close(self, interaction: discord.Interaction, button: Button):
        await interaction.channel.delete()

# ===== SELECT MENU =====
class TicketSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Achat Produit", description="Faire un achat ou demander un service", emoji="🛒"),
            discord.SelectOption(label="Question", description="Poser une question générale", emoji="❓"),
            discord.SelectOption(label="Problème Achat", description="Problème avec un achat", emoji="⚠️"),
        ]
        super().__init__(placeholder="Tweaks Service", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        global ticket_count
        ticket_count += 1

        reason = self.values[0].lower().replace(" ", "-")
        guild = interaction.guild
        category = guild.get_channel(config.CATEGORY_ID)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            guild.get_role(config.STAFF_ROLE_ID): discord.PermissionOverwrite(view_channel=True)
        }

        channel = await guild.create_text_channel(
            name=f"ticket-{ticket_count}-{reason}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="Ticket Ouvert !",
            description=f"**Utilisateur :** {interaction.user.mention}\n**Sujet :** {self.values[0]}",
            color=0x8f00ff
        )
        embed.set_footer(text="Tweaks Service")

        await channel.send(
            content=f"<@&{config.STAFF_ROLE_ID}>",
            embed=embed,
            view=CloseTicketView()
        )

        await interaction.response.send_message(
            f"Tweaks Ticket Crée !  : {channel.mention}",
            ephemeral=True
        )

# ===== VIEW PANEL =====
class TicketPanel(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

# ===== STATUT DYNAMIQUE =====
status_list = [
    "Tweaks Service I .gg/tweakservice",
    "Ouvert pour les tickets !",
    "Support 24/7"
]

async def change_status():
    await bot.wait_until_ready()
    while not bot.is_closed():
        for status in status_list:
            await bot.change_presence(activity=discord.Game(name=status), status=discord.Status.online)
            await asyncio.sleep(10)  # change toutes les 10 secondes

# ===== READY =====
@bot.event
async def on_ready():
    print(f"Bot connecté : {bot.user}")

    # Lancer le statut dynamique
    asyncio.create_task(change_status())

    # Envoi du panel de tickets
    channel = bot.get_channel(config.TICKET_PANEL_CHANNEL_ID)

    embed = discord.Embed(
        title="Tweaks Support",
        description="Tweaks Service est à votre service ! Cliquez sur le menu ci-dessous pour ouvrir un ticket.",
        color=0x8f00ff
    )
    embed.set_image(url="https://cdn.discordapp.com/attachments/1457160540706181297/1458074871220146289/KNClOQI.png?ex=695e518b&is=695d000b&hm=2f452328954c78a97146fe8d33b087d2ce82c80c6bf351e439bb4cdb98b675cd&animated=true")
    embed.set_footer(text="Tweaks Service")

    await channel.send(embed=embed, view=TicketPanel())

# ===== LANCEMENT DU BOT =====
keep_alive()  # serveur web pour rester 24/7
bot.run(config.TOKEN)