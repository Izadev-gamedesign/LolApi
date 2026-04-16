from init import api_key
from player_info import get_puuid, get_name_and_tag
import requests

def get_match_list(count=None, nametag=None):
    puuid = get_puuid(gameName=nametag.split('#')[0], tagLine=nametag.split('#')[1], api_key=api_key)
    link = f'https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count={count}&api_key={api_key}'
    response = requests.get(link)
    response_fin = response.json()
    for i in response_fin:
        print(i)
    print(get_name_and_tag(puuid=puuid, api_key=api_key))
    return f'{response_fin}'

count = input('How many matches? ')
nametag = input('Please enter your Riot ID :3 (GameName#TagLine): ')
get_match_list(count = count, nametag = nametag)

