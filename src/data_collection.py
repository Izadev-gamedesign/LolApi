import json
import pandas as pd
from match_list import get_match_list
from player_info import get_puuid, get_name_and_tag
import requests
from init import api_key

def fetch_match_details(match_id):
    """Fetch detailed match data from Riot API"""
    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{match_id}?api_key={api_key}"
    response = requests.get(url)
    return response.json()

def collect_player_data(nametag, num_matches=100):
    ''' EXAMPLE DATA'''
    if nametag == '401dmg#6969':
        # Load from example data
        import json
        import os
        file_path = os.path.join('data', 'example_data', '401dmg#6969_1_fetch.json')
        with open(file_path) as f:
            data = json.load(f)
        match_id = list(data.keys())[0]
        match_data = data[match_id]
        puuid = match_data['metadata']['participants'][-1]
        all_data = []
        for participant in match_data['info']['participants']:
            if participant['puuid'] == puuid:
                participant['match_id'] = match_id
                participant['gameDuration'] = match_data['info']['gameDuration']
                all_data.append(participant)
        return pd.DataFrame(all_data)
    
    puuid = get_puuid(gameName=nametag.split('#')[0], tagLine=nametag.split('#')[1], api_key=api_key)
    match_ids = get_match_list(count=num_matches, nametag=nametag)
    all_data = []
    
    for match_id in match_ids:
        try:
            match_data = fetch_match_details(match_id)
            for participant in match_data['info']['participants']:
                if participant['puuid'] == puuid:
                    participant['match_id'] = match_id
                    participant['gameDuration'] = match_data['info']['gameDuration']
                    all_data.append(participant)
        except Exception as e:
            print(f"Error fetching match {match_id}: {e}")
            continue
    
    return pd.DataFrame(all_data)