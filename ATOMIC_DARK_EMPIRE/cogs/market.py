import json
import os
import random
from datetime import datetime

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