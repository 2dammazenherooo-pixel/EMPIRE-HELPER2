import discord
from discord.ext import commands
import asyncio
from datetime import datetime, timedelta

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    async def get_muted_role(self, guild):
        """Get or create muted role"""
        muted_role = discord.utils.get(guild.roles, name="Muted")
        
        if not muted_role:
            # Create muted role
            muted_role = await guild.create_role(name="Muted", color=0x808080)
            
            # Set permissions for all channels
            for channel in guild.channels:
                if isinstance(channel, discord.TextChannel):
                    await channel.set_permissions(muted_role, send_messages=False, add_reactions=False)
                elif isinstance(channel, discord.VoiceChannel):
                    await channel.set_permissions(muted_role, speak=False)
        
        return muted_role
    
    def parse_duration(self, duration_str):
        """Parse duration string to seconds"""
        try:
            if duration_str.endswith('s'):  # seconds
                return int(duration_str[:-1])
            elif duration_str.endswith('m'):  # minutes
                return int(duration_str[:-1]) * 60
            elif duration_str.endswith('h'):  # hours
                return int(duration_str[:-1]) * 3600
            elif duration_str.endswith('d'):  # days
                return int(duration_str[:-1]) * 86400
            else:
                # Default to minutes if no suffix
                return int(duration_str) * 60
        except:
            return None
    
    def format_duration(self, seconds):
        """Format seconds to human readable string"""
        if seconds >= 86400:  # days
            return f"{seconds // 86400}d"
        elif seconds >= 3600:  # hours
            return f"{seconds // 3600}h"
        elif seconds >= 60:  # minutes
            return f"{seconds // 60}m"
        else:  # seconds
            return f"{seconds}s"
    
    async def log_action(self, ctx, action):
        """Log moderation actions"""
        log_channel = discord.utils.get(ctx.guild.channels, name="mod-logs")
        if log_channel:
            embed = discord.Embed(
                title="📝 Moderation Log",
                description=action,
                color=0x3498db,
                timestamp=datetime.now()
            )
            await log_channel.send(embed=embed)
    
    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Ban a member from the server"""
        try:
            await member.ban(reason=reason)
            embed = discord.Embed(
                title="🔨 User Banned",
                description=f"**{member.display_name}** has been banned from the server.",
                color=0xFF0000
            )
            embed.add_field(name="Reason", value=reason, inline=False)
            embed.add_field(name="Banned by", value=ctx.author.mention, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"🔨 {ctx.author.mention} banned {member.mention} for: {reason}")
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to ban that user!")
        except Exception as e:
            await ctx.send(f"❌ Error banning user: {e}")
    
    @commands.command()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Kick a member from the server"""
        try:
            await member.kick(reason=reason)
            embed = discord.Embed(
                title="👢 User Kicked",
                description=f"**{member.display_name}** has been kicked from the server.",
                color=0xFFA500
            )
            embed.add_field(name="Reason", value=reason, inline=False)
            embed.add_field(name="Kicked by", value=ctx.author.mention, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"👢 {ctx.author.mention} kicked {member.mention} for: {reason}")
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to kick that user!")
        except Exception as e:
            await ctx.send(f"❌ Error kicking user: {e}")
    
    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def mute(self, ctx, member: discord.Member, duration: str = "10m", *, reason="No reason provided"):
        """Mute a member for specified duration
        Examples: !mute @user 30s, !mute @user 15m, !mute @user 2h, !mute @user 1d
        """
        try:
            # Get or create muted role
            muted_role = await self.get_muted_role(ctx.guild)
            
            # Parse duration
            mute_seconds = self.parse_duration(duration)
            if not mute_seconds:
                await ctx.send("❌ Invalid duration! Use: 30s, 15m, 2h, 1d")
                return
            
            # Add muted role
            await member.add_roles(muted_role, reason=reason)
            
            human_duration = self.format_duration(mute_seconds)
            
            embed = discord.Embed(
                title="🔇 User Muted",
                description=f"**{member.display_name}** has been muted for {human_duration}.",
                color=0x808080
            )
            embed.add_field(name="Reason", value=reason, inline=False)
            embed.add_field(name="Muted by", value=ctx.author.mention, inline=True)
            embed.add_field(name="Duration", value=human_duration, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"🔇 {ctx.author.mention} muted {member.mention} for {human_duration} for: {reason}")
            
            # Schedule unmute
            await asyncio.sleep(mute_seconds)
            if muted_role in member.roles:
                await member.remove_roles(muted_role)
                await ctx.send(f"🔊 {member.mention} has been automatically unmuted!")
                await self.log_action(ctx, f"🔊 {member.mention} was automatically unmuted after {human_duration}")
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to mute that user!")
        except Exception as e:
            await ctx.send(f"❌ Error muting user: {e}")
    
    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def unmute(self, ctx, member: discord.Member):
        """Unmute a member"""
        try:
            muted_role = await self.get_muted_role(ctx.guild)
            
            if muted_role not in member.roles:
                await ctx.send("❌ This user is not muted!")
                return
            
            await member.remove_roles(muted_role)
            
            embed = discord.Embed(
                title="🔊 User Unmuted",
                description=f"**{member.display_name}** has been unmuted.",
                color=0x00FF00
            )
            embed.add_field(name="Unmuted by", value=ctx.author.mention, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"🔊 {ctx.author.mention} unmuted {member.mention}")
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to unmute that user!")
        except Exception as e:
            await ctx.send(f"❌ Error unmuting user: {e}")
    
    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int = 5):
        """Clear messages from channel (default: 5 messages)"""
        try:
            if amount > 100:
                await ctx.send("❌ You can only delete up to 100 messages at once!")
                return
            
            deleted = await ctx.channel.purge(limit=amount + 1)  # +1 to include the command message
            
            embed = discord.Embed(
                title="🧹 Messages Cleared",
                description=f"Deleted **{len(deleted) - 1}** messages.",
                color=0x3498db
            )
            message = await ctx.send(embed=embed)
            
            # Delete the success message after 5 seconds
            await asyncio.sleep(5)
            await message.delete()
            
            # Log the action
            await self.log_action(ctx, f"🧹 {ctx.author.mention} cleared {len(deleted) - 1} messages in {ctx.channel.mention}")
            
        except Exception as e:
            await ctx.send(f"❌ Error clearing messages: {e}")
    
    @commands.command()
    @commands.has_permissions(manage_nicknames=True)
    async def nick(self, ctx, member: discord.Member, *, nickname: str):
        """Change a member's nickname"""
        try:
            old_nick = member.display_name
            await member.edit(nick=nickname)
            
            embed = discord.Embed(
                title="📝 Nickname Changed",
                description=f"**{old_nick}**'s nickname has been changed to **{nickname}**",
                color=0x9b59b6
            )
            embed.add_field(name="Changed by", value=ctx.author.mention, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"📝 {ctx.author.mention} changed {member.mention}'s nickname from '{old_nick}' to '{nickname}'")
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to change that user's nickname!")
        except Exception as e:
            await ctx.send(f"❌ Error changing nickname: {e}")
    
    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, *, user_id_or_name):
        """Unban a user by ID or name"""
        try:
            banned_users = [ban async for ban in ctx.guild.bans()]
            
            for ban in banned_users:
                user = ban.user
                if str(user.id) == user_id_or_name or user.name == user_id_or_name:
                    await ctx.guild.unban(user)
                    
                    embed = discord.Embed(
                        title="✅ User Unbanned",
                        description=f"**{user.name}** has been unbanned from the server.",
                        color=0x00FF00
                    )
                    embed.add_field(name="Unbanned by", value=ctx.author.mention, inline=True)
                    await ctx.send(embed=embed)
                    
                    # Log the action
                    await self.log_action(ctx, f"✅ {ctx.author.mention} unbanned {user.name}#{user.discriminator}")
                    return
            
            await ctx.send("❌ User not found in ban list!")
            
        except Exception as e:
            await ctx.send(f"❌ Error unbanning user: {e}")
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def slowmode(self, ctx, seconds: int = 0):
        """Set slowmode for current channel (0 to disable)"""
        try:
            if seconds < 0 or seconds > 21600:  # 6 hours max
                await ctx.send("❌ Slowmode must be between 0 and 21600 seconds (6 hours)!")
                return
            
            await ctx.channel.edit(slowmode_delay=seconds)
            
            if seconds == 0:
                embed = discord.Embed(
                    title="🐢 Slowmode Disabled",
                    description="Slowmode has been disabled for this channel.",
                    color=0x00FF00
                )
            else:
                embed = discord.Embed(
                    title="🐢 Slowmode Set",
                    description=f"Slowmode set to **{seconds} seconds** for this channel.",
                    color=0xFFA500
                )
            
            embed.add_field(name="Set by", value=ctx.author.mention, inline=True)
            await ctx.send(embed=embed)
            
            # Log the action
            await self.log_action(ctx, f"🐢 {ctx.author.mention} set slowmode to {seconds}s in {ctx.channel.mention}")
            
        except Exception as e:
            await ctx.send(f"❌ Error setting slowmode: {e}")

async def setup(bot):
    await bot.add_cog(Moderation(bot))