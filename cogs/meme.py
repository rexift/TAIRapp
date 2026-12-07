import discord
from discord import app_commands
from discord.ext import commands
import aiohttp, random

class Meme(commands.Cog, name="😂 Meme"):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="meme", description="😂 Meme acak dari Reddit")
    async def meme(self, i: discord.Interaction):
        await i.response.defer()
        async with aiohttp.ClientSession() as s:
            async with s.get("https://meme-api.com/gimme") as r:
                if r.status != 200:
                    await i.followup.send("❌ Gagal ambil meme."); return
                d = await r.json()
                e = discord.Embed(title=d["title"], color=0xF1C40F)
                e.set_image(url=d["url"])
                e.set_footer(text=f"👍 {d.get('ups', 0)} | r/{d.get('subreddit', '')}")
                await i.followup.send(embed=e)

    @app_commands.command(name="cat", description="😂 Foto kucing acak")
    async def cat(self, i: discord.Interaction):
        await i.response.defer()
        async with aiohttp.ClientSession() as s:
            async with s.get("https://api.thecatapi.com/v1/images/search") as r:
                d = await r.json()
                e = discord.Embed(title="🐱 Kucing", color=0xF1C40F)
                e.set_image(url=d[0]["url"])
                await i.followup.send(embed=e)

    @app_commands.command(name="dog", description="😂 Foto anjing acak")
    async def dog(self, i: discord.Interaction):
        await i.response.defer()
        async with aiohttp.ClientSession() as s:
            async with s.get("https://dog.ceo/api/breeds/image/random") as r:
                d = await r.json()
                e = discord.Embed(title="🐶 Anjing", color=0xF1C40F)
                e.set_image(url=d["message"])
                await i.followup.send(embed=e)

    @app_commands.command(name="quote", description="😂 Kutipan inspiratif")
    async def quote(self, i: discord.Interaction):
        quotes = [
            "Jangan menyerah, diamond ada di bawah.",
            "Setiap blok adalah awal cerita.",
            "Creeper pun bisa jadi teman.",
            "Bersabar, Nether butuh waktu.",
            "Kesuksesan dimulai dari satu langkah kecil.",
            "Jatuh bukan gagal, bangkit itu pilihan.",
            "Waktu terbaik untuk mulai adalah sekarang.",
            "Mimpi besar butuh aksi nyata.",
        ]
        await i.response.send_message(f"💬 *{random.choice(quotes)}*")

    @app_commands.command(name="joke", description="😂 Lelucon random")
    async def joke(self, i: discord.Interaction):
        jokes = [
            "Kenapa Minecraft? Karena blok. 🧱",
            "Creeper datang: sssss... BOOM! 💥",
            "Steve tidak pernah tidur. Ia hanya menunggu. 🛏️",
            "Why did chicken cross road? To find diamonds. 💎",
            "Kenapa Enderman takut air? Karena dia takut basah. 💧",
            "Diamond itu keras, tapi hatimu lebih keras. 💔",
            "Piglin: 'Emas!' Steve: 'Itu bukan emas, itu nugget.' 🐷",
        ]
        await i.response.send_message(f"😂 {random.choice(jokes)}")

async def setup(bot):
    await bot.add_cog(Meme(bot))