import json
import os
from datetime import datetime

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
    
    def add_currency(self, user_id, currency_type, amount):
        """Add currency to user"""
        data = self.get_user_data(user_id)
        user_id_str = str(user_id)
        
        if currency_type in data[user_id_str]:
            data[user_id_str][currency_type] += amount
            data[user_id_str]["total_earned"] += amount
        
        self.save_user_data(data)
    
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