import discord
from discord import app_commands
from discord.ext import commands
import asyncio
from config import GEMINI_KEY, MODEL_AI, COLOR_INFO
from google import genai
from google.genai import types

client = genai.Client(api_key=GEMINI_KEY) if GEMINI_KEY else None

SYSTEM = ("Kamu adalah asisten AI ramah di Discord. Jawab singkat, jelas, "
          "dalam bahasa Indonesia. Gunakan emoji jika perlu.")

class AI(commands.Cog, name="🤖 AI"):
    def __init__(self, bot):
        self.bot = bot
        self.chats = {}

    def _ask(self, prompt):
        r = client.models.generate_content(
            model=MODEL_AI, contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM, temperature=0.7, max_output_tokens=2048))
        return r.text or "Maaf, saya tidak bisa menjawab."

    @app_commands.command(name="ai", description="🤖 Tanya AI Gemini")
    @app_commands.describe(pertanyaan="Pertanyaan untuk AI")
    async def ai(self, i: discord.Interaction, pertanyaan: str):
        if not client:
            await i.response.send_message("❌ GEMINI_API_KEY belum di-set.", ephemeral=True); return
        await i.response.defer()
        try:
            jawaban = await asyncio.to_thread(self._ask, pertanyaan)
            if len(jawaban) > 1990:
                jawaban = jawaban[:1990] + "..."
            await i.followup.send(jawaban)
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:200]}`")

    @app_commands.command(name="aichat", description="🤖 Chat AI berlanjut (ingat konteks)")
    async def aichat(self, i: discord.Interaction, pesan: str):
        if not client:
            await i.response.send_message("❌ GEMINI_API_KEY belum di-set.", ephemeral=True); return
        await i.response.defer()
        try:
            uid = i.user.id
            if uid not in self.chats:
                self.chats[uid] = client.chats.create(
                    model=MODEL_AI,
                    config=types.GenerateContentConfig(system_instruction=SYSTEM))
            r = await asyncio.to_thread(self.chats[uid].send_message, pesan)
            jawaban = r.text or "-"
            if len(jawaban) > 1990:
                jawaban = jawaban[:1990] + "..."
            await i.followup.send(jawaban)
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:200]}`")

    @app_commands.command(name="aireset", description="🤖 Reset sesi chat AI kamu")
    async def aireset(self, i: discord.Interaction):
        self.chats.pop(i.user.id, None)
        await i.response.send_message("🔄 Sesi chat AI di-reset.", ephemeral=True)

    @app_commands.command(name="aiimage", description="🤖 Generate gambar dari prompt")
    async def aiimage(self, i: discord.Interaction, prompt: str):
        if not client:
            await i.response.send_message("❌ GEMINI_API_KEY belum di-set.", ephemeral=True); return
        await i.response.defer()
        try:
            def _gen():
                return client.models.generate_images(
                    model="imagen-3.0-generate-001", prompt=prompt,
                    config=types.GenerateImagesConfig(number_of_images=1))
            r = await asyncio.to_thread(_gen)
            if not r.generated_images:
                await i.followup.send("❌ Tidak ada gambar."); return
            import io
            img = r.generated_images[0].image.image_bytes
            buf = io.BytesIO(img); buf.seek(0)
            e = discord.Embed(title="🎨 Hasil AI", description=prompt, color=COLOR_INFO)
            e.set_image(url="attachment://ai.png")
            await i.followup.send(embed=e, file=discord.File(buf, "ai.png"))
        except Exception as ex:
            await i.followup.send(f"❌ `{str(ex)[:200]}`\n*Model gambar mungkin tidak tersedia untuk API key ini.*")

async def setup(bot):
    await bot.add_cog(AI(bot))