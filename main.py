import discord
from discord.ext import commands
import os, json, time
from config import TOKEN, DATA_DIR, COLOR_PINK, COLOR_GREEN

WELCOME_FILE = os.path.join(DATA_DIR, "welcome.json")
LEAVE_FILE = os.path.join(DATA_DIR, "leave.json")
AUTOROLE_FILE = os.path.join(DATA_DIR, "autorole.json")

def load(path):
    if not os.path.exists(path): return {}
    with open(path, "r", encoding="utf-8") as f: return json.load(f)

def save(path, data):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)


class Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix="!", intents=intents)
        self.launch_time = time.time()

    async def setup_hook(self):
        for cog in ["minecraft", "meme", "tools", "ai", "media", "user"]:
            try:
                await self.load_extension(f"cogs.{cog}")
                print(f"✅ Loaded {cog}")
            except Exception as e:
                print(f"❌ Gagal load {cog}: {e}")

        # Sync slash command global
        try:
            synced = await self.tree.sync()
            print(f"✅ {len(synced)} slash command tersinkron.")
        except Exception as e:
            print(f"❌ Gagal sync: {e}")

    async def on_ready(self):
        print(f"🟢 Online: {self.user}")
        await self.change_presence(activity=discord.Game(name="/help | 99 Command"))

    async def on_member_join(self, member):
        roles = load(AUTOROLE_FILE)
        if str(member.guild.id) in roles:
            role = member.guild.get_role(roles[str(member.guild.id)])
            if role:
                try: await member.add_roles(role, reason="Autorole")
                except: pass
        cfg = load(WELCOME_FILE)
        if str(member.guild.id) in cfg:
            ch = member.guild.get_channel(cfg[str(member.guild.id)]["channel"])
            if ch:
                embed = discord.Embed(
                    title="✨ Selamat Datang!",
                    description=f"Halo {member.mention}, selamat datang di **{member.guild.name}**! 🎉",
                    color=COLOR_GREEN, timestamp=discord.utils.utcnow())
                embed.set_author(name=member.name, icon_url=member.display_avatar.url)
                embed.set_thumbnail(url=member.display_avatar.url)
                embed.add_field(name="👤 Pengguna", value=member.mention, inline=True)
                embed.add_field(name="📊 Member ke-", value=f"{member.guild.member_count}", inline=True)
                embed.add_field(name="📅 Akun Dibuat", value=discord.utils.format_dt(member.created_at, "R"), inline=True)
                embed.set_footer(text=f"ID: {member.id}", icon_url=member.display_avatar.url)
                await ch.send(content=member.mention, embed=embed)

    async def on_member_remove(self, member):
        cfg = load(LEAVE_FILE)
        if str(member.guild.id) in cfg:
            ch = member.guild.get_channel(cfg[str(member.guild.id)]["channel"])
            if ch:
                embed = discord.Embed(
                    title="👋 Sampai Jumpa!",
                    description=f"**{member.name}** telah meninggalkan server.",
                    color=0xE74C3C, timestamp=discord.utils.utcnow())
                embed.set_thumbnail(url=member.display_avatar.url)
                embed.add_field(name="👤 Pengguna", value=f"{member.name}\n`{member.id}`", inline=True)
                embed.add_field(name="📊 Sisa Member", value=f"{member.guild.member_count}", inline=True)
                embed.set_footer(text=f"ID: {member.id}")
                await ch.send(embed=embed)

    async def on_member_update(self, before, after):
        if before.premium_since is None and after.premium_since is not None:
            cfg = load(WELCOME_FILE)
            ch = None
            if str(after.guild.id) in cfg:
                ch = after.guild.get_channel(cfg[str(after.guild.id)]["channel"])
            if not ch and after.guild.system_channel:
                ch = after.guild.system_channel
            if ch:
                embed = discord.Embed(
                    title="💎 BOOST BARU!",
                    description=f"{after.mention} baru saja melakukan boost server! 💖\nTerima kasih banyak!",
                    color=COLOR_PINK, timestamp=discord.utils.utcnow())
                embed.set_thumbnail(url=after.display_avatar.url)
                embed.add_field(name="🚀 Total Boost", value=after.guild.premium_subscription_count, inline=True)
                embed.add_field(name="⭐ Tier Server", value=f"Level {after.guild.premium_tier}", inline=True)
                embed.set_footer(text="Terima kasih sudah support server!")
                await ch.send(content=after.mention, embed=embed)


if __name__ == "__main__":
    if not TOKEN:
        print("❌ DISCORD_TOKEN belum diisi di .env")
    else:
        Bot().run(TOKEN)