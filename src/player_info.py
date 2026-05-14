import requests
import os
api_key = os.environ.get('RIOT_API_KEY')
# PUUID po GameName i TagLine (Name#TagLine)

def get_puuid(gameName = None, tagLine = None, api_key = api_key):
    link = f'https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{gameName}/{tagLine}?api_key={api_key}'

    response = requests.get(link)
    data = response.json()
    if 'puuid' not in data:
        raise ValueError(f"Failed to get puuid for {gameName}#{tagLine}: {data}")
    return data['puuid']

# GameName i TagLine po PUUID

def get_name_and_tag(puuid = None, api_key = api_key):
    link = f'https://europe.api.riotgames.com/riot/account/v1/accounts/by-puuid/{puuid}?api_key={api_key}'

    response = requests.get(link)

    gameName = response.json()['gameName']
    tagLine = response.json()['tagLine']

    return f'{gameName}#{tagLine}'

#żeby dostać puuid użyj get_puuid()
def get_profile(puuid= None, api_key= api_key):
  link = f'https://eun1.api.riotgames.com/lol/summoner/v4/summoners/by-puuid/{puuid}?api_key={api_key}'
  response = requests.get(link)
  return response.json()


#prof_list = get_profile(puuid="tPMK9yrVgQ_-4ZdfgqgXhx8eS-m0KYNvcmOYIJkToWzKcIeLzT3Mwqw-S8R5UKjdsu62p6m7PLL7_Q", api_key="RGAPI-8053ed85-5079-439d-96a3-1b36f672918a")
#print(prof_list)
# 
# icon_id = prof_list['profileIconId']
# profile_level = prof_list['summonerLevel']
# profile_img = requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png')
