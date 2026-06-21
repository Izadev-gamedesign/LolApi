from init import api_key
from player_info import get_puuid
import requests

def get_champion_masteries(nametag=None):
    puuid = get_puuid(gameName=nametag.split('#')[0], tagLine=nametag.split('#')[1], api_key=api_key)
    link = f'https://eun1.api.riotgames.com/lol/champion-mastery/v4/champion-masteries/by-puuid/{puuid}?api_key={api_key}'
    response = requests.get(link)
    masteries_response = response.json()

    return masteries_response[:3]

