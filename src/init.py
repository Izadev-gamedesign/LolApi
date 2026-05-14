from dotenv import load_dotenv
load_dotenv()

import os
api_key = os.environ.get('RIOT_API_KEY')

print(f"Loaded API Key: {api_key}")

