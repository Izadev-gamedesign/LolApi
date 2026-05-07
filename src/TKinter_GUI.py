import customtkinter
from player_info import get_profile
import requests

#main app window
app = customtkinter.CTk()
app.minsize(600, 400)
app.resizable(width=True, height=True)
app.grid_columnconfigure(5, weight=1)
app.grid_rowconfigure(5, weight=1)

#player profile image load
prof_list = get_profile()

icon_id = prof_list['profileIconId']
profile_level = prof_list['summonerLevel']
profile_img = customtkinter.CTkImage(requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png'), size=[40,40])

#player profile frame
player_profile_frame = customtkinter.CTkFrame(master=app, height=52)
player_profile_frame.grid(row=0, pady=(0, 10), columnspan=2, sticky="ew",)

app.mainloop()