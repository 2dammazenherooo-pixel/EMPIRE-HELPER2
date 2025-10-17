import discord
from discord.ext import commands
import json

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def pending(self, ctx):
        """View all pending market offers (Admin only)"""
        try:
            with open("data/market.json", 'r') as f:
                market_data = json.load(f)
        except:
            await ctx.send("❌ Market data not found!")
            return
        
        pending_offers = {k: v for k, v in market_data["offers"].items() if v["status"] == "waiting_admin"}
        
        if not pending_offers:
            await ctx.send("✅ No pending offers to approve!")
            return
        
        embed = discord.Embed(
            title="🛒 Pending Market Offers - Waiting Approval",
            color=0xFFA500
        )
        
        for offer_id, offer in pending_offers.items():
            seller = self.bot.get_user(offer["seller_id"])
            seller_name = seller.display_name if seller else "Unknown User"
            
            embed.add_field(
                name=f"`{offer_id}` - {offer['item_name']}",
                value=f"**Price:** {offer['price']} 💀\n**Seller:** {seller_name}\n**Use:** `!approve {offer_id}`",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def approve(self, ctx, offer_id: str):
        """Approve a sell offer (Admin only)"""
        try:
            with open("data/market.json", 'r') as f:
                market_data = json.load(f)
        except:
            await ctx.send("❌ Market data not found!")
            return
        
        if offer_id not in market_data["offers"]:
            await ctx.send("❌ Offer not found!")
            return
        
        market_data["offers"][offer_id]["status"] = "approved"
        
        with open("data/market.json", 'w') as f:
            json.dump(market_data, f, indent=4)
        
        # Notify seller
        offer = market_data["offers"][offer_id]
        seller = self.bot.get_user(offer["seller_id"])
        if seller:
            await seller.send(f"✅ Your sell offer for `{offer['item_name']}` has been approved! It's now available in the market.")
        
        await ctx.send(f"✅ Offer `{offer_id}` has been approved!")
    
    @commands.command()
    @commands.is_owner()
    async def give(self, ctx, member: discord.Member, amount: int, currency: str = "soul_fragments"):
        """Give currency to a player (Owner only) - INFINITE BALANCE"""
        valid_currencies = ["soul_fragments", "cursed_essence", "tombstone_coins", "lords_blood", "void_crystals"]
        
        if currency not in valid_currencies:
            await ctx.send(f"❌ Invalid currency! Available: {', '.join(valid_currencies)}")
            return
        
        if amount <= 0:
            await ctx.send("❌ Amount must be positive!")
            return
        
        try:
            with open("data/economy.json", 'r') as f:
                economy_data = json.load(f)
        except:
            economy_data = {}
        
        user_id = str(member.id)
        if user_id not in economy_data:
            economy_data[user_id] = {
                "soul_fragments": 0, "cursed_essence": 0, "tombstone_coins": 0,
                "lords_blood": 0, "void_crystals": 0, "dark_xp": 0, "level": 1
            }
        
        # OWNER HAS INFINITE BALANCE - No cost to give
        economy_data[user_id][currency] += amount
        
        with open("data/economy.json", 'w') as f:
            json.dump(economy_data, f, indent=4)
        
        currency_emoji = {
            "soul_fragments": "💀",
            "cursed_essence": "🕯️", 
            "tombstone_coins": "⚰️",
            "lords_blood": "👑",
            "void_crystals": "💎"
        }
        
        await ctx.send(f"✅ Given {amount} {currency_emoji.get(currency, '')} {currency.replace('_', ' ').title()} to {member.mention}!")
    
    @commands.command()
    @commands.is_owner()
    async def setbalance(self, ctx, member: discord.Member, amount: int, currency: str = "soul_fragments"):
        """Set a player's balance to specific amount (Owner only)"""
        valid_currencies = ["soul_fragments", "cursed_essence", "tombstone_coins", "lords_blood", "void_crystals"]
        
        if currency not in valid_currencies:
            await ctx.send(f"❌ Invalid currency! Available: {', '.join(valid_currencies)}")
            return
        
        if amount < 0:
            await ctx.send("❌ Amount cannot be negative!")
            return
        
        try:
            with open("data/economy.json", 'r') as f:
                economy_data = json.load(f)
        except:
            economy_data = {}
        
        user_id = str(member.id)
        if user_id not in economy_data:
            economy_data[user_id] = {
                "soul_fragments": 0, "cursed_essence": 0, "tombstone_coins": 0,
                "lords_blood": 0, "void_crystals": 0, "dark_xp": 0, "level": 1
            }
        
        economy_data[user_id][currency] = amount
        
        with open("data/economy.json", 'w') as f:
            json.dump(economy_data, f, indent=4)
        
        currency_emoji = {
            "soul_fragments": "💀",
            "cursed_essence": "🕯️", 
            "tombstone_coins": "⚰️",
            "lords_blood": "👑",
            "void_crystals": "💎"
        }
        
        await ctx.send(f"✅ Set {member.mention}'s {currency.replace('_', ' ').title()} to {amount} {currency_emoji.get(currency, '')}!")

async def setup(bot):
    await bot.add_cog(Admin(bot))