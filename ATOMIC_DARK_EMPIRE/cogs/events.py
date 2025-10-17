import discord
from discord.ext import commands
import json
from datetime import datetime

class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_member_join(self, member):
        """الترحيب بالأعضاء الجدد"""
        welcome_channel = discord.utils.get(member.guild.channels, name="welcome")
        
        if welcome_channel:
            embed = discord.Embed(
                title="🌑 Welcome to ATOMIC DARK EMPIRE!",
                description=f"{member.mention} has entered the darkness...\n\nUse `!help` to see all commands",
                color=0x8B0000
            )
            embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
            await welcome_channel.send(embed=embed)
        
        # إنشاء بيانات المستخدم
        with open('data/users.json', 'r') as f:
            users_data = json.load(f)
        
        users_data['users'][str(member.id)] = {
            "username": member.name,
            "soul_fragments": 100,
            "cursed_essence": 500,
            "tombstone_coins": 1000,
            "lords_blood": 0,
            "void_crystals": 0,
            "dark_xp": 0,
            "level": 1,
            "team": None,
            "team_rank": None,
            "daily_claimed": None,
            "join_date": datetime.now().isoformat()
        }
        
        with open('data/users.json', 'w') as f:
            json.dump(users_data, f, indent=2)
    
    @commands.Cog.listener()
    async def on_message(self, message):
        """منع البوت من الرد على نفسه"""
        if message.author == self.bot.user:
            return
        
        # منح XP للرسائل
        if not message.content.startswith('!'):
            with open('data/users.json', 'r') as f:
                users_data = json.load(f)
            
            if str(message.author.id) in users_data['users']:
                users_data['users'][str(message.author.id)]['dark_xp'] += 1
                
                with open('data/users.json', 'w') as f:
                    json.dump(users_data, f, indent=2)

def setup(bot):
    bot.add_cog(Events(bot))