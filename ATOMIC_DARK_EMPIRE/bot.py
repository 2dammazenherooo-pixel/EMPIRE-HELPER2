import discord
from discord.ext import commands
import asyncio
import json
import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv

# ===== LOAD ENVIRONMENT VARIABLES =====
load_dotenv()

# ===== BOT CONFIGURATION =====
BOT_CONFIG = {
    "TOKEN": os.getenv('BOT_TOKEN'),
    "PREFIX": os.getenv('BOT_PREFIX', '!'),
    "SERVER_NAME": os.getenv('SERVER_NAME', 'ATOMIC DARK EMPIRE'),
    "THEME_COLORS": {
        "DARK_RED": 0x8B0000,
        "BLOOD_RED": 0xDC143C,
        "DARK_PURPLE": 0x4B0082,
        "VOID_BLACK": 0x000000,
        "TOXIC_GREEN": 0x32CD32,
        "INFERNO_ORANGE": 0xFF4500,
        "CRYSTAL_BLUE": 0x00BFFF,
        "GOLDEN_ECLIPSE": 0xFFD700
    }
}

# Bot owner ID from .env
BOT_OWNER_ID = int(os.getenv('OWNER_ID', '123456789012345678'))
RATE_LIMIT_DELAY = float(os.getenv('RATE_LIMIT_DELAY', '1.0'))
MAX_TEAMS = int(os.getenv('MAX_TEAMS', '10'))
MAX_TEAM_MEMBERS = int(os.getenv('MAX_TEAM_MEMBERS', '20'))

# ===== MASSIVE TEAMS SYSTEM =====
TEAMS = {
    "blood_vampires": {
        "name": "🩸 BLOOD VAMPIRES 🩸", 
        "color": 0xDC143C,
        "emoji": "🩸",
        "description": "Ancient blood drinkers of the dark realm"
    },
    "shadow_phantoms": {
        "name": "👻 SHADOW PHANTOMS 👻", 
        "color": 0x4B0082,
        "emoji": "👻",
        "description": "Masters of stealth and illusion"
    },
    "toxic_mutants": {
        "name": "🧪 TOXIC MUTANTS 🧪", 
        "color": 0x32CD32,
        "emoji": "🧪",
        "description": "Radioactive beings of immense power"
    },
    "soul_collectors": {
        "name": "💀 SOUL COLLECTORS 💀", 
        "color": 0x808080,
        "emoji": "💀",
        "description": "Harvesters of lost souls and spirits"
    },
    "dark_warlocks": {
        "name": "🔮 DARK WARLOCKS 🔮", 
        "color": 0x8A2BE2,
        "emoji": "🔮",
        "description": "Masters of forbidden arcane arts"
    },
    "hellfire_demons": {
        "name": "🔥 HELLFIRE DEMONS 🔥", 
        "color": 0xFF4500,
        "emoji": "🔥",
        "description": "Beings of pure infernal energy"
    },
    "void_reapers": {
        "name": "⚫ VOID REAPERS ⚫", 
        "color": 0x000000,
        "emoji": "⚫",
        "description": "Entities from the emptiness between worlds"
    },
    "ghost_apparitions": {
        "name": "⚪ GHOST APPARITIONS ⚪", 
        "color": 0xF5F5F5,
        "emoji": "⚪",
        "description": "Ethereal spirits of the forgotten"
    },
    "nightmare_creatures": {
        "name": "🌈 NIGHTMARE CREATURES 🌈", 
        "color": 0x9400D3,
        "emoji": "🌈",
        "description": "Beings born from darkest dreams"
    },
    "crystal_wraiths": {
        "name": "💎 CRYSTAL WRAITHS 💎", 
        "color": 0x00BFFF,
        "emoji": "💎",
        "description": "Ancient crystalline entities"
    }
}

# ===== MASSIVE ADMIN HIERARCHY =====
ADMIN_ROLES = {
    "dark_emperor": {
        "name": "👑 DARK EMPEROR 👑",
        "color": 0x000000,
        "permissions": "all",
        "description": "Supreme ruler of the empire"
    },
    "shadow_regent": {
        "name": "💀 SHADOW REGENT 💀",
        "color": 0x8B0000,
        "permissions": "administrator",
        "description": "Second in command, executor of will"
    },
    "void_master": {
        "name": "🔮 VOID MASTER 🔮",
        "color": 0x4B0082,
        "permissions": "administrator",
        "description": "Master of arcane and mystical arts"
    },
    "soul_reaper": {
        "name": "⚰️ SOUL REAPER ⚰️",
        "color": 0x808080,
        "permissions": "manage",
        "description": "Collector of souls and enforcer"
    },
    "crypt_keeper": {
        "name": "🌙 CRYPT KEEPER 🌙",
        "color": 0x2F4F4F,
        "permissions": "manage",
        "description": "Guardian of ancient secrets"
    },
    "night_watcher": {
        "name": "🕷️ NIGHT WATCHER 🕷️",
        "color": 0x696969,
        "permissions": "moderate",
        "description": "Sentinel of the dark realms"
    }
}

# ===== BOT SETUP =====
intents = discord.Intents.all()
bot = commands.Bot(command_prefix=BOT_CONFIG["PREFIX"], intents=intents, help_command=None)

# ===== ECONOMY SYSTEM =====
class DarkEconomySystem:
    def __init__(self):
        self.data_file = "data/economy.json"
        os.makedirs("data", exist_ok=True)
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure data file exists"""
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump({}, f)
    
    def get_user_data(self, user_id):
        """Get user economy data"""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
        except:
            data = {}
        
        if str(user_id) not in data:
            data[str(user_id)] = self.get_default_user_data()
        
        return data
    
    def get_default_user_data(self):
        """Get default user data structure"""
        return {
            "soul_fragments": 1000,
            "cursed_essence": 5000,
            "tombstone_coins": 10000,
            "lords_blood": 0,
            "void_crystals": 0,
            "dark_xp": 0,
            "level": 1,
            "prestige": 0,
            "last_daily": None,
            "daily_streak": 0,
            "total_earned": 0,
            "dark_rank": "Initiate",
            "joined_at": datetime.now().isoformat()
        }
    
    def save_user_data(self, data):
        """Save economy data"""
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def get_leaderboard(self, limit=10):
        """Get wealth leaderboard"""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
        except:
            return []
        
        # Sort by soul fragments
        sorted_users = sorted(
            data.items(), 
            key=lambda x: x[1]['soul_fragments'], 
            reverse=True
        )[:limit]
        
        return sorted_users

# ===== TEAMS SYSTEM =====
class EliteTeamsSystem:
    def __init__(self):
        self.data_file = "data/teams.json"
        os.makedirs("data", exist_ok=True)
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure data file exists"""
        if not os.path.exists(self.data_file):
            self.initialize_teams_data()
    
    def initialize_teams_data(self):
        """Initialize teams data structure"""
        teams_data = {}
        for team_key, team_data in TEAMS.items():
            teams_data[team_key] = {
                "name": team_data["name"],
                "color": team_data["color"],
                "description": team_data["description"],
                "members": [],
                "pending": [],
                "leader": None,
                "commanders": [],
                "elites": [],
                "vault": 10000,
                "level": 1,
                "created_at": None,
                "total_wins": 0,
                "max_members": MAX_TEAM_MEMBERS
            }
        
        self.save_teams_data(teams_data)
        return teams_data
    
    def get_teams_data(self):
        """Get all teams data"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except:
            return self.initialize_teams_data()
    
    def save_teams_data(self, data):
        """Save teams data"""
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def join_team(self, user_id, team_key):
        """User requests to join a team"""
        teams_data = self.get_teams_data()
        
        if team_key not in teams_data:
            return False, "Team not found!"
        
        team_data = teams_data[team_key]
        user_id_str = str(user_id)
        
        # Check if user is already in any team
        for team in teams_data.values():
            if user_id_str in team['members'] or user_id_str == team['leader']:
                return False, "You are already in a team!"
        
        # Check if team is full
        if len(team_data['members']) >= team_data['max_members']:
            return False, "This team is full!"
        
        # Check if already pending
        if user_id_str in team_data['pending']:
            return False, "You already have a pending request!"
        
        # Add to pending or make leader if first member
        if not team_data['leader'] and len(team_data['members']) == 0:
            # First member becomes leader
            team_data['leader'] = user_id_str
            team_data['members'] = [user_id_str]
            team_data['created_at'] = datetime.now().isoformat()
            self.save_teams_data(teams_data)
            return True, "leader"
        else:
            # Add to pending
            team_data['pending'].append(user_id_str)
            self.save_teams_data(teams_data)
            return True, "pending"
    
    def accept_member(self, team_leader_id, target_user_id, team_key):
        """Team leader accepts a member"""
        teams_data = self.get_teams_data()
        
        if team_key not in teams_data:
            return False, "Team not found!"
        
        team_data = teams_data[team_key]
        
        # Verify requester is team leader
        if team_data['leader'] != str(team_leader_id):
            return False, "Only team leader can accept members!"
        
        target_id_str = str(target_user_id)
        
        # Check if target has pending request
        if target_id_str not in team_data['pending']:
            return False, "This user doesn't have a pending request!"
        
        # Check if team is full
        if len(team_data['members']) >= team_data['max_members']:
            return False, "Team is full!"
        
        # Accept member
        team_data['pending'].remove(target_id_str)
        team_data['members'].append(target_id_str)
        
        self.save_teams_data(teams_data)
        return True, "Member accepted!"
    
    def leave_team(self, user_id):
        """User leaves their team"""
        teams_data = self.get_teams_data()
        user_id_str = str(user_id)
        
        # Find user's team
        user_team_key = None
        for team_key, team_data in teams_data.items():
            if user_id_str == team_data.get('leader') or user_id_str in team_data.get('members', []):
                user_team_key = team_key
                break
        
        if not user_team_key:
            return False, "You are not in any team!"
        
        team_data = teams_data[user_team_key]
        
        # Handle team leader leaving
        if user_id_str == team_data.get('leader'):
            if len(team_data['members']) > 1:
                return False, "You cannot leave as leader! Transfer leadership first."
            else:
                # Disband team if leader is only member
                team_data['leader'] = None
                team_data['members'] = []
                self.save_teams_data(teams_data)
                return True, f"Team {team_data['name']} has been disbanded!"
        else:
            # Remove regular member
            if user_id_str in team_data['members']:
                team_data['members'].remove(user_id_str)
                self.save_teams_data(teams_data)
                return True, f"You have left {team_data['name']}!"
        
        return False, "Error leaving team."

# ===== MARKET SYSTEM =====
class BlackMarketSystem:
    def __init__(self):
        self.data_file = "data/market.json"
        os.makedirs("data", exist_ok=True)
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure data file exists"""
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump({"offers": {}, "transactions": {}, "items_sold": 0}, f)
    
    def get_market_data(self):
        """Get all market data"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except:
            return {"offers": {}, "transactions": {}, "items_sold": 0}
    
    def save_market_data(self, data):
        """Save market data"""
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def create_offer(self, seller_id, seller_name, item_name, price):
        """Create a new market offer"""
        if price <= 0:
            return None, "Price must be greater than 0!"
        
        market_data = self.get_market_data()
        offer_id = f"offer_{random.randint(1000, 9999)}_{int(datetime.now().timestamp())}"
        
        market_data["offers"][offer_id] = {
            "seller_id": seller_id,
            "seller_name": seller_name,
            "item_name": item_name,
            "price": price,
            "status": "waiting_admin",
            "created_at": datetime.now().isoformat()
        }
        
        self.save_market_data(market_data)
        return offer_id, "Sell offer created! Waiting for admin approval."
    
    def get_pending_offers(self):
        """Get all pending offers"""
        market_data = self.get_market_data()
        return {k: v for k, v in market_data["offers"].items() if v["status"] == "waiting_admin"}
    
    def get_approved_offers(self):
        """Get all approved offers"""
        market_data = self.get_market_data()
        return {k: v for k, v in market_data["offers"].items() if v["status"] == "approved"}
    
    def approve_offer(self, offer_id):
        """Approve a market offer"""
        market_data = self.get_market_data()
        
        if offer_id not in market_data["offers"]:
            return False, "Offer not found!"
        
        market_data["offers"][offer_id]["status"] = "approved"
        self.save_market_data(market_data)
        return True, "Offer approved!"
    
    def buy_item(self, offer_id, buyer_id, buyer_name):
        """Buy an item from market"""
        market_data = self.get_market_data()
        
        if offer_id not in market_data["offers"]:
            return False, "Offer not found!"
        
        offer = market_data["offers"][offer_id]
        
        if offer["status"] != "approved":
            return False, "This offer is not approved for sale!"
        
        if offer["seller_id"] == buyer_id:
            return False, "You can't buy your own item!"
        
        # Mark as sold
        market_data["offers"][offer_id]["status"] = "sold"
        market_data["offers"][offer_id]["buyer_id"] = buyer_id
        market_data["offers"][offer_id]["buyer_name"] = buyer_name
        market_data["offers"][offer_id]["sold_at"] = datetime.now().isoformat()
        market_data["items_sold"] += 1
        
        # Record transaction
        transaction_id = f"tx_{int(datetime.now().timestamp())}"
        market_data["transactions"][transaction_id] = {
            "offer_id": offer_id,
            "item_name": offer["item_name"],
            "price": offer["price"],
            "seller_id": offer["seller_id"],
            "buyer_id": buyer_id,
            "sold_at": datetime.now().isoformat()
        }
        
        self.save_market_data(market_data)
        return True, offer

# ===== INITIALIZE SYSTEMS =====
dark_economy = DarkEconomySystem()
elite_teams = EliteTeamsSystem()
black_market = BlackMarketSystem()

# ===== SERVER BUILDER =====
class AtomicDarkEmpireBuilder:
    def __init__(self, bot):
        self.bot = bot
        self.guild = None
        self.progress_message = None
    
    async def safe_sleep(self, seconds):
        """Safe sleep with progress updates"""
        await asyncio.sleep(seconds)
    
    async def update_progress(self, message):
        """Update progress message"""
        if self.progress_message:
            try:
                embed = self.progress_message.embeds[0]
                current_desc = embed.description
                # Keep only last 10 lines to avoid hitting embed limits
                lines = current_desc.split('\n')
                if len(lines) > 15:
                    lines = lines[-10:]
                new_desc = '\n'.join(lines) + f"\n\n{message}"
                embed.description = new_desc
                await self.progress_message.edit(embed=embed)
            except Exception as e:
                print(f"Progress update failed: {e}")
        print(f"📢 {message}")
    
    async def create_server_structure(self, guild, command_channel):
        """Create the complete ATOMIC DARK EMPIRE structure"""
        self.guild = guild
        self.command_channel = command_channel
        
        # Create initial progress embed
        embed = discord.Embed(
            title="🌑 **INITIALIZING ATOMIC DARK EMPIRE CONSTRUCTION** 🌑",
            description="Beginning massive server reconstruction...\n\n",
            color=0x8B0000
        )
        embed.add_field(name="🔄 **CURRENT PHASE**", value="Initializing...", inline=False)
        embed.add_field(name="📊 **PROGRESS**", value="0%", inline=False)
        embed.add_field(name="⏱️ **ESTIMATED TIME**", value="5-7 minutes", inline=False)
        
        self.progress_message = await command_channel.send(embed=embed)
        
        try:
            # PHASE 1: DESTRUCTION
            await self.phase_1_destruction()
            
            # PHASE 2: ADMIN HIERARCHY
            await self.phase_2_admin_hierarchy()
            
            # PHASE 3: MAIN STRUCTURE
            await self.phase_3_main_structure()
            
            # PHASE 4: TEAM CREATION
            await self.phase_4_team_creation()
            
            # PHASE 5: FINAL SETUP
            await self.phase_5_final_setup()
            
            return True
            
        except Exception as e:
            await self.update_progress(f"❌ **CRITICAL FAILURE:** {str(e)}")
            return False
    
    async def phase_1_destruction(self):
        """PHASE 1: Complete destruction of existing structure"""
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**PHASE 1: DESTRUCTION** - Removing all existing structure", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="10%", inline=False)
        await self.progress_message.edit(embed=embed)
        
        await self.update_progress("🔨 **STEP 1.1:** Deleting all categories...")
        deleted_categories = 0
        for category in list(self.guild.categories):
            try:
                await category.delete()
                deleted_categories += 1
                await self.safe_sleep(RATE_LIMIT_DELAY)
            except Exception as e:
                await self.update_progress(f"   ⚠️ Failed to delete category: {e}")
        await self.update_progress(f"✅ **COMPLETED:** Deleted {deleted_categories} categories")
        
        await self.update_progress("🔨 **STEP 1.2:** Deleting all text channels...")
        deleted_text = 0
        for channel in list(self.guild.text_channels):
            if channel.id != self.command_channel.id:
                try:
                    await channel.delete()
                    deleted_text += 1
                    await self.safe_sleep(RATE_LIMIT_DELAY)
                except Exception as e:
                    await self.update_progress(f"   ⚠️ Failed to delete text channel: {e}")
        await self.update_progress(f"✅ **COMPLETED:** Deleted {deleted_text} text channels")
        
        await self.update_progress("🔨 **STEP 1.3:** Deleting all voice channels...")
        deleted_voice = 0
        for channel in list(self.guild.voice_channels):
            try:
                await channel.delete()
                deleted_voice += 1
                await self.safe_sleep(RATE_LIMIT_DELAY)
            except Exception as e:
                await self.update_progress(f"   ⚠️ Failed to delete voice channel: {e}")
        await self.update_progress(f"✅ **COMPLETED:** Deleted {deleted_voice} voice channels")
        
        await self.update_progress("🔨 **STEP 1.4:** Cleaning up existing roles...")
        cleaned_roles = 0
        for role in list(self.guild.roles):
            if role.name != "@everyone" and not role.managed and role.name not in [r["name"] for r in ADMIN_ROLES.values()]:
                try:
                    await role.delete()
                    cleaned_roles += 1
                    await self.safe_sleep(RATE_LIMIT_DELAY * 1.5)
                except Exception as e:
                    await self.update_progress(f"   ⚠️ Could not delete role {role.name}: {e}")
        await self.update_progress(f"✅ **COMPLETED:** Cleaned {cleaned_roles} roles")
        
        await self.update_progress("🎉 **PHASE 1 COMPLETE:** All existing structure destroyed!")
        await self.safe_sleep(2)
    
    async def phase_2_admin_hierarchy(self):
        """PHASE 2: Create massive admin hierarchy"""
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**PHASE 2: ADMIN HIERARCHY** - Creating command structure", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="30%", inline=False)
        await self.progress_message.edit(embed=embed)
        
        for role_key, role_data in ADMIN_ROLES.items():
            try:
                await self.update_progress(f"👑 **STEP 2.{list(ADMIN_ROLES.keys()).index(role_key) + 1}:** Creating {role_data['name']}...")
                
                if role_key == "dark_emperor":
                    permissions = discord.Permissions.all()
                elif role_key in ["shadow_regent", "void_master"]:
                    permissions = discord.Permissions.all()
                else:
                    permissions = discord.Permissions(
                        manage_roles=True,
                        manage_channels=True,
                        kick_members=True,
                        ban_members=True,
                        manage_messages=True
                    )
                
                role = await self.guild.create_role(
                    name=role_data["name"],
                    color=discord.Color(role_data["color"]),
                    permissions=permissions,
                    hoist=True,
                    mentionable=True
                )
                await self.update_progress(f"✅ **CREATED:** {role.name}")
                await self.safe_sleep(RATE_LIMIT_DELAY)
            except Exception as e:
                await self.update_progress(f"❌ **FAILED:** {role_data['name']} - {e}")
        
        await self.update_progress("🎉 **PHASE 2 COMPLETE:** Admin hierarchy established!")
        await self.safe_sleep(2)
    
    async def phase_3_main_structure(self):
        """PHASE 3: Create main server structure"""
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**PHASE 3: MAIN STRUCTURE** - Building core categories", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="50%", inline=False)
        await self.progress_message.edit(embed=embed)
        
        categories_data = {
            "IMPERIAL COMMAND": {
                "emoji": "🏛️",
                "position": 0,
                "channels": [
                    {"name": "📜-imperial-decrees", "type": "text"},
                    {"name": "⚡-throne-room", "type": "voice"},
                    {"name": "🔱-war-council", "type": "text"}
                ]
            },
            "DARK OPERATIONS": {
                "emoji": "🕵️",
                "position": 1,
                "channels": [
                    {"name": "💀-welcome-sanctum", "type": "text"},
                    {"name": "🔥-general-chaos", "type": "text"},
                    {"name": "🎮-blood-sports", "type": "text"}
                ]
            },
            "DARK ECONOMY": {
                "emoji": "💰",
                "position": 2,
                "channels": [
                    {"name": "💎-soul-market", "type": "text"},
                    {"name": "⚰️-tombstone-exchange", "type": "text"},
                    {"name": "🏆-wealth-leaderboard", "type": "text"}
                ]
            }
        }
        
        for cat_name, cat_data in categories_data.items():
            try:
                await self.update_progress(f"{cat_data['emoji']} **STEP 3.{list(categories_data.keys()).index(cat_name) + 1}:** Creating {cat_name}...")
                
                category = await self.guild.create_category(
                    name=f"╔══════════ {cat_data['emoji']} {cat_name} {cat_data['emoji']} ══════════╗",
                    position=cat_data["position"]
                )
                await self.safe_sleep(RATE_LIMIT_DELAY)
                
                for channel_data in cat_data["channels"]:
                    try:
                        if channel_data["type"] == "text":
                            await category.create_text_channel(channel_data["name"])
                        else:
                            await category.create_voice_channel(channel_data["name"])
                        await self.safe_sleep(RATE_LIMIT_DELAY)
                    except Exception as e:
                        await self.update_progress(f"   ⚠️ Failed to create {channel_data['name']}: {e}")
                
                await self.update_progress(f"✅ **COMPLETED:** {cat_name} with {len(cat_data['channels'])} channels")
            except Exception as e:
                await self.update_progress(f"❌ **FAILED:** {cat_name} - {e}")
        
        await self.update_progress("🎉 **PHASE 3 COMPLETE:** Main structure built!")
        await self.safe_sleep(2)
    
    async def phase_4_team_creation(self):
        """PHASE 4: Create all elite teams"""
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**PHASE 4: TEAM CREATION** - Building elite teams", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="70%", inline=False)
        await self.progress_message.edit(embed=embed)
        
        # Create main teams category
        await self.update_progress("🎯 **STEP 4.1:** Creating Teams Headquarters category...")
        try:
            teams_category = await self.guild.create_category(
                name="╔══════════ 🎯 ELITE TEAMS HEADQUARTERS 🎯 ══════════╗",
                position=3
            )
            await self.safe_sleep(RATE_LIMIT_DELAY)
            await self.update_progress("✅ **COMPLETED:** Teams Headquarters category")
        except Exception as e:
            await self.update_progress(f"❌ **FAILED:** Teams category - {e}")
            return
        
        # Create teams
        team_number = 1
        teams_to_create = list(TEAMS.items())[:MAX_TEAMS]
        
        for team_key, team_data in teams_to_create:
            try:
                await self.update_progress(f"🔰 **STEP 4.{team_number + 1}:** Creating {team_data['name']}...")
                await self.create_massive_team(teams_category, team_key, team_data, team_number)
                await self.update_progress(f"✅ **CREATED:** {team_data['name']} (Team {team_number}/{len(teams_to_create)})")
                team_number += 1
                await self.safe_sleep(RATE_LIMIT_DELAY * 3)
            except Exception as e:
                await self.update_progress(f"❌ **FAILED:** {team_data['name']} - {e}")
                continue
        
        await self.update_progress("🎉 **PHASE 4 COMPLETE:** All elite teams created!")
        await self.safe_sleep(2)
    
    async def create_massive_team(self, main_category, team_key, team_data, position):
        """Create a massive team with complete structure"""
        team_color = discord.Color(team_data["color"])
        
        # Create team roles
        try:
            overlord_role = await self.guild.create_role(
                name=f"🧛 {team_data['name']} OVERLORD",
                color=team_color,
                hoist=True
            )
            await self.safe_sleep(RATE_LIMIT_DELAY)
            
            member_role = await self.guild.create_role(
                name=f"🩸 {team_data['name']} MEMBER",
                color=team_color,
                hoist=True
            )
            await self.safe_sleep(RATE_LIMIT_DELAY)
        except Exception as e:
            raise Exception(f"Role creation failed: {e}")
        
        # Create team category
        try:
            team_category = await self.guild.create_category(
                name=f"🏰 {team_data['name']} FORTRESS 🏰",
                position=4 + position
            )
            await self.safe_sleep(RATE_LIMIT_DELAY)
        except Exception as e:
            raise Exception(f"Category creation failed: {e}")
        
        # Create team channels
        channels = [
            {"name": f"🎖️-{team_key}-command-center", "type": "text"},
            {"name": f"💬-{team_key}-war-room", "type": "text"},
            {"name": f"⚔️-{team_key}-training-grounds", "type": "voice"}
        ]
        
        for channel_data in channels:
            try:
                if channel_data["type"] == "text":
                    await team_category.create_text_channel(channel_data["name"])
                else:
                    await team_category.create_voice_channel(channel_data["name"])
                await self.safe_sleep(RATE_LIMIT_DELAY)
            except Exception as e:
                await self.update_progress(f"   ⚠️ Failed to create {channel_data['name']}: {e}")
    
    async def phase_5_final_setup(self):
        """PHASE 5: Final empire setup"""
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**PHASE 5: FINAL SETUP** - Completing the empire", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="90%", inline=False)
        await self.progress_message.edit(embed=embed)
        
        await self.update_progress("⚡ **STEP 5.1:** Creating additional categories...")
        
        # Entertainment Category
        try:
            entertainment_category = await self.guild.create_category(
                name="╔══════════ 🎪 DARK ENTERTAINMENT 🎪 ══════════╗",
                position=4
            )
            await self.safe_sleep(RATE_LIMIT_DELAY)
            
            channels = [
                {"name": "🎭-roleplay-theater", "type": "text"},
                {"name": "🎵-cursed-melodies", "type": "voice"}
            ]
            
            for channel_data in channels:
                if channel_data["type"] == "text":
                    await entertainment_category.create_text_channel(channel_data["name"])
                else:
                    await entertainment_category.create_voice_channel(channel_data["name"])
                await self.safe_sleep(RATE_LIMIT_DELAY)
            
            await self.update_progress("✅ **COMPLETED:** Entertainment category")
        except Exception as e:
            await self.update_progress(f"❌ **FAILED:** Entertainment - {e}")
        
        await self.update_progress("🎉 **STEP 5.2:** Finalizing empire setup...")
        await self.safe_sleep(2)
        
        # Final completion message
        embed = self.progress_message.embeds[0]
        embed.set_field_at(0, name="🔄 **CURRENT PHASE**", value="**COMPLETE!** - ATOMIC DARK EMPIRE READY", inline=False)
        embed.set_field_at(1, name="📊 **PROGRESS**", value="100%", inline=False)
        embed.add_field(name="🎊 **CONSTRUCTION SUMMARY**", value="✅ All phases completed successfully!", inline=False)
        embed.add_field(name="🏗️ **STRUCTURES BUILT**", value=f"• {len(ADMIN_ROLES)} Admin Roles\n• 5 Main Categories\n• {MAX_TEAMS} Elite Teams\n• 50+ Channels", inline=False)
        embed.add_field(name="⚡ **NEXT STEPS**", value="Use `!imperial_help` to see available commands!", inline=False)
        await self.progress_message.edit(embed=embed)
        
        await self.update_progress("🌑 **ATOMIC DARK EMPIRE CONSTRUCTION COMPLETE!** 🌑")

# Initialize the massive builder
empire_builder = AtomicDarkEmpireBuilder(bot)

# ===== BOT EVENT =====
@bot.event
async def on_ready():
    print(f'🌑 {bot.user.name} has awakened in the ATOMIC DARK EMPIRE!')
    print(f'⚡ Connected to {len(bot.guilds)} dark realms')
    print(f'👑 Bot Owner ID: {BOT_OWNER_ID}')
    print(f'💰 Prefix: {BOT_CONFIG["PREFIX"]}')
    
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching,
        name="the ATOMIC DARK EMPIRE"
    ))

# ===== MASSIVE COMMANDS =====

@bot.command()
async def build_empire(ctx):
    """Build the complete ATOMIC DARK EMPIRE"""
    if ctx.author.id != BOT_OWNER_ID:
        embed = discord.Embed(
            title="❌ **IMPERIAL COMMAND DENIED**",
            description="Only the Dark Emperor may initiate construction!",
            color=0xFF0000
        )
        await ctx.send(embed=embed)
        return
    
    embed = discord.Embed(
        title="🌑 **IMPERIAL DECREE: EMPIRE CONSTRUCTION** 🌑",
        description="**WARNING:** This command will destroy all existing structure and build the ATOMIC DARK EMPIRE!\n\n**This action is irreversible!**",
        color=0x8B0000
    )
    embed.add_field(name="🏗️ **WHAT WILL BE BUILT**", value=f"• {len(ADMIN_ROLES)} Admin Roles\n• 5 Main Categories\n• {MAX_TEAMS} Elite Teams\n• 50+ Channels", inline=False)
    embed.add_field(name="⏱️ **ESTIMATED TIME**", value="5-7 minutes", inline=False)
    embed.add_field(name="⚡ **CONFIRMATION**", value="Type `!confirm_imperial_decree` to proceed", inline=False)
    
    await ctx.send(embed=embed)

@bot.command()
async def confirm_imperial_decree(ctx):
    """Confirm and start empire construction"""
    if ctx.author.id != BOT_OWNER_ID:
        return
    
    try:
        success = await empire_builder.create_server_structure(ctx.guild, ctx.channel)
        if not success:
            await ctx.send("❌ **CONSTRUCTION FAILED!** Check progress above for details.")
    except Exception as e:
        await ctx.send(f"❌ **CRITICAL FAILURE:** {str(e)}")

# ===== ECONOMY COMMANDS =====
@bot.command()
async def wealth(ctx, member: discord.Member = None):
    """Display massive wealth information"""
    target = member or ctx.author
    data = dark_economy.get_user_data(target.id)
    user_data = data[str(target.id)]
    
    embed = discord.Embed(
        title=f"💰 **{target.display_name}'s IMPERIAL TREASURY** 💰",
        color=0xFFD700
    )
    
    embed.add_field(name="💀 SOUL FRAGMENTS", value=f"`{user_data['soul_fragments']:,}`", inline=True)
    embed.add_field(name="🕯️ CURSED ESSENCE", value=f"`{user_data['cursed_essence']:,}`", inline=True)
    embed.add_field(name="⚰️ TOMBSTONE COINS", value=f"`{user_data['tombstone_coins']:,}`", inline=True)
    embed.add_field(name="👑 LORD'S BLOOD", value=f"`{user_data['lords_blood']:,}`", inline=True)
    embed.add_field(name="💎 VOID CRYSTALS", value=f"`{user_data['void_crystals']:,}`", inline=True)
    embed.add_field(name="🔮 DARK RANK", value=f"`{user_data['dark_rank']}`", inline=True)
    
    await ctx.send(embed=embed)

@bot.command()
async def daily(ctx):
    """Claim your imperial daily tribute"""
    data = dark_economy.get_user_data(ctx.author.id)
    user_id = str(ctx.author.id)
    user_data = data[user_id]
    
    now = datetime.now()
    
    if user_data["last_daily"]:
        last_date = datetime.fromisoformat(user_data["last_daily"])
        if (now - last_date).days < 1:
            await ctx.send("⏳ **You have already claimed your tribute today, mortal!**")
            return
    
    # Massive daily rewards
    base_reward = 1000
    streak_bonus = user_data["daily_streak"] * 50
    total_reward = base_reward + streak_bonus
    
    user_data["soul_fragments"] += total_reward
    user_data["cursed_essence"] += 500
    user_data["tombstone_coins"] += 2000
    user_data["daily_streak"] += 1
    user_data["total_earned"] += total_reward
    user_data["last_daily"] = now.isoformat()
    
    dark_economy.save_user_data(data)
    
    embed = discord.Embed(
        title="🌑 **IMPERIAL TRIBUTE COLLECTED!** 🌑",
        description=f"**{ctx.author.display_name}** has received their daily offering!",
        color=0x00FF00
    )
    
    embed.add_field(name="💀 SOUL FRAGMENTS", value=f"+{total_reward:,}", inline=True)
    embed.add_field(name="🕯️ CURSED ESSENCE", value="+500", inline=True)
    embed.add_field(name="⚰️ TOMBSTONE COINS", value="+2,000", inline=True)
    embed.add_field(name="🔥 STREAK BONUS", value=f"+{streak_bonus} (Streak: {user_data['daily_streak']})", inline=True)
    
    await ctx.send(embed=embed)

@bot.command()
async def leaderboard(ctx):
    """Show the wealth leaderboard"""
    leaderboard_data = dark_economy.get_leaderboard(10)
    
    if not leaderboard_data:
        await ctx.send("❌ **No economy data found!**")
        return
    
    embed = discord.Embed(
        title="🏆 **ATOMIC DARK EMPIRE - WEALTH LEADERBOARD** 🏆",
        description="Top 10 Richest Players in the Empire",
        color=0xFFD700
    )
    
    for i, (user_id, user_data) in enumerate(leaderboard_data, 1):
        user = bot.get_user(int(user_id))
        username = user.display_name if user else f"Unknown User ({user_id})"
        
        embed.add_field(
            name=f"{i}. {username}",
            value=f"💀 {user_data['soul_fragments']:,} Souls | 🔮 Lvl {user_data['level']}",
            inline=False
        )
    
    await ctx.send(embed=embed)

# ===== TEAM COMMANDS =====
@bot.command()
async def teams(ctx):
    """Show all available teams"""
    teams_data = elite_teams.get_teams_data()
    
    embed = discord.Embed(
        title="🎯 **ATOMIC DARK EMPIRE - ELITE TEAMS** 🎯",
        description="Available teams to join (First member becomes Leader!):",
        color=0x8B0000
    )
    
    for team_key, team_data in teams_data.items():
        member_count = len(team_data.get('members', []))
        has_leader = "✅" if team_data.get('leader') else "❌"
        slots = f"{member_count}/{team_data.get('max_members', 20)}"
        
        # Use safe access for description
        description = team_data.get('description', 'No description available')
        
        embed.add_field(
            name=f"{team_data['name']} {has_leader}",
            value=f"**Members:** {slots}\n**Use:** `!join {team_key}`\n{description}",
            inline=True
        )
    
    embed.set_footer(text="First member to join becomes the Team Leader automatically!")
    await ctx.send(embed=embed)

@bot.command()
async def join(ctx, team_name: str = None):
    """Join a team"""
    if not team_name:
        await ctx.send("❌ **Please specify a team name!**\nUsage: `!join [team-name]`\nUse `!teams` to see available teams.")
        return
    
    success, message = elite_teams.join_team(ctx.author.id, team_name.lower())
    
    if success:
        if message == "leader":
            embed = discord.Embed(
                title="👑 **YOU ARE NOW THE TEAM LEADER!** 👑",
                description=f"Congratulations {ctx.author.mention}! You are the first member and have become the **Team Leader**!\n\nYou can now accept other members using `!accept @member`",
                color=0x00FF00
            )
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"✅ **Join request sent!** Waiting for team leader approval.")
    else:
        await ctx.send(f"❌ **Error:** {message}")

@bot.command()
async def myteam(ctx):
    """Show your current team information"""
    teams_data = elite_teams.get_teams_data()
    user_id = str(ctx.author.id)
    
    user_team = None
    user_role = None
    
    for team_key, team_data in teams_data.items():
        if user_id == team_data.get('leader'):
            user_team = team_data
            user_role = "👑 Leader"
            break
        elif user_id in team_data.get('members', []):
            user_team = team_data
            user_role = "🩸 Member"
            break
    
    if not user_team:
        await ctx.send("❌ **You are not in any team!** Use `!teams` to see available teams.")
        return
    
    embed = discord.Embed(
        title=f"🎯 **YOUR TEAM: {user_team['name']}** 🎯",
        description=user_team.get('description', 'No description available'),
        color=user_team['color']
    )
    
    embed.add_field(name="**Your Role**", value=user_role, inline=True)
    embed.add_field(name="**Total Members**", value=f"{len(user_team['members'])}/{user_team.get('max_members', 20)}", inline=True)
    embed.add_field(name="**Team Vault**", value=f"{user_team.get('vault', 0):,} 💀", inline=True)
    
    if user_team.get('leader'):
        leader = ctx.guild.get_member(int(user_team['leader']))
        if leader:
            embed.add_field(name="**Team Leader**", value=leader.display_name, inline=True)
    
    if user_team.get('created_at'):
        created_date = datetime.fromisoformat(user_team['created_at'])
        embed.add_field(name="**Created**", value=created_date.strftime("%Y-%m-%d"), inline=True)
    
    await ctx.send(embed=embed)

@bot.command()
async def accept(ctx, member: discord.Member):
    """Accept a member into your team (Leader only)"""
    teams_data = elite_teams.get_teams_data()
    user_id = str(ctx.author.id)
    
    # Find user's team
    user_team_key = None
    for team_key, team_data in teams_data.items():
        if team_data.get('leader') == user_id:
            user_team_key = team_key
            break
    
    if not user_team_key:
        await ctx.send("❌ **You are not a team leader!**")
        return
    
    success, message = elite_teams.accept_member(ctx.author.id, member.id, user_team_key)
    
    if success:
        await ctx.send(f"✅ **{member.mention} has been accepted into {teams_data[user_team_key]['name']}!**")
    else:
        await ctx.send(f"❌ **Error:** {message}")

@bot.command()
async def leaveteam(ctx):
    """Leave your current team"""
    success, message = elite_teams.leave_team(ctx.author.id)
    
    if success:
        await ctx.send(f"✅ **{message}**")
    else:
        await ctx.send(f"❌ **Error:** {message}")

# ===== MARKET COMMANDS =====
@bot.command()
async def market(ctx):
    """View the black market"""
    approved_offers = black_market.get_approved_offers()
    
    if not approved_offers:
        await ctx.send("🛒 **No items available in the black market right now!**")
        return
    
    embed = discord.Embed(
        title="🛒 **ATOMIC DARK EMPIRE - BLACK MARKET** 🛒",
        description="Available items for purchase:",
        color=0x8B0000
    )
    
    for offer_id, offer in list(approved_offers.items())[:10]:
        embed.add_field(
            name=f"`{offer_id}` - {offer['item_name']}",
            value=f"**Price:** {offer['price']} 💀\n**Seller:** {offer['seller_name']}",
            inline=False
        )
    
    embed.set_footer(text="Use `!buy offer_id` to purchase an item")
    await ctx.send(embed=embed)

@bot.command()
async def sell(ctx, item_name: str, price: int):
    """Sell an item on the black market"""
    if price <= 0:
        await ctx.send("❌ **Price must be greater than 0!**")
        return
    
    offer_id, message = black_market.create_offer(
        ctx.author.id,
        ctx.author.display_name,
        item_name,
        price
    )
    
    if offer_id:
        await ctx.send(f"✅ **{message}**\n**Offer ID:** `{offer_id}`")
    else:
        await ctx.send(f"❌ **Error:** {message}")

@bot.command()
async def buy(ctx, offer_id: str):
    """Buy an item from the black market"""
    success, message = black_market.buy_item(
        offer_id,
        ctx.author.id,
        ctx.author.display_name
    )
    
    if success:
        await ctx.send(f"✅ **You bought `{message['item_name']}` for {message['price']} 💀!**")
    else:
        await ctx.send(f"❌ **Error:** {message}")

# ===== ADMIN COMMANDS =====
@bot.command()
@commands.has_permissions(administrator=True)
async def pending(ctx):
    """View pending market offers (Admin only)"""
    pending_offers = black_market.get_pending_offers()
    
    if not pending_offers:
        await ctx.send("✅ **No pending offers to approve!**")
        return
    
    embed = discord.Embed(
        title="🛒 **PENDING MARKET OFFERS** 🛒",
        description="Offers waiting for admin approval:",
        color=0xFFA500
    )
    
    for offer_id, offer in pending_offers.items():
        embed.add_field(
            name=f"`{offer_id}` - {offer['item_name']}",
            value=f"**Price:** {offer['price']} 💀\n**Seller:** {offer['seller_name']}\n**Use:** `!approve {offer_id}`",
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command()
@commands.has_permissions(administrator=True)
async def approve(ctx, offer_id: str):
    """Approve a market offer (Admin only)"""
    success, message = black_market.approve_offer(offer_id)
    
    if success:
        await ctx.send(f"✅ **{message}**")
    else:
        await ctx.send(f"❌ **Error:** {message}")

# ===== HELP COMMAND =====
@bot.command()
async def imperial_help(ctx):
    """Display massive help command"""
    embed = discord.Embed(
        title="🌑 **ATOMIC DARK EMPIRE - IMPERIAL COMMAND DATABASE** 🌑",
        description="All available commands for ruling the empire:",
        color=0x8B0000
    )
    
    embed.add_field(
        name="👑 **IMPERIAL COMMANDS**",
        value="""`!build_empire` - Construct the entire empire
`!confirm_imperial_decree` - Begin construction""",
        inline=False
    )
    
    embed.add_field(
        name="💰 **ECONOMY COMMANDS**",
        value="""`!wealth` - Display imperial treasury
`!daily` - Claim daily tribute
`!leaderboard` - Top 10 wealthiest""",
        inline=False
    )
    
    embed.add_field(
        name="🎯 **TEAM COMMANDS**",
        value="""`!teams` - List all elite teams
`!join team_name` - Request to join a team
`!myteam` - Display team info
`!accept @user` - Accept member (Leader only)
`!leaveteam` - Leave current team""",
        inline=False
    )
    
    embed.add_field(
        name="🛒 **MARKET COMMANDS**",
        value="""`!market` - View black market
`!sell item_name price` - List an item
`!buy offer_id` - Purchase an item""",
        inline=False
    )
    
    embed.add_field(
        name="⚡ **ADMIN COMMANDS**",
        value="""`!pending` - Review pending offers
`!approve offer_id` - Approve an offer""",
        inline=False
    )
    
    embed.set_footer(text="The ATOMIC DARK EMPIRE awaits your command!")
    await ctx.send(embed=embed)

# ===== ERROR HANDLING =====
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        embed = discord.Embed(
            title="❌ **UNKNOWN IMPERIAL COMMAND**",
            description="That command doesn't exist in our archives! Use `!imperial_help`",
            color=0xFF0000
        )
        await ctx.send(embed=embed)
    elif isinstance(error, commands.MissingPermissions):
        embed = discord.Embed(
            title="❌ **INSUFFICIENT AUTHORITY**",
            description="You lack the required permissions for this command!",
            color=0xFF0000
        )
        await ctx.send(embed=embed)
    elif isinstance(error, commands.MissingRequiredArgument):
        embed = discord.Embed(
            title="❌ **MISSING ARGUMENTS**",
            description="You're missing required arguments! Check `!imperial_help` for proper usage.",
            color=0xFF0000
        )
        await ctx.send(embed=embed)
    else:
        print(f"Imperial Error: {error}")

# ===== MASSIVE STARTUP =====
if __name__ == "__main__":
    print("🌑 INITIALIZING ATOMIC DARK EMPIRE...")
    print("⚡ Loading environment variables...")
    print(f"👑 Owner ID: {BOT_OWNER_ID}")
    print(f"💰 Prefix: {BOT_CONFIG['PREFIX']}")
    print("🎯 Preparing elite teams...")
    print("🛒 Activating black market...")
    print("🏗️ Empire builder ready...")
    print("🌑 ALL SYSTEMS OPERATIONAL - STARTING BOT...")
    
    try:
        bot.run(BOT_CONFIG["TOKEN"])
    except Exception as e:
        print(f"❌ CRITICAL FAILURE: {e}")