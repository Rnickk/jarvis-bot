"""
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝

Just A Rather Very Intelligent System
Discord Assistant Bot — Version 1.0

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

INSTALLATION :
  pip install discord.py aiohttp pytz

CONFIGURATION :
  1. Remplace TON_TOKEN_ICI par ton token Discord
  2. Active : Message Content Intent + Server Members Intent
  3. Lance : python jarvis.py

COMMANDES SLASH :
  /aide          → Toutes les commandes
  /setup         → Créer un serveur Discord complet
  /reset         → Annuler le setup en cours
  /heure         → Heure dans n'importe quel pays/ville
  /meteo         → Météo d'une ville
  /cherche       → Recherche sur le web (liens + résumé)
  /calcul        → Calculatrice avancée
  /traduit       → Traduire un texte
  /couleur       → Infos sur une couleur HEX
  /avatar        → Avatar d'un membre
  /serverinfo    → Infos sur le serveur
  /userinfo      → Infos sur un utilisateur
  /rappel        → Rappel dans X minutes
  /tirage        → Tirage au sort parmi des options
  /qr            → Générer un QR code

COMMANDES TEXTE (préfixe !) :
  !jarvis [question] → Parler à JARVIS (IA conversationnelle)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio
import math
import re
import json
import urllib.parse
from datetime import datetime, timezone
import pytz

# ═══════════════════════════════════════════
#  CONFIGURATION
# ═══════════════════════════════════════════

TOKEN = "TON_TOKEN_ICI" # ← Remplace ici
GEMINI_API_KEY = "TA_CLE_ICI" # ← Remplace par ta clé Gemini
PREFIX = "!"
JARVIS_COLOR = 0x00D4FF   # Bleu JARVIS
JARVIS_VERSION = "1.0"

# ═══════════════════════════════════════════
#  PERSONNALITÉ JARVIS
# ═══════════════════════════════════════════

JARVIS_QUOTES = [
    "À votre service.",
    "Calcul en cours...",
    "Bien reçu.",
    "Je suis là pour vous assister.",
    "Traitement de votre requête.",
    "Mes systèmes sont en ligne.",
    "Analyse complète.",
    "Opération effectuée avec succès.",
]

JARVIS_ERRORS = [
    "Je ne suis pas en mesure de traiter cette requête.",
    "Mes systèmes ont rencontré une anomalie.",
    "Requête invalide. Veuillez reformuler.",
    "Données insuffisantes pour répondre.",
]

# ═══════════════════════════════════════════
#  SETUP BOT
# ═══════════════════════════════════════════

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(f"""
╔══════════════════════════════════════╗
║  JARVIS — En ligne                   ║
║  Connecté : {str(bot.user):<26}║
║  Serveurs  : {str(len(bot.guilds)):<26}║
╚══════════════════════════════════════╝
    """)
    try:
        synced = await bot.tree.sync()
        print(f"  ✅ {len(synced)} commande(s) synchronisée(s)")
    except Exception as e:
        print(f"  ❌ Erreur sync : {e}")
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="/aide • JARVIS v1.0"
        )
    )

# ═══════════════════════════════════════════
#  HELPER — Embed JARVIS
# ═══════════════════════════════════════════

def jarvis_embed(title: str, description: str = "", color=None, footer: str = None) -> discord.Embed:
    embed = discord.Embed(
        title=f"⚡ {title}",
        description=description,
        color=color or JARVIS_COLOR
    )
    embed.set_footer(text=footer or f"JARVIS v{JARVIS_VERSION} • Just A Rather Very Intelligent System")
    return embed

# ═══════════════════════════════════════════
#  /aide
# ═══════════════════════════════════════════

@bot.tree.command(name="aide", description="Affiche toutes les commandes JARVIS")
async def aide(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⚡ JARVIS — Manuel de bord",
        description="*Just A Rather Very Intelligent System* • Votre assistant Discord personnel.",
        color=JARVIS_COLOR
    )
    embed.add_field(name="🌐 Internet & Infos", value=(
        "`/cherche` — Recherche web avec liens\n"
        "`/heure` — Heure dans n'importe quelle ville\n"
        "`/meteo` — Météo d'une ville\n"
        "`/couleur` — Infos d'une couleur HEX"
    ), inline=False)
    embed.add_field(name="🛠️ Utilitaires", value=(
        "`/calcul` — Calculatrice (formules complexes)\n"
        "`/traduit` — Traduction de texte\n"
        "`/rappel` — Rappel dans X minutes\n"
        "`/tirage` — Tirage au sort\n"
        "`/qr` — Générer un QR code"
    ), inline=False)
    embed.add_field(name="👤 Serveur & Membres", value=(
        "`/serverinfo` — Infos sur ce serveur\n"
        "`/userinfo` — Infos sur un membre\n"
        "`/avatar` — Avatar d'un membre"
    ), inline=False)
    embed.add_field(name="🏗️ Création de serveur", value=(
        "`/setup` — Assistant création de serveur complet\n"
        "`/reset` — Annuler le setup en cours"
    ), inline=False)
    embed.add_field(name="💬 IA Conversationnelle", value=(
        "`!jarvis [question]` — Posez n'importe quelle question à JARVIS"
    ), inline=False)
    embed.set_thumbnail(url=bot.user.display_avatar.url)
    embed.set_footer(text=f"JARVIS v{JARVIS_VERSION} • {len(bot.tree.get_commands())} commandes disponibles")
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /heure — Fuseau horaire
# ═══════════════════════════════════════════

TIMEZONE_MAP = {
    # Villes et pays courants → timezone
    "paris": "Europe/Paris", "france": "Europe/Paris",
    "london": "Europe/London", "londres": "Europe/London", "uk": "Europe/London",
    "new york": "America/New_York", "new-york": "America/New_York", "usa": "America/New_York",
    "los angeles": "America/Los_Angeles", "la": "America/Los_Angeles",
    "tokyo": "Asia/Tokyo", "japon": "Asia/Tokyo", "japan": "Asia/Tokyo",
    "dubai": "Asia/Dubai", "emirats": "Asia/Dubai",
    "moscou": "Europe/Moscow", "moscow": "Europe/Moscow", "russie": "Europe/Moscow",
    "beijing": "Asia/Shanghai", "pekin": "Asia/Shanghai", "chine": "Asia/Shanghai",
    "sydney": "Australia/Sydney", "australie": "Australia/Sydney",
    "toronto": "America/Toronto", "canada": "America/Toronto",
    "berlin": "Europe/Berlin", "allemagne": "Europe/Berlin",
    "madrid": "Europe/Madrid", "espagne": "Europe/Madrid",
    "rome": "Europe/Rome", "italie": "Europe/Rome",
    "amsterdam": "Europe/Amsterdam",
    "bruxelles": "Europe/Brussels", "belgique": "Europe/Brussels",
    "geneve": "Europe/Zurich", "zurich": "Europe/Zurich", "suisse": "Europe/Zurich",
    "montreal": "America/Montreal",
    "miami": "America/New_York",
    "chicago": "America/Chicago",
    "seoul": "Asia/Seoul", "coree": "Asia/Seoul",
    "singapour": "Asia/Singapore", "singapore": "Asia/Singapore",
    "bangkok": "Asia/Bangkok", "thailande": "Asia/Bangkok",
    "cairo": "Africa/Cairo", "le caire": "Africa/Cairo", "egypte": "Africa/Cairo",
    "sao paulo": "America/Sao_Paulo", "bresil": "America/Sao_Paulo",
    "buenos aires": "America/Argentina/Buenos_Aires", "argentine": "America/Argentina/Buenos_Aires",
    "mexico": "America/Mexico_City",
    "stockholm": "Europe/Stockholm", "suede": "Europe/Stockholm",
    "oslo": "Europe/Oslo", "norvege": "Europe/Oslo",
    "helsinki": "Europe/Helsinki", "finlande": "Europe/Helsinki",
    "varsovie": "Europe/Warsaw", "pologne": "Europe/Warsaw",
    "istanbul": "Europe/Istanbul", "turquie": "Europe/Istanbul",
    "tel aviv": "Asia/Jerusalem", "israel": "Asia/Jerusalem",
    "mumbai": "Asia/Kolkata", "inde": "Asia/Kolkata", "delhi": "Asia/Kolkata",
    "karachi": "Asia/Karachi", "pakistan": "Asia/Karachi",
    "nairobi": "Africa/Nairobi", "kenya": "Africa/Nairobi",
    "lagos": "Africa/Lagos", "nigeria": "Africa/Lagos",
    "casablanca": "Africa/Casablanca", "maroc": "Africa/Casablanca",
    "alger": "Africa/Algiers", "algerie": "Africa/Algiers",
    "tunis": "Africa/Tunis", "tunisie": "Africa/Tunis",
    "dakar": "Africa/Dakar", "senegal": "Africa/Dakar",
    "hawaii": "Pacific/Honolulu",
    "anchorage": "America/Anchorage", "alaska": "America/Anchorage",
    "denver": "America/Denver",
    "phoenix": "America/Phoenix",
    "seattle": "America/Los_Angeles",
    "auckland": "Pacific/Auckland", "nouvelle-zelande": "Pacific/Auckland",
    "jakarta": "Asia/Jakarta", "indonesie": "Asia/Jakarta",
    "manila": "Asia/Manila", "philippines": "Asia/Manila",
    "hong kong": "Asia/Hong_Kong",
    "taipei": "Asia/Taipei", "taiwan": "Asia/Taipei",
    "kuala lumpur": "Asia/Kuala_Lumpur", "malaisie": "Asia/Kuala_Lumpur",
}

@bot.tree.command(name="heure", description="Affiche l'heure actuelle dans une ville ou un pays")
@app_commands.describe(lieu="Ville ou pays (ex: Tokyo, Paris, New York...)")
async def heure(interaction: discord.Interaction, lieu: str):
    lieu_lower = lieu.lower().strip()
    tz_name = TIMEZONE_MAP.get(lieu_lower)

    # Essaie de trouver partiellement
    if not tz_name:
        for key, val in TIMEZONE_MAP.items():
            if lieu_lower in key or key in lieu_lower:
                tz_name = val
                break

    # Essaie directement comme timezone pytz
    if not tz_name:
        try:
            pytz.timezone(lieu)
            tz_name = lieu
        except:
            pass

    if not tz_name:
        embed = jarvis_embed(
            "Heure — Lieu inconnu",
            f"Je ne connais pas **{lieu}**.\n\nEssaie : `Paris`, `Tokyo`, `New York`, `Dubai`, `Sydney`...",
            color=0xE74C3C
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    try:
        tz = pytz.timezone(tz_name)
        now = datetime.now(tz)
        utc_offset = now.strftime("%z")
        utc_str = f"UTC{utc_offset[:3]}:{utc_offset[3:]}" if len(utc_offset) == 5 else f"UTC{utc_offset}"

        # Emoji heure
        hour = now.hour
        if 6 <= hour < 12:
            time_emoji = "🌅"
        elif 12 <= hour < 18:
            time_emoji = "☀️"
        elif 18 <= hour < 22:
            time_emoji = "🌆"
        else:
            time_emoji = "🌙"

        embed = jarvis_embed(
            f"Heure — {lieu.title()}",
            f"{time_emoji} **{now.strftime('%H:%M:%S')}**\n"
            f"📅 {now.strftime('%A %d %B %Y')}\n"
            f"🌍 Fuseau : `{tz_name}` ({utc_str})"
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Erreur : {e}", ephemeral=True)

# ═══════════════════════════════════════════
#  /meteo — Météo via wttr.in (sans API key)
# ═══════════════════════════════════════════

@bot.tree.command(name="meteo", description="Météo actuelle d'une ville")
@app_commands.describe(ville="Nom de la ville")
async def meteo(interaction: discord.Interaction, ville: str):
    await interaction.response.defer()
    url = f"https://wttr.in/{urllib.parse.quote(ville)}?format=j1&lang=fr"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    raise Exception("Ville non trouvée")
                data = await resp.json()

        current = data["current_condition"][0]
        area = data["nearest_area"][0]
        city_name = area["areaName"][0]["value"]
        country = area["country"][0]["value"]

        temp_c = current["temp_C"]
        feels_like = current["FeelsLikeC"]
        humidity = current["humidity"]
        wind_kmph = current["windspeedKmph"]
        wind_dir = current["winddir16Point"]
        desc = current["lang_fr"][0]["value"] if current.get("lang_fr") else current["weatherDesc"][0]["value"]
        visibility = current["visibility"]
        uv = current["uvIndex"]
        cloud = current["cloudcover"]

        # Emoji météo
        desc_lower = desc.lower()
        if "soleil" in desc_lower or "clair" in desc_lower or "ensoleillé" in desc_lower:
            emoji = "☀️"
        elif "nuage" in desc_lower or "couvert" in desc_lower:
            emoji = "☁️"
        elif "pluie" in desc_lower or "averse" in desc_lower:
            emoji = "🌧️"
        elif "neige" in desc_lower:
            emoji = "❄️"
        elif "orage" in desc_lower or "tonnerre" in desc_lower:
            emoji = "⛈️"
        elif "brouillard" in desc_lower or "brume" in desc_lower:
            emoji = "🌫️"
        elif "partiellement" in desc_lower:
            emoji = "⛅"
        else:
            emoji = "🌡️"

        embed = jarvis_embed(
            f"Météo — {city_name}, {country}",
            f"{emoji} **{desc}**"
        )
        embed.add_field(name="🌡️ Température", value=f"**{temp_c}°C** (ressenti {feels_like}°C)", inline=True)
        embed.add_field(name="💧 Humidité", value=f"{humidity}%", inline=True)
        embed.add_field(name="💨 Vent", value=f"{wind_kmph} km/h {wind_dir}", inline=True)
        embed.add_field(name="👁️ Visibilité", value=f"{visibility} km", inline=True)
        embed.add_field(name="☁️ Nuages", value=f"{cloud}%", inline=True)
        embed.add_field(name="🔆 Indice UV", value=str(uv), inline=True)

        # Prévisions 3 jours
        weather_days = data.get("weather", [])[:3]
        if weather_days:
            previsions = ""
            jours = ["Aujourd'hui", "Demain", "Après-demain"]
            for i, day in enumerate(weather_days):
                max_t = day["maxtempC"]
                min_t = day["mintempC"]
                previsions += f"**{jours[i]}** : {min_t}°C → {max_t}°C\n"
            embed.add_field(name="📅 Prévisions", value=previsions, inline=False)

        await interaction.followup.send(embed=embed)

    except Exception as e:
        embed = jarvis_embed(
            "Météo — Erreur",
            f"Impossible de récupérer la météo pour **{ville}**.\nVérifie l'orthographe de la ville.",
            color=0xE74C3C
        )
        await interaction.followup.send(embed=embed)

# ═══════════════════════════════════════════
#  /cherche — Recherche web (DuckDuckGo)
# ═══════════════════════════════════════════

@bot.tree.command(name="cherche", description="Recherche sur le web et retourne les meilleurs liens")
@app_commands.describe(requete="Ce que tu veux rechercher")
async def cherche(interaction: discord.Interaction, requete: str):
    await interaction.response.defer()
    url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(requete)}&format=json&no_html=1&skip_disambig=1"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8),
                                   headers={"User-Agent": "JARVISBot/1.0"}) as resp:
                data = await resp.json(content_type=None)

        embed = jarvis_embed(f"Recherche — {requete}")

        # Réponse instantanée
        abstract = data.get("AbstractText", "")
        abstract_url = data.get("AbstractURL", "")
        abstract_source = data.get("AbstractSource", "")

        if abstract:
            embed.add_field(
                name=f"📖 {abstract_source}",
                value=f"{abstract[:400]}{'...' if len(abstract) > 400 else ''}\n[Lire la suite]({abstract_url})",
                inline=False
            )

        # Résultats connexes
        related = data.get("RelatedTopics", [])
        links = []
        for item in related[:6]:
            if isinstance(item, dict) and "FirstURL" in item and "Text" in item:
                text = item["Text"][:80]
                url_item = item["FirstURL"]
                links.append(f"🔗 [{text}...]({url_item})")

        if links:
            embed.add_field(name="🌐 Résultats connexes", value="\n".join(links), inline=False)

        # Lien de recherche direct
        google_url = f"https://www.google.com/search?q={urllib.parse.quote(requete)}"
        duckduck_url = f"https://duckduckgo.com/?q={urllib.parse.quote(requete)}"
        embed.add_field(
            name="🔍 Ouvrir dans un navigateur",
            value=f"[Google]({google_url}) • [DuckDuckGo]({duckduck_url}) • [YouTube](https://www.youtube.com/results?search_query={urllib.parse.quote(requete)}) • [Wikipedia](https://fr.wikipedia.org/w/index.php?search={urllib.parse.quote(requete)})",
            inline=False
        )

        if not abstract and not links:
            embed.description = (
                f"Aucun résultat instantané trouvé pour **{requete}**.\n\n"
                f"[Rechercher sur Google]({google_url})\n"
                f"[Rechercher sur DuckDuckGo]({duckduck_url})"
            )

        await interaction.followup.send(embed=embed)

    except Exception as e:
        google_url = f"https://www.google.com/search?q={urllib.parse.quote(requete)}"
        embed = jarvis_embed(
            f"Recherche — {requete}",
            f"[🔍 Voir les résultats sur Google]({google_url})\n"
            f"[🦆 Voir les résultats sur DuckDuckGo](https://duckduckgo.com/?q={urllib.parse.quote(requete)})"
        )
        await interaction.followup.send(embed=embed)

# ═══════════════════════════════════════════
#  /calcul — Calculatrice
# ═══════════════════════════════════════════

SAFE_MATH = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "log2": math.log2, "exp": math.exp, "abs": abs,
    "ceil": math.ceil, "floor": math.floor, "round": round,
    "pi": math.pi, "e": math.e, "inf": math.inf,
    "pow": pow, "factorial": math.factorial,
}

@bot.tree.command(name="calcul", description="Calculatrice avancée (supporte sin, cos, sqrt, log...)")
@app_commands.describe(expression="Expression mathématique (ex: sqrt(144), sin(pi/2), 2**10)")
async def calcul(interaction: discord.Interaction, expression: str):
    try:
        # Nettoyage et sécurité
        expr_clean = expression.replace("^", "**").replace("×", "*").replace("÷", "/")
        # Bloque les imports et fonctions dangereuses
        forbidden = ["import", "exec", "eval", "open", "os", "__", "subprocess"]
        for f in forbidden:
            if f in expr_clean.lower():
                raise ValueError("Expression non autorisée.")

        result = eval(expr_clean, {"__builtins__": {}}, SAFE_MATH)

        if isinstance(result, float):
            if result == int(result) and abs(result) < 1e15:
                result_str = str(int(result))
            else:
                result_str = f"{result:.10g}"
        else:
            result_str = str(result)

        embed = jarvis_embed(
            "Calculatrice",
            f"```\n{expression} = {result_str}\n```"
        )
        embed.add_field(name="Expression", value=f"`{expression}`", inline=True)
        embed.add_field(name="Résultat", value=f"**{result_str}**", inline=True)
        await interaction.response.send_message(embed=embed)

    except ZeroDivisionError:
        await interaction.response.send_message(
            embed=jarvis_embed("Calculatrice — Erreur", "❌ Division par zéro impossible.", color=0xE74C3C),
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            embed=jarvis_embed("Calculatrice — Erreur", f"❌ Expression invalide : `{expression}`\n\nExemples : `sqrt(144)`, `2**10`, `sin(pi/2)`, `log(100)`", color=0xE74C3C),
            ephemeral=True
        )

# ═══════════════════════════════════════════
#  /traduit — Traduction (via MyMemory)
# ═══════════════════════════════════════════

LANGUES = {
    "français": "fr", "anglais": "en", "espagnol": "es", "allemand": "de",
    "italien": "it", "portugais": "pt", "japonais": "ja", "chinois": "zh",
    "arabe": "ar", "russe": "ru", "coréen": "ko", "néerlandais": "nl",
    "polonais": "pl", "turc": "tr", "suédois": "sv", "grec": "el",
    "fr": "fr", "en": "en", "es": "es", "de": "de", "it": "it",
    "pt": "pt", "ja": "ja", "zh": "zh", "ar": "ar", "ru": "ru", "ko": "ko",
}

@bot.tree.command(name="traduit", description="Traduit un texte dans une autre langue")
@app_commands.describe(
    texte="Le texte à traduire",
    vers="Langue cible (ex: anglais, espagnol, japonais...)",
    depuis="Langue source (optionnel, auto-détection par défaut)"
)
async def traduit(interaction: discord.Interaction, texte: str, vers: str, depuis: str = "auto"):
    await interaction.response.defer()

    lang_to = LANGUES.get(vers.lower(), vers.lower()[:2])
    lang_from = LANGUES.get(depuis.lower(), "auto") if depuis != "auto" else "auto"
    lang_pair = f"{lang_from}|{lang_to}" if lang_from != "auto" else f"auto|{lang_to}"

    url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(texte)}&langpair={lang_pair}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                data = await resp.json()

        translated = data["responseData"]["translatedText"]
        match_score = data["responseData"].get("match", 0)

        embed = jarvis_embed("Traduction")
        embed.add_field(name=f"📝 Texte original", value=texte[:1024], inline=False)
        embed.add_field(name=f"🌐 Traduction → {vers.title()}", value=translated[:1024], inline=False)
        if match_score:
            embed.add_field(name="Fiabilité", value=f"{int(float(match_score)*100)}%", inline=True)

        await interaction.followup.send(embed=embed)

    except Exception as e:
        await interaction.followup.send(
            embed=jarvis_embed("Traduction — Erreur", f"❌ Impossible de traduire. Vérifie le nom de la langue.", color=0xE74C3C)
        )

# ═══════════════════════════════════════════
#  /couleur — Infos couleur HEX
# ═══════════════════════════════════════════

@bot.tree.command(name="couleur", description="Affiche les infos d'une couleur HEX")
@app_commands.describe(hex="Code couleur HEX (ex: FF5733 ou #FF5733)")
async def couleur(interaction: discord.Interaction, hex: str):
    hex_clean = hex.replace("#", "").upper().strip()

    if not re.match(r'^[0-9A-F]{6}$', hex_clean):
        await interaction.response.send_message(
            embed=jarvis_embed("Couleur — Erreur", "❌ Format invalide. Exemple : `FF5733` ou `#FF5733`", color=0xE74C3C),
            ephemeral=True
        )
        return

    r = int(hex_clean[0:2], 16)
    g = int(hex_clean[2:4], 16)
    b = int(hex_clean[4:6], 16)
    int_color = int(hex_clean, 16)

    # HSL conversion
    r_n, g_n, b_n = r/255, g/255, b/255
    cmax, cmin = max(r_n, g_n, b_n), min(r_n, g_n, b_n)
    delta = cmax - cmin
    l = (cmax + cmin) / 2
    s = 0 if delta == 0 else delta / (1 - abs(2*l - 1))
    if delta == 0:
        h = 0
    elif cmax == r_n:
        h = 60 * (((g_n - b_n)/delta) % 6)
    elif cmax == g_n:
        h = 60 * ((b_n - r_n)/delta + 2)
    else:
        h = 60 * ((r_n - g_n)/delta + 4)

    # Luminosité perçue → texte blanc ou noir
    luminance = 0.299*r + 0.587*g + 0.114*b
    contrast = "Texte blanc recommandé" if luminance < 128 else "Texte noir recommandé"

    embed = discord.Embed(
        title=f"⚡ Couleur — #{hex_clean}",
        color=int_color
    )
    embed.add_field(name="🎨 HEX", value=f"`#{hex_clean}`", inline=True)
    embed.add_field(name="🔴🟢🔵 RGB", value=f"`rgb({r}, {g}, {b})`", inline=True)
    embed.add_field(name="🌈 HSL", value=f"`hsl({h:.0f}°, {s*100:.0f}%, {l*100:.0f}%)`", inline=True)
    embed.add_field(name="💡 Luminosité", value=f"{luminance:.0f}/255 — {contrast}", inline=False)
    embed.add_field(name="🖼️ Aperçu", value=f"[Voir la couleur](https://www.color-hex.com/color/{hex_clean.lower()})", inline=True)
    embed.set_footer(text=f"JARVIS v{JARVIS_VERSION}")
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /avatar
# ═══════════════════════════════════════════

@bot.tree.command(name="avatar", description="Affiche l'avatar d'un membre")
@app_commands.describe(membre="Le membre dont tu veux voir l'avatar (toi par défaut)")
async def avatar(interaction: discord.Interaction, membre: discord.Member = None):
    target = membre or interaction.user
    embed = jarvis_embed(f"Avatar — {target.display_name}")
    embed.set_image(url=target.display_avatar.url)
    embed.add_field(name="Liens", value=(
        f"[PNG]({target.display_avatar.with_format('png').url}) • "
        f"[JPG]({target.display_avatar.with_format('jpg').url}) • "
        f"[WEBP]({target.display_avatar.with_format('webp').url})"
    ))
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /serverinfo
# ═══════════════════════════════════════════

@bot.tree.command(name="serverinfo", description="Informations détaillées sur ce serveur")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    text_channels = len(guild.text_channels)
    voice_channels = len(guild.voice_channels)
    categories = len(guild.categories)
    roles = len(guild.roles) - 1  # Exclude @everyone
    online = sum(1 for m in guild.members if m.status != discord.Status.offline)
    bots = sum(1 for m in guild.members if m.bot)

    embed = jarvis_embed(f"Serveur — {guild.name}")
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="👑 Propriétaire", value=guild.owner.mention if guild.owner else "Inconnu", inline=True)
    embed.add_field(name="📅 Créé le", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="🆔 ID", value=f"`{guild.id}`", inline=True)
    embed.add_field(name="👥 Membres", value=f"**{guild.member_count}** total\n🟢 {online} en ligne\n🤖 {bots} bots", inline=True)
    embed.add_field(name="💬 Salons", value=f"📝 {text_channels} texte\n🔊 {voice_channels} vocal\n📁 {categories} catégories", inline=True)
    embed.add_field(name="🎭 Rôles", value=str(roles), inline=True)
    embed.add_field(name="🚀 Boost", value=f"Niveau {guild.premium_tier} ({guild.premium_subscription_count} boosts)", inline=True)
    embed.add_field(name="🌍 Région", value=str(guild.preferred_locale), inline=True)
    embed.add_field(name="🔒 Vérification", value=str(guild.verification_level).title(), inline=True)
    if guild.banner:
        embed.set_image(url=guild.banner.url)
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /userinfo
# ═══════════════════════════════════════════

@bot.tree.command(name="userinfo", description="Informations sur un membre du serveur")
@app_commands.describe(membre="Le membre à inspecter (toi par défaut)")
async def userinfo(interaction: discord.Interaction, membre: discord.Member = None):
    target = membre or interaction.user
    roles_list = [r.mention for r in target.roles if r.name != "@everyone"]

    embed = jarvis_embed(f"Profil — {target.display_name}")
    embed.set_thumbnail(url=target.display_avatar.url)
    embed.add_field(name="🏷️ Tag", value=str(target), inline=True)
    embed.add_field(name="🆔 ID", value=f"`{target.id}`", inline=True)
    embed.add_field(name="🤖 Bot", value="Oui" if target.bot else "Non", inline=True)
    embed.add_field(name="📅 Compte créé", value=target.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="📥 Rejoint le", value=target.joined_at.strftime("%d/%m/%Y") if target.joined_at else "Inconnu", inline=True)
    embed.add_field(name="🎨 Couleur", value=str(target.color), inline=True)
    if roles_list:
        embed.add_field(name=f"🎭 Rôles ({len(roles_list)})", value=" ".join(roles_list[:10]) + ("..." if len(roles_list) > 10 else ""), inline=False)
    top_role = target.top_role
    if top_role.name != "@everyone":
        embed.add_field(name="👑 Rôle principal", value=top_role.mention, inline=True)
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /rappel
# ═══════════════════════════════════════════

@bot.tree.command(name="rappel", description="Définir un rappel dans X minutes")
@app_commands.describe(
    minutes="Dans combien de minutes (max 1440 = 24h)",
    message="Ton rappel"
)
async def rappel(interaction: discord.Interaction, minutes: int, message: str):
    if minutes < 1 or minutes > 1440:
        await interaction.response.send_message(
            embed=jarvis_embed("Rappel — Erreur", "❌ Durée entre 1 et 1440 minutes (24h).", color=0xE74C3C),
            ephemeral=True
        )
        return

    heures = minutes // 60
    mins = minutes % 60
    duree_str = f"{heures}h{mins:02d}" if heures > 0 else f"{minutes} minute{'s' if minutes > 1 else ''}"

    embed = jarvis_embed(
        "Rappel programmé ✅",
        f"Je te rappellerai dans **{duree_str}**.\n📝 Message : *{message}*"
    )
    await interaction.response.send_message(embed=embed)

    await asyncio.sleep(minutes * 60)

    rappel_embed = discord.Embed(
        title="⏰ JARVIS — Rappel !",
        description=f"{interaction.user.mention}\n\n📝 **{message}**",
        color=JARVIS_COLOR
    )
    rappel_embed.set_footer(text=f"Rappel programmé il y a {duree_str}")
    await interaction.followup.send(embed=rappel_embed)

# ═══════════════════════════════════════════
#  /tirage — Tirage au sort
# ═══════════════════════════════════════════

@bot.tree.command(name="tirage", description="Tirage au sort parmi des options séparées par des virgules")
@app_commands.describe(options="Options séparées par des virgules (ex: Pizza, Sushi, Burger)")
async def tirage(interaction: discord.Interaction, options: str):
    import random
    choices = [o.strip() for o in options.split(",") if o.strip()]
    if len(choices) < 2:
        await interaction.response.send_message(
            embed=jarvis_embed("Tirage — Erreur", "❌ Il faut au moins 2 options séparées par des virgules.", color=0xE74C3C),
            ephemeral=True
        )
        return

    winner = random.choice(choices)
    embed = jarvis_embed(
        "Tirage au sort 🎰",
        f"Parmi {len(choices)} options, JARVIS a choisi :\n\n🏆 **{winner}**"
    )
    embed.add_field(name="Toutes les options", value=" • ".join(choices), inline=False)
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  /qr — Générateur de QR code
# ═══════════════════════════════════════════

@bot.tree.command(name="qr", description="Génère un QR code pour un texte ou une URL")
@app_commands.describe(contenu="URL ou texte à encoder en QR code")
async def qr(interaction: discord.Interaction, contenu: str):
    encoded = urllib.parse.quote(contenu)
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded}"

    embed = jarvis_embed(f"QR Code", f"QR code généré pour :\n`{contenu[:100]}`")
    embed.set_image(url=qr_url)
    await interaction.response.send_message(embed=embed)

# ═══════════════════════════════════════════
#  !jarvis — IA Conversationnelle
# ═══════════════════════════════════════════

JARVIS_SYSTEM = """Tu es JARVIS (Just A Rather Very Intelligent System), l'assistant IA personnel d'un serveur Discord.
Tu parles en français par défaut, de façon précise, intelligente et légèrement formel, comme l'IA du film Iron Man.
Tu es utile, efficace, et parfois légèrement humoristique. Tes réponses sont concises (max 3-4 phrases pour le chat Discord).
Tu peux répondre à des questions générales, donner des conseils, expliquer des concepts.
Commence parfois tes réponses par des phrases comme "Bien reçu.", "Analyse en cours.", "À votre service." etc."""

CONVERSATION_HISTORY = {}  # user_id -> liste de messages

@bot.command(name="jarvis")
async def jarvis_chat(ctx, *, question: str = None):
    if not question:
        embed = jarvis_embed(
            "JARVIS",
            "Oui ? Posez votre question. Exemple : `!jarvis Quelle est la capitale de l'Australie ?`"
        )
        await ctx.send(embed=embed)
        return

    async with ctx.typing():
        user_id = ctx.author.id

        if user_id not in CONVERSATION_HISTORY:
            CONVERSATION_HISTORY[user_id] = []

        CONVERSATION_HISTORY[user_id].append({
            "role": "user",
            "content": question
        })

        # Garder seulement les 10 derniers échanges
        if len(CONVERSATION_HISTORY[user_id]) > 20:
            CONVERSATION_HISTORY[user_id] = CONVERSATION_HISTORY[user_id][-20:]

        try:
            history_text = ""
            for msg in CONVERSATION_HISTORY[user_id]:
                role = "Utilisateur" if msg["role"] == "user" else "JARVIS"
                history_text += f"{role}: {msg['content']}\n"

            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": f"{JARVIS_SYSTEM}\n\nConversation :\n{history_text}"
                            }
                        ]
                    }
                ]
            }

            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
            )

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=aiohttp.ClientTimeout(total=20)
                ) as resp:
                    data = await resp.json()

            if "candidates" in data and data["candidates"]:
                reply = data["candidates"][0]["content"]["parts"][0]["text"]

                CONVERSATION_HISTORY[user_id].append({
                    "role": "assistant",
                    "content": reply
                })

                embed = discord.Embed(
                    description=reply,
                    color=JARVIS_COLOR
                )
                embed.set_author(
                    name="JARVIS",
                    icon_url=bot.user.display_avatar.url
                )
                embed.set_footer(
                    text=f"!jarvis [question] • Demandé par {ctx.author.display_name}"
                )

                await ctx.send(embed=embed)

            else:
                raise Exception("Réponse vide")

        except Exception as e:
            import random
            fallback = random.choice([
                "Mes systèmes de traitement sont momentanément surchargés. Réessayez dans un instant.",
                "Connexion au noyau de traitement interrompue. Requête en attente.",
                "Analyse impossible pour le moment. Mes serveurs sont en maintenance."
            ])
            embed = jarvis_embed("JARVIS", fallback, color=0xF39C12)
            await ctx.send(embed=embed)

# ═══════════════════════════════════════════
#  EVENTS — Messages & Bienvenue
# ═══════════════════════════════════════════

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Réponse si on mentionne le bot
    if bot.user in message.mentions:
        embed = discord.Embed(
            description="⚡ Oui ? Utilisez `/aide` pour voir mes commandes, ou `!jarvis [question]` pour me parler.",
            color=JARVIS_COLOR
        )
        embed.set_author(name="JARVIS", icon_url=bot.user.display_avatar.url)
        await message.channel.send(embed=embed)

    await bot.process_commands(message)

# ═══════════════════════════════════════════
#  SETUP SERVEUR (repris du bot précédent)
# ═══════════════════════════════════════════

TEMPLATES = {
    "gaming": {
        "label": "🎮 Gaming",
        "categories": [
            {"name": "📢 INFOS", "channels": [
                {"name": "annonces", "type": "text"},
                {"name": "règlement", "type": "text"},
                {"name": "mises-à-jour", "type": "text"},
            ]},
            {"name": "💬 GÉNÉRAL", "channels": [
                {"name": "général", "type": "text"},
                {"name": "présentation", "type": "text"},
                {"name": "memes", "type": "text"},
                {"name": "recherche-équipe", "type": "text"},
            ]},
            {"name": "🎮 JEUX", "channels": [
                {"name": "minecraft", "type": "text"},
                {"name": "valorant", "type": "text"},
                {"name": "autres-jeux", "type": "text"},
            ]},
            {"name": "🔊 VOCAL", "channels": [
                {"name": "Salon Général", "type": "voice"},
                {"name": "Gaming 1", "type": "voice"},
                {"name": "Gaming 2", "type": "voice"},
                {"name": "AFK", "type": "voice"},
            ]},
        ],
        "roles": [
            {"name": "👑 Fondateur", "color": 0xFFD700, "permissions": "admin"},
            {"name": "🛡️ Modérateur", "color": 0x3498DB, "permissions": "mod"},
            {"name": "⭐ Vétéran", "color": 0x9B59B6, "permissions": "member"},
            {"name": "🎮 Membre", "color": 0x2ECC71, "permissions": "member"},
            {"name": "🆕 Nouveau", "color": 0x95A5A6, "permissions": "new"},
        ],
        "rules": [
            "Respectez tous les membres du serveur.",
            "Pas de spam, pub ou contenu NSFW.",
            "Parlez français dans les salons généraux.",
            "Pas de triche ni de toxicité dans les jeux.",
            "Suivez les instructions des modérateurs.",
        ]
    },
    "communaute": {
        "label": "👥 Communauté",
        "categories": [
            {"name": "📢 INFORMATIONS", "channels": [
                {"name": "annonces", "type": "text"},
                {"name": "règlement", "type": "text"},
                {"name": "rôles-réactions", "type": "text"},
            ]},
            {"name": "💬 DISCUSSION", "channels": [
                {"name": "général", "type": "text"},
                {"name": "présentation", "type": "text"},
                {"name": "humour", "type": "text"},
                {"name": "médias", "type": "text"},
            ]},
            {"name": "🎨 CRÉATIF", "channels": [
                {"name": "art", "type": "text"},
                {"name": "musique", "type": "text"},
                {"name": "projets", "type": "text"},
            ]},
            {"name": "🔊 VOCAL", "channels": [
                {"name": "Lounge", "type": "voice"},
                {"name": "Discussion", "type": "voice"},
                {"name": "AFK", "type": "voice"},
            ]},
        ],
        "roles": [
            {"name": "👑 Admin", "color": 0xE74C3C, "permissions": "admin"},
            {"name": "🛡️ Modo", "color": 0x3498DB, "permissions": "mod"},
            {"name": "💎 Premium", "color": 0xF39C12, "permissions": "member"},
            {"name": "✅ Membre", "color": 0x2ECC71, "permissions": "member"},
            {"name": "🔰 Nouveau", "color": 0x95A5A6, "permissions": "new"},
        ],
        "rules": [
            "Soyez respectueux et bienveillants.",
            "Pas de harcèlement, discrimination ou contenu offensant.",
            "Pas de spam ni de publicité non autorisée.",
            "Restez dans le sujet de chaque salon.",
            "Signalez tout problème à l'équipe de modération.",
        ]
    },
    "education": {
        "label": "📚 Éducation",
        "categories": [
            {"name": "📢 INFOS", "channels": [
                {"name": "annonces", "type": "text"},
                {"name": "règlement", "type": "text"},
                {"name": "ressources", "type": "text"},
            ]},
            {"name": "📖 COURS", "channels": [
                {"name": "maths", "type": "text"},
                {"name": "sciences", "type": "text"},
                {"name": "langues", "type": "text"},
                {"name": "informatique", "type": "text"},
            ]},
            {"name": "🤝 ENTRAIDE", "channels": [
                {"name": "questions-réponses", "type": "text"},
                {"name": "partage-notes", "type": "text"},
                {"name": "révisions", "type": "text"},
            ]},
            {"name": "🔊 VOCAL", "channels": [
                {"name": "Révisions Groupe", "type": "voice"},
                {"name": "Discussion Libre", "type": "voice"},
            ]},
        ],
        "roles": [
            {"name": "👑 Admin", "color": 0xE74C3C, "permissions": "admin"},
            {"name": "👨‍🏫 Tuteur", "color": 0x3498DB, "permissions": "mod"},
            {"name": "🎓 Étudiant confirmé", "color": 0x9B59B6, "permissions": "member"},
            {"name": "📚 Étudiant", "color": 0x2ECC71, "permissions": "member"},
            {"name": "🆕 Nouveau", "color": 0x95A5A6, "permissions": "new"},
        ],
        "rules": [
            "Respectez tous les membres, peu importe leur niveau.",
            "Posez des questions claires et précises.",
            "Restez dans le sujet de chaque salon.",
            "Entraidez-vous avec bienveillance.",
        ]
    },
}

sessions = {}

class SetupSession:
    def __init__(self, guild, user):
        self.guild = guild
        self.user = user
        self.step = "template"
        self.server_name = guild.name
        self.template_key = None
        self.welcome_message = None
        self.rules = []

def get_permissions(perm_level):
    if perm_level == "admin":
        return discord.Permissions(administrator=True)
    elif perm_level == "mod":
        return discord.Permissions(kick_members=True, ban_members=True, manage_messages=True,
            read_messages=True, send_messages=True, embed_links=True, attach_files=True,
            read_message_history=True, mute_members=True, move_members=True)
    elif perm_level == "member":
        return discord.Permissions(read_messages=True, send_messages=True, embed_links=True,
            attach_files=True, read_message_history=True, connect=True, speak=True, add_reactions=True)
    else:
        return discord.Permissions(read_messages=True, send_messages=True, read_message_history=True, connect=True)

@bot.tree.command(name="setup", description="Lance l'assistant JARVIS de création de serveur")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    guild = interaction.guild
    if guild.id in sessions:
        await interaction.response.send_message("⚠️ Un setup est déjà en cours. Utilise `/reset` pour recommencer.", ephemeral=True)
        return
    session = SetupSession(guild, interaction.user)
    sessions[guild.id] = session

    embed = discord.Embed(
        title="⚡ JARVIS — Assistant Création de Serveur",
        description=(
            "Bonjour. Je suis **JARVIS**, votre assistant personnel.\n"
            "Je vais configurer votre serveur Discord en quelques étapes.\n\n"
            "**Étape 1/5 — Sélectionnez un template :**"
        ),
        color=JARVIS_COLOR
    )
    embed.set_footer(text="JARVIS • Tapez /reset pour annuler à tout moment")
    await interaction.response.send_message(embed=embed, view=TemplateSelectView(session))

@bot.tree.command(name="reset", description="Annule le setup JARVIS en cours")
@app_commands.checks.has_permissions(administrator=True)
async def reset_setup(interaction: discord.Interaction):
    if interaction.guild.id in sessions:
        del sessions[interaction.guild.id]
        await interaction.response.send_message(embed=jarvis_embed("Setup annulé", "Vous pouvez relancer `/setup` quand vous le souhaitez."), ephemeral=True)
    else:
        await interaction.response.send_message(embed=jarvis_embed("Aucun setup en cours", "Lancez `/setup` pour commencer."), ephemeral=True)

class TemplateSelectView(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=300)
        self.session = session
        for key, tmpl in TEMPLATES.items():
            self.add_item(TemplateButton(key, tmpl["label"], session))

class TemplateButton(discord.ui.Button):
    def __init__(self, key, label, session):
        super().__init__(label=label, style=discord.ButtonStyle.primary)
        self.key = key
        self.session = session

    async def callback(self, interaction):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌ Ce setup ne vous appartient pas.", ephemeral=True)
            return
        self.session.template_key = self.key
        embed = discord.Embed(
            title="⚡ JARVIS — Étape 2/5 — Nom du serveur",
            description=f"✅ Template **{TEMPLATES[self.key]['label']}** sélectionné.\n\nNom actuel : **{self.session.guild.name}**\nSouhaitez-vous le modifier ?",
            color=JARVIS_COLOR
        )
        await interaction.response.edit_message(embed=embed, view=ServerNameView(self.session))

class ServerNameView(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=300)
        self.session = session

    @discord.ui.button(label="✏️ Modifier", style=discord.ButtonStyle.secondary)
    async def change(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌ Ce setup ne vous appartient pas.", ephemeral=True)
            return
        await interaction.response.send_modal(ServerNameModal(self.session, interaction.message))

    @discord.ui.button(label="✅ Garder le nom", style=discord.ButtonStyle.success)
    async def keep(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌ Ce setup ne vous appartient pas.", ephemeral=True)
            return
        await go_step3(interaction, self.session)

class ServerNameModal(discord.ui.Modal, title="Nom du serveur"):
    name = discord.ui.TextInput(label="Nouveau nom", max_length=100)
    def __init__(self, session, message):
        super().__init__()
        self.session = session
    async def on_submit(self, interaction):
        self.session.server_name = self.name.value
        await go_step3(interaction, self.session)

async def go_step3(interaction, session):
    embed = discord.Embed(
        title="⚡ JARVIS — Étape 3/5 — Message de bienvenue",
        description="Quel message afficher quand un nouveau membre rejoint votre serveur ?",
        color=JARVIS_COLOR
    )
    await interaction.response.edit_message(embed=embed, view=WelcomeView(session))

class WelcomeView(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=300)
        self.session = session

    @discord.ui.button(label="✏️ Personnaliser", style=discord.ButtonStyle.secondary)
    async def custom(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        await interaction.response.send_modal(WelcomeModal(self.session))

    @discord.ui.button(label="✅ Par défaut", style=discord.ButtonStyle.success)
    async def default(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        self.session.welcome_message = "⚡ Bienvenue sur **{server}**, {user} ! JARVIS vous souhaite la bienvenue."
        await go_step4(interaction, self.session)

    @discord.ui.button(label="⏭️ Passer", style=discord.ButtonStyle.danger)
    async def skip(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        await go_step4(interaction, self.session)

class WelcomeModal(discord.ui.Modal, title="Message de bienvenue"):
    message = discord.ui.TextInput(label="Message ({user} = membre, {server} = serveur)", style=discord.TextStyle.paragraph, max_length=500)
    def __init__(self, session):
        super().__init__()
        self.session = session
    async def on_submit(self, interaction):
        self.session.welcome_message = self.message.value
        await go_step4(interaction, self.session)

async def go_step4(interaction, session):
    tmpl = TEMPLATES[session.template_key]
    rules_preview = "\n".join([f"{i+1}. {r}" for i, r in enumerate(tmpl.get("rules", []))])
    embed = discord.Embed(
        title="⚡ JARVIS — Étape 4/5 — Règlement",
        description="Règlement généré automatiquement :",
        color=JARVIS_COLOR
    )
    if rules_preview:
        embed.add_field(name="📋 Proposition", value=rules_preview, inline=False)
    await interaction.response.edit_message(embed=embed, view=RulesView(session))

class RulesView(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=300)
        self.session = session

    @discord.ui.button(label="✏️ Personnaliser", style=discord.ButtonStyle.secondary)
    async def custom(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        await interaction.response.send_modal(RulesModal(self.session))

    @discord.ui.button(label="✅ Utiliser la proposition", style=discord.ButtonStyle.success)
    async def default(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        self.session.rules = TEMPLATES[self.session.template_key].get("rules", [])
        await go_confirm(interaction, self.session)

class RulesModal(discord.ui.Modal, title="Règlement du serveur"):
    rules_text = discord.ui.TextInput(label="Règles (une par ligne)", style=discord.TextStyle.paragraph, max_length=1000)
    def __init__(self, session):
        super().__init__()
        self.session = session
    async def on_submit(self, interaction):
        self.session.rules = [r.strip() for r in self.rules_text.value.split("\n") if r.strip()]
        await go_confirm(interaction, self.session)

async def go_confirm(interaction, session):
    tmpl = TEMPLATES[session.template_key]
    cats = tmpl.get("categories", [])
    ch_count = sum(len(c["channels"]) for c in cats)
    embed = discord.Embed(
        title="⚡ JARVIS — Étape 5/5 — Confirmation",
        description="Récapitulatif de la configuration :",
        color=JARVIS_COLOR
    )
    embed.add_field(name="🏷️ Nom", value=session.server_name, inline=True)
    embed.add_field(name="📐 Template", value=tmpl["label"], inline=True)
    embed.add_field(name="📁 Structure", value=f"{len(cats)} catégories, {ch_count} salons", inline=True)
    embed.add_field(name="🎭 Rôles", value=str(len(tmpl.get("roles", []))), inline=True)
    embed.add_field(name="👋 Bienvenue", value="✅ Configuré" if session.welcome_message else "❌ Désactivé", inline=True)
    embed.add_field(name="📋 Règlement", value=f"{len(session.rules)} règles" if session.rules else "Aucun", inline=True)
    embed.set_footer(text="⚠️ Cette action va modifier votre serveur Discord.")
    await interaction.response.edit_message(embed=embed, view=ConfirmView(session))

class ConfirmView(discord.ui.View):
    def __init__(self, session):
        super().__init__(timeout=300)
        self.session = session

    @discord.ui.button(label="🚀 Construire le serveur", style=discord.ButtonStyle.success)
    async def confirm(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        await interaction.response.defer()
        await build_server(interaction, self.session)

    @discord.ui.button(label="❌ Annuler", style=discord.ButtonStyle.danger)
    async def cancel(self, interaction, button):
        if interaction.user.id != self.session.user.id:
            await interaction.response.send_message("❌", ephemeral=True)
            return
        if interaction.guild.id in sessions:
            del sessions[interaction.guild.id]
        await interaction.response.edit_message(
            embed=jarvis_embed("Setup annulé", "Opération annulée. Relancez `/setup` quand vous le souhaitez."),
            view=None
        )

async def build_server(interaction, session):
    guild = session.guild
    tmpl = TEMPLATES[session.template_key]
    lines = []

    embed = discord.Embed(title="⚡ JARVIS — Construction en cours...", description="", color=JARVIS_COLOR)

    async def update(line):
        lines.append(line)
        embed.description = "\n".join(lines[-12:])
        await interaction.edit_original_response(embed=embed)

    try:
        if session.server_name != guild.name:
            await guild.edit(name=session.server_name)
            await update(f"✅ Serveur renommé → **{session.server_name}**")

        created_roles = {}
        for role_data in reversed(tmpl.get("roles", [])):
            role = await guild.create_role(
                name=role_data["name"],
                color=discord.Color(role_data["color"]),
                permissions=get_permissions(role_data["permissions"]),
                mentionable=True
            )
            created_roles[role_data["name"]] = role
            await asyncio.sleep(0.4)
        await update(f"✅ {len(created_roles)} rôles créés")

        rules_channel = None
        welcome_channel = None
        for cat_data in tmpl.get("categories", []):
            category = await guild.create_category(cat_data["name"])
            for ch_data in cat_data["channels"]:
                if ch_data["type"] == "text":
                    ch = await guild.create_text_channel(ch_data["name"], category=category)
                    if "règlement" in ch_data["name"] or "rules" in ch_data["name"]:
                        rules_channel = ch
                    if welcome_channel is None:
                        welcome_channel = ch
                else:
                    await guild.create_voice_channel(ch_data["name"], category=category)
                await asyncio.sleep(0.25)
            await update(f"✅ Catégorie **{cat_data['name']}** créée ({len(cat_data['channels'])} salons)")

        if session.rules and rules_channel:
            rules_embed = discord.Embed(title="📋 Règlement du serveur", color=0xE74C3C)
            rules_embed.description = "\n".join([f"**{i+1}.** {r}" for i, r in enumerate(session.rules)])
            rules_embed.set_footer(text="En rejoignant ce serveur, vous acceptez ces règles.")
            await rules_channel.send(embed=rules_embed)
            await update("✅ Règlement publié")

        if session.welcome_message and welcome_channel:
            preview = discord.Embed(
                title="👋 Message de bienvenue",
                description=session.welcome_message.replace("{server}", guild.name).replace("{user}", session.user.display_name),
                color=JARVIS_COLOR
            )
            await welcome_channel.send(embed=preview)
            await update("✅ Message de bienvenue configuré")

        del sessions[guild.id]

        final = discord.Embed(
            title="⚡ JARVIS — Mission accomplie.",
            description=(
                f"Votre serveur **{session.server_name}** est opérationnel.\n\n"
                f"✅ **{len(created_roles)}** rôles créés\n"
                f"✅ **{len(tmpl.get('categories', []))}** catégories configurées\n"
                f"✅ Règlement & bienvenue en place\n\n"
                "*Tous les systèmes sont en ligne. Bonne continuation.*"
            ),
            color=0x2ECC71
        )
        final.set_footer(text="JARVIS v1.0 • Setup terminé")
        await interaction.edit_original_response(embed=final)

    except discord.Forbidden:
        await interaction.edit_original_response(
            embed=jarvis_embed("Permissions insuffisantes", "❌ JARVIS n'a pas les droits nécessaires. Attribuez-lui le rôle **Administrateur**.", color=0xE74C3C)
        )
        if guild.id in sessions:
            del sessions[guild.id]
    except Exception as e:
        await interaction.edit_original_response(
            embed=jarvis_embed("Erreur système", f"❌ Une anomalie est survenue : `{e}`", color=0xE74C3C)
        )
        if guild.id in sessions:
            del sessions[guild.id]

# ═══════════════════════════════════════════
#  LANCEMENT
# ═══════════════════════════════════════════
bot.run(TOKEN)
