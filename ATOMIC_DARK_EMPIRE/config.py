import os
from dotenv import load_dotenv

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