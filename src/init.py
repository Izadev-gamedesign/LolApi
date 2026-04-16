from dotenv import load_dotenv
load_dotenv()

import os
import requests

# startup api key
api_key = input('please enter your DEV API Key :3 ')
os_api_key = os.environ.get(api_key)







