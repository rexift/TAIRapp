import discord
from discord import app_commands
from discord.ext import commands
import mcstatus, aiohttp

class Minecraft(commands.Cog, name="⛏️ Minecraft"):
    def __init__(self, bot):
        self.bot = bot

    async def _status(self, host):
        return await mcstatus.JavaServer.lookup(host).async_status()

    @app_commands.command(name="mcstatus", description="⛏️ Status server Minecraft")
    @app_commands.describe(host="Alamat server (default: play.hypixel.net)")
    async def mcstatus(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            e = discord.Embed(title=f"🎮 Status {host}", color=0x3CB371)
            e.add_field(name="🟢 Online", value=f"{st.players.online}/{st.players.max}")
            e.add_field(name="📦 Versi", value=st.version.name)
            e.add_field(name="📡 Latensi", value=f"{st.latency:.0f}ms")
            e.add_field(name="📝 MOTD", value=f"```{st.motd.to_plain()[:500]}```", inline=False)
            if st.icon: e.set_thumbnail(url=st.icon)
            await i.followup.send(embed=e)
        except Exception as ex:
            await i.followup.send(f"❌ Gagal: `{str(ex)[:150]}`")

    @app_commands.command(name="mcplayers", description="⛏️ Pemain online server MC")
    @app_commands.describe(host="Alamat server")
    async def mcplayers(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            names = "\n".join(f"• {p.name}" for p in (st.players.sample or [])[:30]) or "Sample disabled"
            await i.followup.send(f"👥 **{host}** ({st.players.online}/{st.players.max}):\n{names}")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mcskin", description="⛏️ Skin pemain MC")
    @app_commands.describe(username="Username Minecraft")
    async def mcskin(self, i: discord.Interaction, username: str):
        e = discord.Embed(title=f"🧑 {username}", color=0x3CB371)
        e.set_image(url=f"https://mc-heads.net/body/{username}/300")
        await i.response.send_message(embed=e)

    @app_commands.command(name="mchead", description="⛏️ Kepala pemain MC")
    async def mchead(self, i: discord.Interaction, username: str):
        e = discord.Embed(title=username, color=0x3CB371)
        e.set_image(url=f"https://mc-heads.net/head/{username}/200")
        await i.response.send_message(embed=e)

    @app_commands.command(name="mcavatar", description="⛏️ Avatar pemain MC")
    async def mcavatar(self, i: discord.Interaction, username: str):
        e = discord.Embed(title=username, color=0x3CB371)
        e.set_image(url=f"https://mc-heads.net/avatar/{username}/200")
        await i.response.send_message(embed=e)

    @app_commands.command(name="mcuuid", description="⛏️ UUID pemain MC")
    async def mcuuid(self, i: discord.Interaction, username: str):
        await i.response.defer()
        async with aiohttp.ClientSession() as s:
            async with s.get(f"https://api.mojang.com/users/profiles/minecraft/{username}") as r:
                if r.status != 200:
                    await i.followup.send(f"❌ `{username}` tidak ditemukan."); return
                d = await r.json()
                await i.followup.send(f"🆔 `{username}` → `{d['id']}`")

    @app_commands.command(name="mcprofile", description="⛏️ Profil lengkap pemain MC")
    async def mcprofile(self, i: discord.Interaction, username: str):
        await i.response.defer()
        async with aiohttp.ClientSession() as s:
            async with s.get(f"https://api.mojang.com/users/profiles/minecraft/{username}") as r:
                if r.status != 200:
                    await i.followup.send("❌ Tidak ditemukan."); return
                d = await r.json()
                e = discord.Embed(title=f"👤 Profil {username}", color=0x3CB371)
                e.add_field(name="UUID", value=f"`{d['id']}`", inline=False)
                e.set_image(url=f"https://mc-heads.net/body/{username}/300")
                await i.followup.send(embed=e)

    @app_commands.command(name="mcmotd", description="⛏️ MOTD server MC")
    async def mcmotd(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            await i.followup.send(f"```{st.motd.to_plain()[:1800]}```")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mcversion", description="⛏️ Versi server MC")
    async def mcversion(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            await i.followup.send(f"📦 `{st.version.name}` (protocol {st.version.protocol})")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mcicon", description="⛏️ Icon server MC")
    async def mcicon(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            if st.icon:
                e = discord.Embed(title=f"Icon {host}", color=0x3CB371)
                e.set_image(url=st.icon)
                await i.followup.send(embed=e)
            else:
                await i.followup.send("❌ Server tidak punya icon.")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mclatency", description="⛏️ Latensi server MC")
    async def mclatency(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            await i.followup.send(f"📡 {host}: **{st.latency:.0f} ms**")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mccount", description="⛏️ Jumlah pemain server MC")
    async def mccount(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await i.response.defer()
        try:
            st = await self._status(host)
            await i.followup.send(f"👥 {host}: **{st.players.online}/{st.players.max}**")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mcbedrock", description="⛏️ Status server Minecraft Bedrock")
    async def mcbedrock(self, i: discord.Interaction, host: str = "play.cubecraft.net"):
        await i.response.defer()
        try:
            st = await mcstatus.BedrockServer.lookup(host).async_status()
            await i.followup.send(f"🟢 Bedrock {host}: {st.players.online}/{st.players.max} | {st.version.name}")
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mcserverlist", description="⛏️ Daftar server MC populer")
    async def mcserverlist(self, i: discord.Interaction):
        e = discord.Embed(title="🌐 Server Minecraft Populer", color=0x3CB371)
        e.add_field(name="Hypixel", value="`play.hypixel.net`", inline=True)
        e.add_field(name="CubeCraft", value="`play.cubecraft.net`", inline=True)
        e.add_field(name="Mineplex", value="`play.mineplex.com`", inline=True)
        e.add_field(name="Gamster", value="`mc.gamster.org`", inline=True)
        e.add_field(name="GommeHD", value="`gommehd.net`", inline=True)
        e.add_field(name="Purple Prison", value="`play.purpleprison.net`", inline=True)
        await i.response.send_message(embed=e)

    @app_commands.command(name="mcbody", description="⛏️ Render body pemain MC")
    async def mcbody(self, i: discord.Interaction, username: str):
        e = discord.Embed(title=username, color=0x3CB371)
        e.set_image(url=f"https://mc-heads.net/body/{username}/300")
        await i.response.send_message(embed=e)

    @app_commands.command(name="mcrender", description="⛏️ Render skin 3D besar")
    async def mcrender(self, i: discord.Interaction, username: str):
        e = discord.Embed(title=username, color=0x3CB371)
        e.set_image(url=f"https://mc-heads.net/body/{username}/500")
        await i.response.send_message(embed=e)

    @app_commands.command(name="mcserverinfo", description="⛏️ Info lengkap server MC")
    async def mcserverinfo(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await self.mcstatus.callback(self, i, host)

    @app_commands.command(name="mcping", description="⛏️ Ping cepat server MC")
    async def mcping(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await self.mclatency.callback(self, i, host)

    @app_commands.command(name="mchost", description="⛏️ Info host server MC")
    async def mchost(self, i: discord.Interaction, host: str = "play.hypixel.net"):
        await self.mcstatus.callback(self, i, host)

    @app_commands.command(name="mcsearch", description="⛏️ Cari server MC")
    async def mcsearch(self, i: discord.Interaction, query: str = "hypixel"):
        await i.response.send_message(
            f"🔍 Cari server `{query}`: https://minecraft-server-list.com/search/?q={query}")

async def setup(bot):
    await bot.add_cog(Minecraft(bot))