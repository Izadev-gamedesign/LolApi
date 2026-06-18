from dotenv import load_dotenv
load_dotenv()
import requests

# DEV API KEY, RATE LIMIT 20 PER 1 SECOND, 100 PER 2 MINUTES
api_key="RGAPI-67895e9c-5561-40c3-a0ea-5a1fccfb8015"

patch_call = requests.get(url='https://ddragon.leagueoflegends.com/api/versions.json')
live_patch = patch_call.json()[0]

