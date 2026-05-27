temp_puuid = "9Gn9_wTep-mYM6EvfGcJMq4OHmmvaddWttbpdpubfRHXJZH7mL-gX-yusgtw3IIsZacDCMwqYjCkQg"

import customtkinter
from player_info import get_profile, get_name_and_tag, get_puuid
import requests
from PIL import Image
import io
from init import api_key

#clear values before searching
profile_name = 'Unknown'
icon_id = '1'
profile_level = '1'

#pull profile image
response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png') #fetches icon from league website using icon id
profile_img = Image.open(io.BytesIO(response.content)) #opens fetched image 

def player_name_input_button_event():
    global player_name
    global profile_name
    global icon_id
    global profile_level
    global response
    global profile_img
    global profile_img_frame
    player_name = profile_name_input.get()

    #fetching player info
    puuid = get_puuid(gameName=player_name.split("#")[0], tagLine=player_name.split("#")[1], api_key=api_key) #fetches player id by name and tag with api key  
    prof_list = get_profile(puuid = puuid, api_key = api_key) #fetches player data by id with api key, uuid will be customizable later   
    icon_id = prof_list['profileIconId'] #gets profile icon id from array
    profile_level = prof_list['summonerLevel'] #gets summoner level from array
    #TODO TO JEST REDUNDANTNE MOŻEMY UŻYC player_name
    profile_name = get_name_and_tag(puuid = prof_list["puuid"], api_key= api_key) #gets profile name and tag from id

    #pull profile image
    response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png') #fetches icon from league website using icon id
    profile_img = Image.open(io.BytesIO(response.content)) #opens fetched image 

    #updating elements
    profile_name_label.configure(text=profile_name)
    profile_level_label.configure(text=f"Level {profile_level}")
    profile_img_frame = customtkinter.CTkImage(profile_img, size=[48,48]) #create a new image object for the updated icon
    profile_img_label.configure(image=profile_img_frame) #update profile image in the label
    profile_img_label.image = profile_img_frame

#main app window
app = customtkinter.CTk() #app initialization
app.minsize(600, 400) #app minimum size
app.resizable(width=True, height=True) #app dimensions
app.grid_columnconfigure([0,12], weight=0) #gui columns
app.grid_rowconfigure([0,5], weight=0) #gui rows

#player profile info loading
#puuid jest example, TODO: integracja puuid z profile search

#profile name input frame
profile_name_input_frame = customtkinter.CTkFrame(master = app, height = 52) #dimensions
profile_name_input_frame.grid(row = 1, column = 0, sticky="ew") #alignment in app

#player profile name input
profile_name_input = customtkinter.CTkEntry(profile_name_input_frame, width = 128, height = 32, placeholder_text="ex. JohnLeague#1234")
profile_name_input.pack(padx = 16)

#profile input find button
profile_name_input_button = customtkinter.CTkButton(profile_name_input_frame, width = 32, text= "find", command=player_name_input_button_event)
profile_name_input_button.pack(padx = 16)

#player profile image frame
profile_img_frame = customtkinter.CTkImage(profile_img, size=[48,48]) #loads profile image into a frame with 40x40 dimensions

#player profile frame
player_profile_frame = customtkinter.CTkFrame(master=app, height=52) #profile frame to display player info
player_profile_frame.grid(row=0, pady=(8, 16), column = 0, sticky="ew",) #profile frame padding and grid alignment

#display profile image
profile_img_label = customtkinter.CTkLabel(player_profile_frame, image = profile_img_frame, text = "") #loads actual image into the frame
profile_img_label.pack(side = "left", padx = 16, pady = 16, anchor="nw") #image alignment inside frame

#TODO display user name and tag 
profile_name_label = customtkinter.CTkLabel(player_profile_frame, text = profile_name)
profile_name_label.pack(pady=(8, 0), padx = 16, anchor = "nw")

#display user level
profile_level_label = customtkinter.CTkLabel(player_profile_frame, text = f"Level {profile_level}")
profile_level_label.pack(pady=(0, 8), padx = 16, anchor = "nw")



app.mainloop()