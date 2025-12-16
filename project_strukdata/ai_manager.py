import random
import json
import google.genai as genai 

from components import get_pokemon_species_data, get_evolution_chain_names

GEMINI_API_KEY = "AIzaSyBNKHZ-A9SOno5yeuotH...ONVxO3U"
client = genai.Client(api_key=GEMINI_API_KEY) 
model = "gemini-2.5-flash" 

POKEMON_LIST = [
    "Charmander", "Charmeleon", "Charizard", "Bulbasaur", "Ivysaur", "Venusaur", 
    "Squirtle", "Wartortle", "Blastoise", "Snorlax", "Dragonite", "Alakazam", 
    "Tyranitar", "Salamence", "Metagross", "Garchomp", "Lucario", "Cinderace", 
    "Dragapult", "Flutter Mane", "Iron Hands", "Ogerpon", "Chien-Pao", "Pikachu",
    "Meowscarada", "Skeledirge", "Quaquaval", "Pichu", "Raichu" 
]

def get_banned_evolution_names(pokemon_list: list) -> list:
    """
    Mengambil nama semua Pokémon yang berada dalam rantai evolusi dari 
    Pokémon yang sudah ada di daftar (agar tidak double).
    (Menggunakan Algoritma Rekursif/Tree Traversal dari components.py)
    """
    banned_names = set()
    for name in pokemon_list:
        species_data = get_pokemon_species_data(name.lower().strip()) 
        if not species_data:
            continue
            
        evolution_chain_url = species_data.get('evolution_chain', {}).get('url')
        if evolution_chain_url:
            chain_names = get_evolution_chain_names(evolution_chain_url) 
            
            for c_name in chain_names:
                banned_names.add(c_name)
    
    for name in pokemon_list:
        if name.title() in banned_names:
            banned_names.remove(name.title())
            
    return [name.title() for name in list(banned_names)]


def generate_optimized_team(theme: str = "", owned_pokemon: list = None) -> dict:
    """
    Mendapatkan tim Pokémon yang optimal (wajib 6 Pokémon) dari Gemini AI.
    Menggunakan mode JSON untuk output yang terstruktur.
    """
    owned_pokemon = [p.title() for p in (owned_pokemon or [])] 
    
    banned_evolution_names = get_banned_evolution_names(owned_pokemon)
    
    if owned_pokemon:
        owned_str = ", ".join(owned_pokemon)
        action = f"Selesaikan tim Pokémon yang terdiri dari *6* anggota pokemon. Anda sudah memiliki: *{owned_str}*. Cari {6 - len(owned_pokemon)} Pokémon pelengkap terbaik yang berasal dari Generasi 1-9."
    else:
        action = "Buatkan tim Pokémon yang optimal dan seimbang terdiri dari *6* anggota pokemon, sepenuhnya dari Generasi 1-9."
    
    theme_str = f"Tema/fokus tim yang diinginkan adalah: '{theme}'." if theme else "Tim harus seimbang (Balanced) dan kompetitif secara umum."
    
    if banned_evolution_names:
        filter_str = f"PENTING: Jangan masukkan Pokémon berikut atau bentuk evolusinya: {', '.join(banned_evolution_names)}. Pokémon yang sudah dimiliki TIDAK BOLEH muncul lagi."
    else:
        filter_str = ""
    
    prompt = f"""
    Anda adalah ahli strategi Pokémon. {action} {theme_str}
    Fokus pada sinergi tipe, kemampuan (Abilities), dan cakupan serangan (Coverage). {filter_str}
    Output harus berupa JSON MURNI dengan format berikut, berisi tepat 6 Pokémon, termasuk yang sudah dimiliki:
    """

    try:
        response_schema = {
            "type": "object",
            "properties": {
                "team": {"type": "array", "items": {"type": "string"}, "description": "Daftar tepat 6 nama Pokémon yang membentuk tim."},
                "reason": {"type": "string", "description": "Penjelasan singkat (maksimal 3 kalimat) mengenai strategi tim dan mengapa Pokémon yang dipilih melengkapi tim."}
            },
            "required": ["team", "reason"]
        }
        
        response = client.models.generate_content(
            model=model,
            contents=prompt, 
            config=dict(
                response_mime_type="application/json",
                response_schema=response_schema
            )
        )
        
        return json.loads(response.text)

    except Exception as e:
        print(f"Gemini API Error: {e}")
        return {
            "team": ["Pikachu", "Snorlax", "Dragonite", "Venusaur", "Blastoise", "Charizard"],
            "reason": "Gagal menghasilkan tim dari AI. Tim fallback acak (starter Kanto) ditampilkan. Periksa kunci API Gemini Anda."
        }

def generate_strategy_guide(topic: str, level: str) -> str:
    """
    Menghasilkan panduan strategi berdasarkan topik dan level pemain menggunakan Gemini AI.
    """
    print(f"Generating strategy guide for topic: {topic}, level: {level}...")
    
    prompt = f""" Anda adalah pelatih dan ahli strategi Pokémon yang berpengalaman. 
    Buatkan panduan strategi terperinci dan mudah dipahami tentang topik: **{topic}**.
    
    Target audiens: **Pemain {level}**.
    Panduan harus menggunakan format Markdown yang rapi (gunakan heading, list, dan bold) dan mencakup:
    1. Pengenalan singkat topik.
    2. Konsep kunci yang harus diketahui.
    3. Contoh Pokémon atau tim yang relevan.
    4. Tips praktis untuk implementasi dalam pertempuran.
    Pastikan konten berbobot dan relevan dengan lingkungan kompetitif Pokémon terbaru.
    """
    
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return response.text
        
    except Exception as e:
        print(f"Gemini Strategy Error: {e}")
        return "Gagal menghubungi AI. Strategi dasar ditampilkan sebagai fallback. **Periksa konfigurasi Gemini API Anda.**"

def generate_synergy_combo(team_list: list) -> str:
    """
    Menganalisis dan menyoroti sinergi dan kombo terbaik dari daftar Pokémon menggunakan Gemini AI.
    """
    if not team_list:
        return "Tim kosong. Tambahkan Pokémon ke Deck Tersimpan Anda untuk menganalisis sinergi."

    team_names = [p.title() for p in team_list]
    team_str = ", ".join(team_names)
    
    prompt = f"""
    Anda adalah analis Pokémon. Berikan laporan analisis sinergi dan kombo terbaik dari daftar Pokémon berikut: {team_str}.
    Fokuskan pada:
    1. **Sinergi Tipe:** Bagaimana kelemahan satu Pokémon ditutup oleh yang lain (misalnya, Ground immunity vs Electric weakness).
    2. **Kombo Ability/Move:** Kombo kuat dalam VGC/Double Battles (misalnya, Tailwind, Intimidate stacking, Perish Trap).
    Berikan analisis terperinci, menggunakan nama Pokémon dalam bold, dalam format Markdown yang rapi.
    """
    
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return "### 💡 Analisis Sinergi Tim (Gemini AI)\n\n" + response.text
        
    except Exception as e:
        print(f"Gemini Synergy Error: {e}")
        return "Gagal menganalisis sinergi menggunakan Gemini AI. Coba lagi atau periksa konfigurasi API."

def generate_pokemon_build(pokemon_name: str) -> dict:
    """
    Menghasilkan set build kompetitif terbaru (Smogon/VGC-style) untuk Pokémon tertentu menggunakan Gemini AI.
    Menggunakan mode JSON untuk output yang terstruktur.
    """
    name_title = pokemon_name.title()
    
    prompt = f"""
    Anda adalah ahli strategi Pokémon. Buatkan set build kompetitif terbaru (Smogon/VGC-style) untuk Pokémon **{name_title}**.
    
    Fokus pada: set paling populer di metagame saat ini.
    
    Output harus berupa JSON MURNI dengan format dan detail berikut:
    """
    
    try:
        response_schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "Role": {"type": "string", "description": "Peran di tim (misal: Physical Sweeper, Hazard Setter)."},
                "Item": {"type": "string", "description": "Item paling sering digunakan (misal: Choice Scarf, Leftovers)."},
                "Ability": {"type": "string", "description": "Ability terbaik untuk kompetisi."},
                "Moveset": {"type": "array", "items": {"type": "string"}, "description": "4 move utama."},
                "EV_Spread": {"type": "string", "description": "Pembagian Effort Value (misal: 252 Atk / 4 Def / 252 Spe)."},
                "Nature": {"type": "string", "description": "Nature terbaik (misal: Jolly, Modest)."},
                "Strategy": {"type": "string", "description": "Penjelasan singkat (maksimal 3 kalimat) tentang cara menggunakan build ini secara efektif."}
            },
            "required": ["name", "Role", "Item", "Ability", "Moveset", "EV_Spread", "Nature", "Strategy"]
        }
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=dict(
                response_mime_type="application/json",
                response_schema=response_schema
            )
        )
        
        return json.loads(response.text)
        
    except Exception as e:
        print(f"Gemini Build Error: {e}")
        return {
            "name": name_title,
            "Role": "Fallback Generalist",
            "Item": "Leftovers",
            "Ability": "Ability Alami Pokémon",
            "Moveset": ["Pound", "Growl", "Defense Curl", "Random Move"],
            "EV_Spread": "252 HP / 252 di Stat Tertinggi",
            "Nature": "Modest/Adamant",
            "Strategy": "Gagal mendapatkan build spesifik dari AI. Ini adalah set dasar. Periksa konfigurasi API."
        }