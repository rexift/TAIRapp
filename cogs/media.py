import discord
from discord import app_commands
from discord.ext import commands
import yt_dlp, os, uuid, asyncio, shutil
from config import DOWNLOAD_DIR, MAX_FILE_SIZE

FFMPEG_OK = shutil.which("ffmpeg") is not None

class Media(commands.Cog, name="📥 Media"):
    def __init__(self, bot):
        self.bot = bot

    async def _download(self, i, url, fmt="best[filesize<20M]/best", audio=False):
        if audio and not FFMPEG_OK:
            await i.followup.send("❌ ffmpeg tidak terinstal di server."); return
        if not url.startswith(("http://", "https://")):
            await i.followup.send("❌ URL tidak valid."); return
        uid = uuid.uuid4().hex[:8]
        outtmpl = os.path.join(DOWNLOAD_DIR, f"{uid}_%(title).80s.%(ext)s")
        opts = {"outtmpl": outtmpl, "format": fmt, "quiet": True, "no_warnings": True,
                "noplaylist": True, "retries": 2, "socket_timeout": 20, "restrictfilenames": True}
        if audio:
            opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                       "preferredcodec": "mp3", "preferredquality": "192"}]
        fp = None
        try:
            def _run():
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    return info, ydl.prepare_filename(info)
            info, fp = await asyncio.to_thread(_run)
            if audio: fp = os.path.splitext(fp)[0] + ".mp3"
            if not os.path.exists(fp):
                base = os.path.splitext(fp)[0]
                for ext in (".mp4", ".webm", ".mkv", ".mp3", ".m4a"):
                    if os.path.exists(base + ext): fp = base + ext; break
            if not os.path.exists(fp):
                await i.followup.send("❌ File tidak ditemukan."); return
            if os.path.getsize(fp) > MAX_FILE_SIZE:
                await i.followup.send("❌ File >25MB."); return
            await i.followup.send(content=f"✅ **{(info.get('title') or 'media')[:100]}**",
                                   file=discord.File(fp))
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:200]}`")
        finally:
            if fp and os.path.exists(fp):
                try: os.remove(fp)
                except: pass

    @app_commands.command(name="dl", description="📥 Download media dari link (auto detect)")
    async def dl(self, i: discord.Interaction, url: str):
        await i.response.defer()
        await self._download(i, url)

    @app_commands.command(name="yt", description="📥 Download dari YouTube")
    async def yt(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

    @app_commands.command(name="tt", description="📥 Download dari TikTok")
    async def tt(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

    @app_commands.command(name="ig", description="📥 Download dari Instagram")
    async def ig(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

    @app_commands.command(name="tw", description="📥 Download dari Twitter/X")
    async def tw(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

    @app_commands.command(name="fb", description="📥 Download dari Facebook")
    async def fb(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

    @app_commands.command(name="mp3", description="📥 Download audio MP3")
    async def mp3(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url, "bestaudio/best", True)

    @app_commands.command(name="mp4", description="📥 Download video MP4 (max 720p)")
    async def mp4(self, i: discord.Interaction, url: str):
        await i.response.defer()
        await self._download(i, url, "best[height<=720][filesize<20M]/best[height<=720]")

    @app_commands.command(name="sc", description="📥 Download audio SoundCloud")
    async def sc(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url, "bestaudio/best", True)

    @app_commands.command(name="twitch", description="📥 Download clip Twitch")
    async def twitch(self, i: discord.Interaction, url: str):
        await i.response.defer(); await self._download(i, url)

async def setup(bot):
    await bot.add_cog(Media(bot))