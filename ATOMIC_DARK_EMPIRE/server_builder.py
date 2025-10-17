import discord
from discord.ext import commands
import asyncio
from config import *

class ServerBuilder:
    def __init__(self, bot):
        self.bot = bot
        self.guild = None
    
    async def create_server_structure(self, guild, command_channel):
        """Create complete server structure"""
        self.guild = guild
        self.command_channel = command_channel
        
        print("🌑 Starting to build ATOMIC DARK EMPIRE...")
        
        try:
            # 1. Delete all channels except command channel
            await self.delete_all_channels_except_command()
            
            # 2. Create admin roles
            await self.create_admin_roles()
            
            # 3. Create main categories
            await self.create_categories()
            
            # 4. Create all 20 teams
            await self.create_all_teams()
            
            # 5. Initialize teams data
            await self.initialize_teams_data()
            
            print("✅ ATOMIC DARK EMPIRE built successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error building empire: {e}")
            return False
    
    async def delete_all_channels_except_command(self):
        """Delete all channels except command channel"""
        print("🗑️ Deleting old channels...")
        
        deleted_count = 0
        
        try:
            # Delete text channels
            for channel in self.guild.text_channels:
                if channel.id != self.command_channel.id:
                    await channel.delete()
                    deleted_count += 1
                    print(f"   🗑️ Deleted: {channel.name}")
            
            # Delete voice channels
            for channel in self.guild.voice_channels:
                await channel.delete()
                deleted_count += 1
                print(f"   🗑️ Deleted: {channel.name}")
            
            # Delete categories
            for category in self.guild.categories:
                await category.delete()
                deleted_count += 1
                print(f"   🗑️ Deleted: {category.name}")
            
            # Delete non-essential roles
            for role in self.guild.roles:
                if (role.name != "@everyone" and 
                    not role.managed and 
                    role != self.guild.default_role and
                    not any(admin_data["name"] in role.name for admin_data in ADMIN_ROLES.values())):
                    try:
                        await role.delete()
                        print(f"   🗑️ Deleted role: {role.name}")
                    except:
                        continue
            
            print(f"✅ Cleared {deleted_count} channels/categories")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
    
    async def create_admin_roles(self):
        """Create admin roles"""
        print("👑 Creating admin roles...")
        
        for role_key, role_data in ADMIN_ROLES.items():
            try:
                # Check if role already exists
                existing_role = discord.utils.get(self.guild.roles, name=role_data["name"])
                if existing_role:
                    print(f"   ⚡ Role exists: {role_data['name']}")
                    continue
                
                # Create role with permissions
                if role_key == "dark_emperor":
                    permissions = discord.Permissions.all()
                else:
                    permissions = discord.Permissions(
                        administrator=True,
                        manage_roles=True,
                        manage_channels=True,
                        kick_members=True,
                        ban_members=True,
                        manage_messages=True
                    )
                
                await self.guild.create_role(
                    name=role_data["name"],
                    color=discord.Color(role_data["color"]),
                    permissions=permissions,
                    hoist=True
                )
                print(f"   ✅ {role_data['name']}")
                
            except Exception as e:
                print(f"   ❌ Error creating {role_data['name']}: {e}")
    
    async def create_categories(self):
        """Create main categories"""
        print("📁 Creating main categories...")
        
        categories_data = {
            "ADMINISTRATION": {
                "position": 0,
                "channels": [
                    {"name": "📜-rules", "type": "text"},
                    {"name": "📢-announcements", "type": "text"},
                    {"name": "⚙️-admin-commands", "type": "text"},
                    {"name": "🎫-tickets", "type": "text"}
                ]
            },
            "GENERAL": {
                "position": 1,
                "channels": [
                    {"name": "💀-welcome", "type": "text"},
                    {"name": "💬-general-chat", "type": "text"},
                    {"name": "🎮-gaming", "type": "text"},
                    {"name": "🆘-support", "type": "text"}
                ]
            },
            "ECONOMY": {
                "position": 2,
                "channels": [
                    {"name": "💰-economy-commands", "type": "text"},
                    {"name": "🛒-marketplace", "type": "text"},
                    {"name": "🏆-leaderboards", "type": "text"}
                ]
            }
        }
        
        for cat_name, cat_data in categories_data.items():
            try:
                # Create category
                category = await self.guild.create_category(
                    name=f"╔═══ {cat_name} ═══╗",
                    position=cat_data["position"]
                )
                print(f"   ✅ {cat_name}")
                
                # Create channels in category
                await self.create_category_channels(category, cat_data["channels"])
                
            except Exception as e:
                print(f"   ❌ Error creating {cat_name}: {e}")
    
    async def create_category_channels(self, category, channels):
        """Create channels inside category"""
        for channel_data in channels:
            try:
                if channel_data["type"] == "text":
                    channel = await category.create_text_channel(channel_data["name"])
                    
                    # Add welcome messages to important channels
                    if "rules" in channel_data["name"]:
                        rules_msg = """
🌑 **ATOMIC DARK EMPIRE - RULES**

1. Respect all members
2. No harassment or discrimination
3. Keep chat in English
4. No spamming
5. Follow Discord ToS

Violators will be banished to the void! 💀
                        """
                        await channel.send(rules_msg)
                    
                    elif "welcome" in channel_data["name"]:
                        welcome_msg = """
🕷️ **WELCOME TO ATOMIC DARK EMPIRE!**

A dark horror Minecraft server with 20 competing teams!

**Quick Start:**
• Use `!teams` to see available teams
• Use `!join [team-name]` to join a team
• First member becomes Team Leader!
• Use `!help` for all commands

Embrace the darkness! 🌑
                        """
                        await channel.send(welcome_msg)
                
                else:
                    await category.create_voice_channel(channel_data["name"])
                    
            except Exception as e:
                print(f"   ❌ Error creating {channel_data['name']}: {e}")
    
    async def create_all_teams(self):
        """Create all 20 teams with complete structure"""
        print("🎯 Creating 20 teams...")
        
        # Create main teams category
        teams_category = await self.guild.create_category(
            name="╔══════════ TEAMS ══════════╗",
            position=3
        )
        
        team_count = 0
        for team_key, team_data in TEAMS.items():
            try:
                await self.create_single_team(teams_category, team_key, team_data, team_count)
                team_count += 1
                print(f"   ✅ {team_data['name']}")
            except Exception as e:
                print(f"   ❌ Error creating {team_data['name']}: {e}")
    
    async def create_single_team(self, main_category, team_key, team_data, position):
        """Create a single team with all roles and channels"""
        team_color = discord.Color(team_data["color"])
        
        # Create team roles
        lord_role = await self.guild.create_role(
            name=f"🧛 {team_data['name']} Lord",
            color=team_color,
            hoist=True,
            permissions=discord.Permissions(
                manage_roles=True,
                manage_channels=True,
                kick_members=True,
                mute_members=True,
                move_members=True
            )
        )
        
        hand_role = await self.guild.create_role(
            name=f"👥 {team_data['name']} Lord Hand",
            color=team_color,
            hoist=True,
            permissions=discord.Permissions(
                kick_members=True,
                mute_members=True,
                move_members=True
            )
        )
        
        member_role = await self.guild.create_role(
            name=f"🩸 {team_data['name']} Member",
            color=team_color,
            hoist=True
        )
        
        # Create team category
        team_category = await self.guild.create_category(
            name=f"📁 {team_data['name']}",
            position=4 + position
        )
        
        # Set up category permissions (complete isolation)
        overwrites = {
            self.guild.default_role: discord.PermissionOverwrite(
                view_channel=False,
                read_messages=False
            ),
            lord_role: discord.PermissionOverwrite(
                view_channel=True,
                manage_channels=True,
                manage_messages=True,
                kick_members=True
            ),
            hand_role: discord.PermissionOverwrite(
                view_channel=True,
                manage_messages=True,
                mute_members=True
            ),
            member_role: discord.PermissionOverwrite(
                view_channel=True,
                read_messages=True,
                send_messages=True,
                connect=True,
                speak=True
            )
        }
        
        await team_category.edit(overwrites=overwrites)
        
        # Create team channels
        channels = [
            {"name": f"🎤-{team_key}-vc", "type": "voice"},
            {"name": f"💬-{team_key}-chat", "type": "text"},
            {"name": f"🎯-{team_key}-strategy", "type": "text"},
            {"name": f"⚙️-{team_key}-commands", "type": "text"}
        ]
        
        for channel_data in channels:
            try:
                if channel_data["type"] == "text":
                    channel = await team_category.create_text_channel(channel_data["name"])
                    
                    # Add welcome message to team chat
                    if "chat" in channel_data["name"]:
                        await channel.send(f"🌑 **Welcome to {team_data['name']}!**\n\nThis is your team's private chat. Coordinate with your members here!")
                    
                    # Add command help to commands channel
                    elif "commands" in channel_data["name"]:
                        cmd_msg = f"""
⚙️ **{team_data['name']} Team Commands**

**For Leaders:**
`!accept @user` - Accept member
`!kick @user` - Remove member
`!promote @user` - Make Lord Hand

**For Members:**
`!teaminfo` - Team status
`!members` - List members
`!vault` - Team bank

First member to join becomes the Leader! 👑
                        """
                        await channel.send(cmd_msg)
                
                else:
                    await team_category.create_voice_channel(channel_data["name"])
                    
            except Exception as e:
                print(f"   ❌ Error creating {channel_data['name']}: {e}")
    
    async def initialize_teams_data(self):
        """Initialize teams data structure"""
        print("💾 Initializing teams database...")
        
        try:
            # Import and initialize teams data
            teams_cog = self.bot.get_cog('Teams')
            if teams_cog:
                teams_cog.initialize_teams_data()
                print("   ✅ Teams data initialized")
            else:
                print("   ⚠️ Teams cog not loaded yet")
        except Exception as e:
            print(f"   ❌ Error initializing teams data: {e}")