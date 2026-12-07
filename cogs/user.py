import discord
from discord import app_commands
from discord.ext import commands
from config import COLOR_INFO, COLOR_GOLD

class User(commands.Cog, name="👤 User"):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="profile", description="👤 Profil lengkap user")
    async def profile(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        e = discord.Embed(title=f"👤 Profil {user.name}", color=COLOR_INFO,
                          timestamp=discord.utils.utcnow())
        e.set_thumbnail(url=user.display_avatar.url)
        e.add_field(name="📛 Nama", value=user.mention, inline=True)
        e.add_field(name="🆔 ID", value=f"`{user.id}`", inline=True)
        e.add_field(name="🤖 Bot?", value="Ya" if user.bot else "Tidak", inline=True)
        e.add_field(name="📅 Akun Dibuat", value=discord.utils.format_dt(user.created_at, "R"), inline=True)
        if user.joined_at:
            e.add_field(name="📥 Join Server", value=discord.utils.format_dt(user.joined_at, "R"), inline=True)
        e.add_field(name="🎭 Role Tertinggi", value=user.top_role.mention if user.top_role else "-", inline=True)
        e.add_field(name="🎨 Warna", value=str(user.color), inline=True)
        e.add_field(name="📊 Status", value=str(user.status).title(), inline=True)
        e.set_footer(text=f"Diminta oleh {i.user.name}", icon_url=i.user.display_avatar.url)
        await i.response.send_message(embed=e)

    @app_commands.command(name="avatar", description="👤 Avatar user")
    async def avatar(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        e = discord.Embed(title=f"🖼️ Avatar {user.name}", color=COLOR_INFO)
        e.set_image(url=user.display_avatar.url)
        e.add_field(name="🔗 Link", value=f"[Klik]({user.display_avatar.url})", inline=False)
        await i.response.send_message(embed=e)

    @app_commands.command(name="banner", description="👤 Banner user")
    async def banner(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        u = await self.bot.fetch_user(user.id)
        if not u.banner:
            await i.response.send_message(f"❌ {user.mention} tidak punya banner.", ephemeral=True); return
        e = discord.Embed(title=f"🎨 Banner {user.name}", color=COLOR_INFO)
        e.set_image(url=u.banner.url)
        await i.response.send_message(embed=e)

    @app_commands.command(name="userinfo", description="👤 Info detail user")
    async def userinfo(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        e = discord.Embed(title=f"ℹ️ Info {user.name}", color=COLOR_GOLD)
        e.set_thumbnail(url=user.display_avatar.url)
        e.add_field(name="Nama", value=str(user), inline=True)
        e.add_field(name="Nickname", value=user.nick or "-", inline=True)
        e.add_field(name="ID", value=f"`{user.id}`", inline=True)
        e.add_field(name="Bot", value="Ya" if user.bot else "Tidak", inline=True)
        e.add_field(name="Dibuat", value=discord.utils.format_dt(user.created_at, "D"), inline=True)
        if user.joined_at:
            e.add_field(name="Join", value=discord.utils.format_dt(user.joined_at, "D"), inline=True)
        await i.response.send_message(embed=e)

    @app_commands.command(name="whois", description="👤 Info lengkap user")
    async def whois(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        roles = [r.mention for r in user.roles if r.name != "@everyone"]
        e = discord.Embed(title=f"🔍 WhoIs {user.name}", color=COLOR_INFO)
        e.set_thumbnail(url=user.display_avatar.url)
        e.add_field(name="ID", value=f"`{user.id}`", inline=True)
        e.add_field(name="Status", value=str(user.status).title(), inline=True)
        e.add_field(name="Aktivitas", value=str(user.activity.name) if user.activity else "-", inline=True)
        e.add_field(name=f"Role ({len(roles)})",
                    value=", ".join(roles[:15]) if roles else "-", inline=False)
        await i.response.send_message(embed=e)

    @app_commands.command(name="userroles", description="👤 Role yang dimiliki user")
    async def userroles(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        roles = [r for r in user.roles if r.name != "@everyone"]
        if not roles:
            await i.response.send_message(f"👤 {user.mention} tidak punya role."); return
        txt = "\n".join(f"• {r.mention} (`{r.id}`)" for r in reversed(roles))
        await i.response.send_message(f"🎭 **Role {user.display_name} ({len(roles)}):**\n{txt}")

    @app_commands.command(name="joined", description="👤 Kapan user join server")
    async def joined(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        if not user.joined_at:
            await i.response.send_message("❌ Data join tidak tersedia."); return
        await i.response.send_message(
            f"📥 {user.mention} join {discord.utils.format_dt(user.joined_at, 'R')} "
            f"({discord.utils.format_dt(user.joined_at, 'F')})")

    @app_commands.command(name="created", description="👤 Kapan akun dibuat")
    async def created(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        await i.response.send_message(
            f"📅 Akun {user.mention} dibuat {discord.utils.format_dt(user.created_at, 'R')} "
            f"({discord.utils.format_dt(user.created_at, 'F')})")

    @app_commands.command(name="status", description="👤 Status & aktivitas user")
    async def status(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        e = discord.Embed(title=f"📊 Status {user.name}", color=COLOR_INFO)
        e.set_thumbnail(url=user.display_avatar.url)
        emoji = {"online": "🟢", "idle": "🌙", "dnd": "⛔", "offline": "⚫"}
        e.add_field(name="Status", value=f"{emoji.get(str(user.status),'❔')} {str(user.status).title()}")
        if user.activity:
            e.add_field(name="Aktivitas", value=f"{user.activity.type.name.title()}: **{user.activity.name}**")
        else:
            e.add_field(name="Aktivitas", value="Tidak ada")
        if user.desktop_status != discord.Status.offline: e.add_field(name="💻 Desktop", value=str(user.desktop_status))
        if user.mobile_status != discord.Status.offline: e.add_field(name="📱 Mobile", value=str(user.mobile_status))
        if user.web_status != discord.Status.offline: e.add_field(name="🌐 Web", value=str(user.web_status))
        await i.response.send_message(embed=e)

    @app_commands.command(name="permissions", description="👤 Permission user di channel ini")
    async def permissions(self, i: discord.Interaction, user: discord.Member = None):
        user = user or i.user
        perms = i.channel.permissions_for(user)
        allowed = [n.replace("_", " ").title() for n, v in perms if v]
        denied = [n.replace("_", " ").title() for n, v in perms if not v]
        e = discord.Embed(title=f"🔐 Permission {user.name} di #{i.channel.name}", color=COLOR_INFO)
        e.add_field(name=f"✅ Diizinkan ({len(allowed)})", value=", ".join(allowed[:20]) or "-", inline=False)
        e.add_field(name=f"❌ Ditolak ({len(denied)})", value=", ".join(denied[:20]) or "-", inline=False)
        await i.response.send_message(embed=e)

async def setup(bot):
    await bot.add_cog(User(bot))