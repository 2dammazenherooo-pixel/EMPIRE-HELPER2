import json
import os
from datetime import datetime
from config import TEAMS, MAX_TEAM_MEMBERS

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