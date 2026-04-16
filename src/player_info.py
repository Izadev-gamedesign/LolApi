import requests

# PUUID po GameName i TagLine (Name#TagLine)

def get_puuid(gameName = None, tagLine = None, api_key = None):
    link = f'https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{gameName}/{tagLine}?api_key={api_key}'

    response = requests.get(link)
    return response.json()['puuid']

# GameName i TagLine po PUUID

def get_name_and_tag(puuid = None, api_key = None):
    link = f'https://europe.api.riotgames.com/riot/account/v1/accounts/by-puuid/{puuid}?api_key={api_key}'

    response = requests.get(link)

    gameName = response.json()['gameName']
    tagLine = response.json()['tagLine']

    return f'{gameName}#{tagLine}'


