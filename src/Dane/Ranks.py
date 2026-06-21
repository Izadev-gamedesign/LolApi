from init import api_key
from player_info import get_puuid
import requests

def get_player_rank(nametag=None):
    puuid = get_puuid(gameName=nametag.split('#')[0], tagLine=nametag.split('#')[1], api_key=api_key)
    link = f'https://eun1.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}?api_key={api_key}'
    response = requests.get(link)
    rank_response = response.json()

    for entry in rank_response:
        if entry.get("queueType") == "RANKED_SOLO_5x5":
            return entry

    return "Error"