temp_api_key = "RGAPI-2a763807-7c55-4b1b-8991-e61d7be1e92b" #TODO w finalnym projekcie api nie może być na sztywno
temp_puuid = "9Gn9_wTep-mYM6EvfGcJMq4OHmmvaddWttbpdpubfRHXJZH7mL-gX-yusgtw3IIsZacDCMwqYjCkQg"

import customtkinter
from player_info import get_profile
import requests
from PIL import Image
import io

#main app window
app = customtkinter.CTk() #app initialization
app.minsize(600, 400) #app minimum size
app.resizable(width=True, height=True) #app dimensions
app.grid_columnconfigure(5, weight=1) #gui columns
app.grid_rowconfigure(5, weight=1) #gui rows

#player profile info loading
#puuid jest example, TODO: integracja puuid z profile search
prof_list = get_profile(puuid=temp_puuid, api_key=temp_api_key) #fetches player data by id with api key, uuid will be customizable later   
print(prof_list)
icon_id = prof_list['profileIconId'] #gets profile icon id from array
profile_level = prof_list['summonerLevel'] #gets summoner level from array
response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png') #fetches icon from league website using icon id
profile_img = Image.open(io.BytesIO(response.content)) #opens fetched image 


profile_img_frame = customtkinter.CTkImage(profile_img, size=[40,40]) #loads profile image into a frame with 40x40 dimensions

#player profile frame
player_profile_frame = customtkinter.CTkFrame(master=app, height=52) #profile frame to display player info
player_profile_frame.grid(row=0, pady=(0, 10), columnspan=2, sticky="ew",) #profile frame padding and grid alignment

#display profile image
profile_img_label = customtkinter.CTkLabel(player_profile_frame, image=profile_img_frame, text="") #loads actual image into the frame
profile_img_label.pack(side="left", padx=5, pady=5) #image alignment inside frame

#display user level
profile_level_label = customtkinter.CTkLabel(player_profile_frame, text= profile_level).pack(pady=10)

app.mainloop()