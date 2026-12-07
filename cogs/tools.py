import discord
from discord import app_commands
from discord.ext import commands
import os, json, time, io
from config import DATA_DIR, COLOR_INFO, COLOR_ERROR

WELCOME_FILE = os.path.join(DATA_DIR, "welcome.json")
LEAVE_FILE = os.path.join(DATA_DIR, "leave.json")
AUTOROLE_FILE = os.path.join(DATA_DIR, "autorole.json")
WARNS_FILE = os.path.join(DATA_DIR, "warns.json")
LOG_FILE = os.path.join(DATA_DIR, "log.json")

def load(path):
    if not os.path.exists(path): return {}
    with open(path, "r", encoding="utf-8") as f: return json.load(f)

def save(path, data):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)

class Tools(commands.Cog, name="🛠️ Tools Server"):
    def __init__(self, bot):
        self.bot = bot

    # ===== UTILITY =====
    @app_commands.command(name="ping", description="🛠️ Cek latensi bot")
    async def ping(self, i: discord.Interaction):
        await i.response.send_message(f"🏓 Pong! `{round(self.bot.latency*1000)}ms`")

    @app_commands.command(name="uptime", description="🛠️ Uptime bot")
    async def uptime(self, i: discord.Interaction):
        s = int(time.time() - self.bot.launch_time)
        await i.response.send_message(f"⏱️ `{s//86400}h {s%86400//3600}j {s%3600//60}m {s%60}s`")

    @app_commands.command(name="serverinfo", description="🛠️ Info server ini")
    async def serverinfo(self, i: discord.Interaction):
        g = i.guild
        e = discord.Embed(title=f"📊 {g.name}", color=COLOR_INFO, timestamp=discord.utils.utcnow())
        if g.icon: e.set_thumbnail(url=g.icon.url)
        e.add_field(name="👑 Owner", value=g.owner.mention if g.owner else "-")
        e.add_field(name="👥 Member", value=g.member_count)
        e.add_field(name="📁 Channel", value=len(g.channels))
        e.add_field(name="🎭 Role", value=len(g.roles))
        e.add_field(name="💎 Boost", value=f"Tier {g.premium_tier} ({g.premium_subscription_count})")
        e.add_field(name="📅 Dibuat", value=discord.utils.format_dt(g.created_at, "R"))
        await i.response.send_message(embed=e)

    @app_commands.command(name="botinfo", description="🛠️ Info bot")
    async def botinfo(self, i: discord.Interaction):
        e = discord.Embed(title="🤖 Bot Info", color=COLOR_INFO)
        e.add_field(name="Nama", value=self.bot.user.name)
        e.add_field(name="Server", value=len(self.bot.guilds))
        e.add_field(name="User", value=sum(g.member_count for g in self.bot.guilds))
        e.add_field(name="Latensi", value=f"{round(self.bot.latency*1000)}ms")
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        await i.response.send_message(embed=e)

    @app_commands.command(name="stats", description="🛠️ Statistik bot")
    async def stats(self, i: discord.Interaction):
        await i.response.send_message(
            f"📈 Server: **{len(self.bot.guilds)}** | User: **{sum(g.member_count for g in self.bot.guilds)}**")

    @app_commands.command(name="invite", description="🛠️ Link invite bot")
    async def invite(self, i: discord.Interaction):
        url = f"https://discord.com/oauth2/authorize?client_id={self.bot.user.id}&scope=bot+applications.commands&permissions=8"
        await i.response.send_message(f"🔗 [Klik untuk invite bot]({url})")

    @app_commands.command(name="help", description="🛠️ Bantuan daftar command")
    @app_commands.describe(kategori="minecraft / meme / tools / ai / media / user")
    async def help_cmd(self, i: discord.Interaction, kategori: str = None):
        if kategori:
            kategori = kategori.lower()
            mapping = {"minecraft": "Minecraft", "meme": "Meme", "tools": "Tools Server",
                       "ai": "AI", "media": "Media", "user": "User"}
            if kategori in mapping:
                cog = self.bot.get_cog(mapping[kategori])
                if cog:
                    cmds = [f"`/{c.name}` — {c.description}" for c in cog.get_app_commands()]
                    e = discord.Embed(title=f"📖 {mapping[kategori]}", description="\n".join(cmds), color=COLOR_INFO)
                    await i.response.send_message(embed=e, ephemeral=True)
                    return
            await i.response.send_message("❌ Kategori tidak ditemukan.", ephemeral=True)
            return
        e = discord.Embed(title="📖 Daftar Command (99)", color=COLOR_INFO,
                          description="Ketik `/help <kategori>` untuk detail")
        e.add_field(name="⛏️ Minecraft (20)", value="`/help minecraft`", inline=True)
        e.add_field(name="😂 Meme (5)", value="`/help meme`", inline=True)
        e.add_field(name="🛠️ Tools Server (50)", value="`/help tools`", inline=True)
        e.add_field(name="🤖 AI (4)", value="`/help ai`", inline=True)
        e.add_field(name="📥 Media (10)", value="`/help media`", inline=True)
        e.add_field(name="👤 User (10)", value="`/help user`", inline=True)
        e.set_footer(text="Bot by 99 Command Indonesia")
        await i.response.send_message(embed=e, ephemeral=True)

    @app_commands.command(name="say", description="🛠️ Bot kirim pesan")
    @app_commands.default_permissions(manage_messages=True)
    async def say(self, i: discord.Interaction, pesan: str):
        await i.response.send_message(pesan)

    @app_commands.command(name="embed", description="🛠️ Bot kirim embed")
    @app_commands.default_permissions(manage_messages=True)
    async def embed_cmd(self, i: discord.Interaction, judul: str, isi: str):
        e = discord.Embed(title=judul, description=isi, color=COLOR_INFO)
        await i.response.send_message(embed=e)

    @app_commands.command(name="poll", description="🛠️ Buat polling")
    @app_commands.describe(pertanyaan="Pertanyaan poll", opsi="Pisahkan dengan | (contoh: A|B|C)")
    async def poll(self, i: discord.Interaction, pertanyaan: str, opsi: str = None):
        e = discord.Embed(title="📊 Polling", description=pertanyaan, color=COLOR_INFO)
        if opsi:
            opts = [o.strip() for o in opsi.split("|")]
            for idx, o in enumerate(opts[:10]):
                e.add_field(name=f"Opsi {idx+1}", value=o, inline=True)
        await i.response.send_message(embed=e)
        m = await i.original_response()
        if opsi:
            for emoji in ["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣","7️⃣","8️⃣","9️⃣","🔟"][:len(opts)]:
                await m.add_reaction(emoji)
        else:
            await m.add_reaction("👍"); await m.add_reaction("👎")

    @app_commands.command(name="announce", description="🛠️ Kirim pengumuman")
    @app_commands.default_permissions(manage_guild=True)
    async def announce(self, i: discord.Interaction, channel: discord.TextChannel, pesan: str):
        e = discord.Embed(title="📢 Pengumuman", description=pesan, color=0xF1C40F,
                          timestamp=discord.utils.utcnow())
        e.set_footer(text=f"Oleh {i.user.name}", icon_url=i.user.display_avatar.url)
        await channel.send(embed=e)
        await i.response.send_message("✅ Terkirim.", ephemeral=True)

    # ===== MODERASI =====
    @app_commands.command(name="warn", description="🛠️ Beri peringatan ke member")
    @app_commands.default_permissions(manage_messages=True)
    async def warn(self, i: discord.Interaction, user: discord.Member, alasan: str):
        d = load(WARNS_FILE)
        d.setdefault(str(user.id), []).append({"reason": alasan, "mod": i.user.name, "time": time.time()})
        save(WARNS_FILE, d)
        e = discord.Embed(title="⚠️ Peringatan", description=f"{user.mention} telah diperingatkan", color=0xF1C40F)
        e.add_field(name="Alasan", value=alasan)
        e.add_field(name="Moderator", value=i.user.mention)
        e.add_field(name="Total", value=len(d[str(user.id)]))
        await i.response.send_message(embed=e)

    @app_commands.command(name="warns", description="🛠️ Lihat warns user")
    async def warns(self, i: discord.Interaction, user: discord.Member):
        d = load(WARNS_FILE); w = d.get(str(user.id), [])
        if not w:
            await i.response.send_message(f"✅ {user.display_name} tidak punya warn."); return
        txt = "\n".join(f"`{n+1}.` {x['reason']} — oleh {x['mod']}" for n, x in enumerate(w))
        await i.response.send_message(f"⚠️ **Warn {user.display_name}:**\n{txt}")

    @app_commands.command(name="clearwarns", description="🛠️ Hapus semua warns user")
    @app_commands.default_permissions(administrator=True)
    async def clearwarns(self, i: discord.Interaction, user: discord.Member):
        d = load(WARNS_FILE); d.pop(str(user.id), None); save(WARNS_FILE, d)
        await i.response.send_message(f"✅ Warn {user.mention} dihapus.")

    @app_commands.command(name="clear", description="🛠️ Hapus pesan (1-100)")
    @app_commands.default_permissions(manage_messages=True)
    async def clear(self, i: discord.Interaction, jumlah: int):
        if jumlah < 1 or jumlah > 100:
            await i.response.send_message("❌ 1-100 pesan.", ephemeral=True); return
        await i.channel.purge(limit=jumlah)
        await i.response.send_message(f"🧹 {jumlah} pesan dihapus.", ephemeral=True)

    @app_commands.command(name="kick", description="🛠️ Kick member")
    @app_commands.default_permissions(kick_members=True)
    async def kick(self, i: discord.Interaction, user: discord.Member, alasan: str = "Tidak ada alasan"):
        await user.kick(reason=alasan)
        await i.response.send_message(f"👢 {user.name} dikeluarkan.\n📝 {alasan}")

    @app_commands.command(name="ban", description="🛠️ Ban member")
    @app_commands.default_permissions(ban_members=True)
    async def ban(self, i: discord.Interaction, user: discord.Member, alasan: str = "Tidak ada alasan"):
        await user.ban(reason=alasan)
        e = discord.Embed(title="🔨 Banned", description=f"{user.mention} telah di-ban", color=COLOR_ERROR)
        e.add_field(name="Alasan", value=alasan)
        e.add_field(name="Moderator", value=i.user.mention)
        await i.response.send_message(embed=e)

    @app_commands.command(name="unban", description="🛠️ Unban user via ID")
    @app_commands.default_permissions(ban_members=True)
    async def unban(self, i: discord.Interaction, user_id: str, alasan: str = "-"):
        try:
            u = await self.bot.fetch_user(int(user_id))
            await i.guild.unban(u, reason=alasan)
            await i.response.send_message(f"✅ {u} di-unban.")
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="mute", description="🛠️ Timeout member")
    @app_commands.default_permissions(moderate_members=True)
    async def mute(self, i: discord.Interaction, user: discord.Member, menit: int, alasan: str = "-"):
        import datetime
        await user.timeout(datetime.timedelta(minutes=menit), reason=alasan)
        await i.response.send_message(f"🔇 {user.mention} di-mute {menit}m.\n📝 {alasan}")

    @app_commands.command(name="unmute", description="🛠️ Hapus timeout")
    @app_commands.default_permissions(moderate_members=True)
    async def unmute(self, i: discord.Interaction, user: discord.Member):
        await user.timeout(None)
        await i.response.send_message(f"🔊 {user.mention} bebas mute.")

    @app_commands.command(name="slowmode", description="🛠️ Set slowmode channel")
    @app_commands.default_permissions(manage_channels=True)
    async def slowmode(self, i: discord.Interaction, detik: int):
        await i.channel.edit(slowmode_delay=detik)
        await i.response.send_message(f"🐌 Slowmode: {detik}s")

    # ===== CHANNEL =====
    @app_commands.command(name="lock", description="🛠️ Lock channel")
    @app_commands.default_permissions(manage_channels=True)
    async def lock(self, i: discord.Interaction):
        await i.channel.set_permissions(i.guild.default_role, send_messages=False)
        await i.response.send_message("🔒 Channel dikunci.")

    @app_commands.command(name="unlock", description="🛠️ Unlock channel")
    @app_commands.default_permissions(manage_channels=True)
    async def unlock(self, i: discord.Interaction):
        await i.channel.set_permissions(i.guild.default_role, send_messages=True)
        await i.response.send_message("🔓 Channel dibuka.")

    @app_commands.command(name="hide", description="🛠️ Sembunyikan channel")
    @app_commands.default_permissions(manage_channels=True)
    async def hide(self, i: discord.Interaction):
        await i.channel.set_permissions(i.guild.default_role, view_channel=False)
        await i.response.send_message("👁️ Channel disembunyikan.")

    @app_commands.command(name="unhide", description="🛠️ Tampilkan channel")
    @app_commands.default_permissions(manage_channels=True)
    async def unhide(self, i: discord.Interaction):
        await i.channel.set_permissions(i.guild.default_role, view_channel=True)
        await i.response.send_message("👁️ Channel ditampilkan.")

    @app_commands.command(name="nuke", description="🛠️ Nuke channel (clone + delete)")
    @app_commands.default_permissions(administrator=True)
    async def nuke(self, i: discord.Interaction):
        await i.response.send_message("💥 Nuke channel...")
        new = await i.channel.clone(reason="Nuke")
        await i.channel.delete()
        await new.send("💥 Channel telah di-nuke!")

    @app_commands.command(name="lockall", description="🛠️ Lock semua channel")
    @app_commands.default_permissions(administrator=True)
    async def lockall(self, i: discord.Interaction):
        for ch in i.guild.text_channels:
            try: await ch.set_permissions(i.guild.default_role, send_messages=False)
            except: pass
        await i.response.send_message("🔒 Semua channel dikunci.")

    @app_commands.command(name="unlockall", description="🛠️ Unlock semua channel")
    @app_commands.default_permissions(administrator=True)
    async def unlockall(self, i: discord.Interaction):
        for ch in i.guild.text_channels:
            try: await ch.set_permissions(i.guild.default_role, send_messages=True)
            except: pass
        await i.response.send_message("🔓 Semua channel dibuka.")

    @app_commands.command(name="purge", description="🛠️ Hapus pesan user")
    @app_commands.default_permissions(manage_messages=True)
    async def purge(self, i: discord.Interaction, user: discord.Member, jumlah: int = 50):
        await i.response.defer(ephemeral=True)
        deleted = 0
        async for m in i.channel.history(limit=200):
            if m.author.id == user.id and deleted < jumlah:
                try: await m.delete(); deleted += 1
                except: pass
        await i.followup.send(f"🧹 {deleted} pesan {user.mention} dihapus.", ephemeral=True)

    @app_commands.command(name="pin", description="🛠️ Pin pesan via ID")
    @app_commands.default_permissions(manage_messages=True)
    async def pin(self, i: discord.Interaction, message_id: str):
        try:
            m = await i.channel.fetch_message(int(message_id))
            await m.pin()
            await i.response.send_message("📌 Pesan di-pin.", ephemeral=True)
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="unpin", description="🛠️ Unpin pesan via ID")
    @app_commands.default_permissions(manage_messages=True)
    async def unpin(self, i: discord.Interaction, message_id: str):
        try:
            m = await i.channel.fetch_message(int(message_id))
            await m.unpin()
            await i.response.send_message("📌 Pesan di-unpin.", ephemeral=True)
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="archive", description="🛠️ Arsipkan channel")
    @app_commands.default_permissions(manage_channels=True)
    async def archive(self, i: discord.Interaction):
        await i.channel.set_permissions(i.guild.default_role, send_messages=False)
        await i.channel.edit(name=f"📦-{i.channel.name}")
        await i.response.send_message("📦 Channel diarsipkan.")

    # ===== WELCOME / LEAVE =====
    @app_commands.command(name="setwelcome", description="🛠️ Set channel welcome")
    @app_commands.default_permissions(administrator=True)
    async def setwelcome(self, i: discord.Interaction, channel: discord.TextChannel):
        d = load(WELCOME_FILE); d[str(i.guild.id)] = {"channel": channel.id}; save(WELCOME_FILE, d)
        await i.response.send_message(f"✅ Welcome channel: {channel.mention}")

    @app_commands.command(name="setleave", description="🛠️ Set channel leave")
    @app_commands.default_permissions(administrator=True)
    async def setleave(self, i: discord.Interaction, channel: discord.TextChannel):
        d = load(LEAVE_FILE); d[str(i.guild.id)] = {"channel": channel.id}; save(LEAVE_FILE, d)
        await i.response.send_message(f"✅ Leave channel: {channel.mention}")

    @app_commands.command(name="testwelcome", description="🛠️ Test pesan welcome")
    @app_commands.default_permissions(administrator=True)
    async def testwelcome(self, i: discord.Interaction):
        await i.response.defer(ephemeral=True)
        await self.bot.on_member_join(i.user)
        await i.followup.send("✅ Test welcome dikirim.", ephemeral=True)

    @app_commands.command(name="testleave", description="🛠️ Test pesan leave")
    @app_commands.default_permissions(administrator=True)
    async def testleave(self, i: discord.Interaction):
        await i.response.defer(ephemeral=True)
        await self.bot.on_member_remove(i.user)
        await i.followup.send("✅ Test leave dikirim.", ephemeral=True)

    @app_commands.command(name="autorole", description="🛠️ Set role otomatis saat join")
    @app_commands.default_permissions(administrator=True)
    async def autorole(self, i: discord.Interaction, role: discord.Role):
        d = load(AUTOROLE_FILE); d[str(i.guild.id)] = role.id; save(AUTOROLE_FILE, d)
        await i.response.send_message(f"✅ Autorole: {role.mention}")

    @app_commands.command(name="setlog", description="🛠️ Set channel log")
    @app_commands.default_permissions(administrator=True)
    async def setlog(self, i: discord.Interaction, channel: discord.TextChannel):
        d = load(LOG_FILE); d[str(i.guild.id)] = channel.id; save(LOG_FILE, d)
        await i.response.send_message(f"✅ Log channel: {channel.mention}")

    # ===== MEMBER / ROLE =====
    @app_commands.command(name="roleadd", description="🛠️ Beri role ke user")
    @app_commands.default_permissions(manage_roles=True)
    async def roleadd(self, i: discord.Interaction, user: discord.Member, role: discord.Role):
        try:
            await user.add_roles(role)
            await i.response.send_message(f"✅ {role.mention} → {user.mention}")
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="roleremove", description="🛠️ Hapus role dari user")
    @app_commands.default_permissions(manage_roles=True)
    async def roleremove(self, i: discord.Interaction, user: discord.Member, role: discord.Role):
        try:
            await user.remove_roles(role)
            await i.response.send_message(f"✅ {role.mention} dihapus dari {user.mention}")
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="nickname", description="🛠️ Ubah nickname user")
    @app_commands.default_permissions(manage_nicknames=True)
    async def nickname(self, i: discord.Interaction, user: discord.Member, nama: str):
        try:
            await user.edit(nick=nama)
            await i.response.send_message(f"✅ Nickname {user.name} → {nama}")
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="membercount", description="🛠️ Hitung member server")
    async def membercount(self, i: discord.Interaction):
        g = i.guild
        bots = sum(1 for m in g.members if m.bot)
        humans = g.member_count - bots
        e = discord.Embed(title="👥 Member Count", color=COLOR_INFO)
        e.add_field(name="Total", value=g.member_count)
        e.add_field(name="👤 Manusia", value=humans)
        e.add_field(name="🤖 Bot", value=bots)
        e.add_field(name="🟢 Online", value=sum(1 for m in g.members if m.status != discord.Status.offline))
        await i.response.send_message(embed=e)

    @app_commands.command(name="emojis", description="🛠️ List emoji server")
    async def emojis(self, i: discord.Interaction):
        if not i.guild.emojis:
            await i.response.send_message("Tidak ada emoji custom."); return
        txt = " ".join(str(e) for e in i.guild.emojis[:40])
        await i.response.send_message(f"😀 **Emoji ({len(i.guild.emojis)}):**\n{txt}")

    @app_commands.command(name="roles", description="🛠️ List role server")
    async def roles(self, i: discord.Interaction):
        txt = "\n".join(r.mention for r in reversed(i.guild.roles[1:])[:30])
        await i.response.send_message(f"🎭 **Roles ({len(i.guild.roles)-1}):**\n{txt}")

    @app_commands.command(name="channels", description="🛠️ List channel server")
    async def channels(self, i: discord.Interaction):
        txt = "\n".join(c.mention for c in i.guild.channels[:40])
        await i.response.send_message(f"📁 **Channels ({len(i.guild.channels)}):**\n{txt}")

    @app_commands.command(name="bans", description="🛠️ List user di-ban")
    @app_commands.default_permissions(ban_members=True)
    async def bans(self, i: discord.Interaction):
        bans = [b async for b in i.guild.bans()]
        if not bans:
            await i.response.send_message("Tidak ada user di-ban."); return
        txt = "\n".join(f"• {b.user.name} — {b.reason or '-'}" for b in bans[:20])
        await i.response.send_message(f"🔨 **Bans ({len(bans)}):**\n{txt}")

    # ===== BOT ADMIN =====
    @app_commands.command(name="reload", description="🛠️ Reload cog")
    @app_commands.default_permissions(administrator=True)
    async def reload(self, i: discord.Interaction, cog: str):
        try:
            await self.bot.reload_extension(f"cogs.{cog}")
            await i.response.send_message(f"✅ Reloaded `{cog}`")
        except Exception as ex:
            await i.response.send_message(f"❌ `{str(ex)[:150]}`")

    @app_commands.command(name="sync", description="🛠️ Sync ulang slash commands")
    @app_commands.default_permissions(administrator=True)
    async def sync(self, i: discord.Interaction):
        await i.response.defer(ephemeral=True)
        synced = await self.bot.tree.sync()
        await i.followup.send(f"✅ {len(synced)} command disync.", ephemeral=True)

    @app_commands.command(name="backup", description="🛠️ Backup data JSON")
    @app_commands.default_permissions(administrator=True)
    async def backup(self, i: discord.Interaction):
        await i.response.defer(ephemeral=True)
        files = {}
        for f in os.listdir(DATA_DIR):
            if f.endswith(".json"):
                with open(os.path.join(DATA_DIR, f), "r", encoding="utf-8") as fp:
                    files[f] = fp.read()
        buf = io.BytesIO(json.dumps(files, indent=2, ensure_ascii=False).encode())
        await i.followup.send("📦 Backup:", file=discord.File(buf, "backup.json"), ephemeral=True)

    @app_commands.command(name="botlist", description="🛠️ List bot di server")
    async def botlist(self, i: discord.Interaction):
        bots = [m for m in i.guild.members if m.bot]
        txt = "\n".join(f"• {b.name}" for b in bots[:30])
        await i.response.send_message(f"🤖 **Bots ({len(bots)}):**\n{txt}")

async def setup(bot):
    await bot.add_cog(Tools(bot))