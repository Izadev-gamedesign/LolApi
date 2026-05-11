import customtkinter
from player_info import get_profile
import requests
from PIL import Image
import io

#main app window
app = customtkinter.CTk()
app.minsize(600, 400)
app.resizable(width=True, height=True)
app.grid_columnconfigure(5, weight=1)
app.grid_rowconfigure(5, weight=1)

#player profile image load
#puuid jest example, TODO: integracja puuid z profile search

prof_list = get_profile(puuid='tPMK9yrVgQ_-4ZdfgqgXhx8eS-m0KYNvcmOYIJkToWzKcIeLzT3Mwqw-S8R5UKjdsu62p6m7PLL7_Q')  

icon_id = prof_list['profileIconId']
profile_level = prof_list['summonerLevel']
response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/10.18.1/img/profileicon/{icon_id}.png')
profile_img = Image.open(io.BytesIO(response.content))


profile_img_frame = customtkinter.CTkImage(profile_img, size=[40,40])

#player profile frame
player_profile_frame = customtkinter.CTkFrame(master=app, height=52)
player_profile_frame.grid(row=0, pady=(0, 10), columnspan=2, sticky="ew",)

#display profile image
profile_img_label = customtkinter.CTkLabel(player_profile_frame, image=profile_img_frame, text="")
profile_img_label.pack(side="left", padx=5, pady=5)

app.mainloop()