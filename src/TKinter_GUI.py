#temp_puuid = "9Gn9_wTep-mYM6EvfGcJMq4OHmmvaddWttbpdpubfRHXJZH7mL-gX-yusgtw3IIsZacDCMwqYjCkQg"

import customtkinter
from player_info import get_profile, get_name_and_tag, get_puuid
from match_list import get_match_list
from data_collection import fetch_match_details
from feature_engineering import create_features
from playstyle_classifier import predict_playstyle
import requests
from PIL import Image
import io
from pathlib import Path
import pandas as pd
import joblib
from init import api_key
from init import live_patch

#gui colors
offwhite = '#ECEBE4'
darkframe = '#2B2D32'
mainblue = '#7DA6E3'
offblack = '#212227'
emptyitemgray = "#42424E"

# Load models from project root
project_root = Path(__file__).resolve().parents[1]
economy_model = joblib.load(project_root / 'models' / 'economy_efficiency_model.pkl')
economy_scaler = joblib.load(project_root / 'models' / 'economy_efficiency_scaler.pkl')
map_model = joblib.load(project_root / 'models' / 'map_presence_model.pkl')
map_scaler = joblib.load(project_root / 'models' / 'map_presence_scaler.pkl')
agg_model = joblib.load(project_root / 'models' / 'aggressiveness_model.pkl')
agg_scaler = joblib.load(project_root / 'models' / 'aggressiveness_scaler.pkl')

#clear values before searching
username_untagged = 'Unknown'
tag_separator = '#'
user_tag = '----'
icon_id = '1'
profile_level = '1'

#pull profile image
response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/{live_patch}/img/profileicon/{icon_id}.png') #fetches icon from league website using icon id
profile_img = Image.open(io.BytesIO(response.content)) #opens fetched image 

player_name_cache = {}

#function to change puuid into display friendly name
def resolve_player_display_name(participant, searched_puuid, searched_display_name=None):
    if participant.get('puuid') == searched_puuid and searched_display_name:
        return searched_display_name

    if participant.get('summonerName') and participant.get('tagLine'):
        return f"{participant['summonerName']}#{participant['tagLine']}"

    puuid = participant.get('puuid')
    if not puuid:
        return participant.get('summonerName') or 'Unknown'

    if puuid in player_name_cache:
        return player_name_cache[puuid]

    try:
        display_name = get_name_and_tag(puuid=puuid, api_key=api_key)
    except Exception:
        display_name = participant.get('summonerName') or 'Unknown'

    player_name_cache[puuid] = display_name
    return display_name

#function to generate labels for each match participant and add them to a frame
def create_player_label(parent, participant, searched_puuid, searched_display_name=None):
    kda = (participant.get('kills', 0) + participant.get('assists', 0)) / (participant.get('deaths', 0) + 1)
    champion = participant.get('championName', '')
    name = resolve_player_display_name(participant, searched_puuid, searched_display_name=searched_display_name)
    text = f"{name} ({champion}) {participant.get('kills', 0)}/{participant.get('deaths', 0)}/{participant.get('assists', 0)} KDA {kda:.2f}"
    font = customtkinter.CTkFont(size=12, weight='bold') if participant.get('puuid') == searched_puuid else customtkinter.CTkFont(size=12)
    return customtkinter.CTkLabel(parent, text=text, anchor='w', justify='left', font=font, text_color=offwhite)

#function to check if match is ranked
def is_ranked_match(match_data):
    if not match_data or 'info' not in match_data:
        return False

    info = match_data['info']
    queue_type = str(info.get('queueType', '')).upper()
    queue_id = info.get('queueId')

    if 'RANKED' in queue_type:
        return True
    return queue_id in {420, 440}



#function to display match data
def build_match_frames(match_ids, searched_puuid, searched_display_name=None):
    clear_match_list()
    if not match_ids:
        msg = customtkinter.CTkLabel(match_list_scroll, text='No recent matches found.', anchor='w')
        msg.grid(row=0, column=0, padx=8, pady=8, sticky='ew')
        return

    match_rows = []
    ranked_count = 0

    #loop to load matches
    for match_id in match_ids:
        if ranked_count >= 10: #does not load more than 10 matches at a time
            break

        try:
            match_data = fetch_match_details(match_id)
        except Exception as e:
            error_frame = customtkinter.CTkFrame(match_list_scroll, fg_color='transparent', border_width=1, border_color='#444')
            error_frame.grid(row=ranked_count, column=0, padx=8, pady=8, sticky='ew')
            error_label = customtkinter.CTkLabel(error_frame, text=f"Match failed to load: {match_id} — {e}", anchor='w', justify='left')
            error_label.pack(padx=8, pady=8, fill='x')
            continue

        if not is_ranked_match(match_data): #skips over casual games
            continue

        #gets all participants of the match
        participants = match_data.get('info', {}).get('participants', [])
        searched_player = next((p for p in participants if p.get('puuid') == searched_puuid), None) #compares with inputted puuid to look for player
        match_result = 'Unknown'

        #gets result of match if searched player is found
        if searched_player is not None:
            match_result = 'Victory' if searched_player.get('win') else 'Defeat'
            player_data = searched_player.copy() #gets data of player during match
            player_data['match_id'] = match_id
            player_data['gameDuration'] = match_data.get('info', {}).get('gameDuration', 0)
            match_rows.append(player_data)

        match_color = '#2E4135' if match_result == 'Victory' else '#4E1F2A'
        match_border_color = '#63BD71' if match_result == 'Victory' else '#EB4E72'
        match_frame = customtkinter.CTkFrame(match_list_scroll, fg_color=match_color, border_width=1, border_color = match_border_color)
        match_frame.grid(row=ranked_count, column=0, padx=8, pady=8, sticky='ew', columnspan = 2)
        match_frame.grid_columnconfigure(0, weight = 1)


        #displays victory or loss
        result_text_color = match_border_color
        result_text = match_result
        result_label = customtkinter.CTkLabel(match_frame, text=result_text, font=customtkinter.CTkFont(size=16, weight='bold'), anchor='w', text_color=result_text_color)
        result_label.grid(row=0, column=0, padx=16, pady=(8, 4), sticky='ew')

        #displays details like match id and index from newest to oldest
        technical_details_text = f"Match {ranked_count + 1}: {match_id}"
        technical_details_label = customtkinter.CTkLabel(match_frame, text= technical_details_text, font=customtkinter.CTkFont(size=16), anchor='w', text_color=offwhite)
        technical_details_label.grid(row=0, column=1, padx=16, pady=(8, 4), sticky='ew')

        #frame with player data for match
        #TODO played character and item icons
        searched_player_performance_frame = customtkinter.CTkFrame(match_frame, fg_color='transparent')
        searched_player_performance_frame.grid(row = 1, column = 0, padx = 16, pady = 16, sticky = 'ew', columnspan = 2)
        
        #getting champion name played in match
        match_champion_name = searched_player.get('championName', '')
        match_champion_level = searched_player.get('champLevel', '')

        #getting kda from match
        #match_own_kda_ratio = round((searched_player.get('kills', 0) + searched_player.get('assists', 0)) / (searched_player.get('deaths', 0) + 1), 2)
        match_own_kda = f'{searched_player.get('kills', 0)}/{searched_player.get('deaths', 0)}/{searched_player.get('assists', 0)}'

        searched_player_item_list_frame = customtkinter.CTkFrame(match_frame, fg_color='transparent')
        searched_player_item_list_frame.grid(row=2, column=0, padx=16, pady=(0,16), columnspan=7, sticky="w")

        #pulling item img files
        item_0 = searched_player.get('item0')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_0}.png')
            item_img_0 = Image.open(io.BytesIO(response.content))
            item_icon_0 = customtkinter.CTkImage(item_img_0, size=[24, 24])
            item_icon_label_0 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_0, text = "")
            item_icon_label_0.grid(row=1, column=0, sticky="ew", padx=(0,4))
        except:
            item_icon_label_0 = customtkinter.CTkLabel(searched_player_performance_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_0.grid(row=1, column=0, sticky="ew", padx=(0,4))

        item_1 = searched_player.get('item1')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_1}.png')
            item_img_1 = Image.open(io.BytesIO(response.content))
            item_icon_1 = customtkinter.CTkImage(item_img_1, size=[24, 24])
            item_icon_label_1 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_1, text = "")
            item_icon_label_1.grid(row=1, column=1, sticky="ew", padx=4)
        except:
            item_icon_label_1 = customtkinter.CTkLabel(searched_player_item_list_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_1.grid(row=1, column=1, sticky="ew", padx=4)

        item_2 = searched_player.get('item2')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_2}.png')
            item_img_2 = Image.open(io.BytesIO(response.content))
            item_icon_2 = customtkinter.CTkImage(item_img_2, size=[24, 24])
            item_icon_label_2 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_2, text = "")
            item_icon_label_2.grid(row=1, column=2, sticky="ew", padx=4)
        except:
            item_icon_label_2 = customtkinter.CTkLabel(searched_player_item_list_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_2.grid(row=1, column=2, sticky="ew", padx=4)

        item_3 = searched_player.get('item3')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_3}.png')
            item_img_3 = Image.open(io.BytesIO(response.content))
            item_icon_3 = customtkinter.CTkImage(item_img_3, size=[24, 24])
            item_icon_label_3 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_3, text = "")
            item_icon_label_3.grid(row=1, column=3, sticky="ew", padx=4)
        except:
            item_icon_label_3 = customtkinter.CTkLabel(searched_player_item_list_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_3.grid(row=1, column=3, sticky="ew", padx=4)


        item_4 = searched_player.get('item4')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_4}.png')
            item_img_4 = Image.open(io.BytesIO(response.content))
            item_icon_4 = customtkinter.CTkImage(item_img_4, size=[24, 24])
            item_icon_label_4 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_4, text = "")
            item_icon_label_4.grid(row=1, column=4, sticky="ew", padx=4)
        except:
            item_icon_label_4 = customtkinter.CTkLabel(searched_player_item_list_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_4.grid(row=1, column=4, sticky="ew", padx=4)

        item_5 = searched_player.get('item5')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_5}.png')
            item_img_5 = Image.open(io.BytesIO(response.content))
            item_icon_5 = customtkinter.CTkImage(item_img_5, size=[24, 24])
            item_icon_label_5 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_5, text = "")
            item_icon_label_5.grid(row=1, column=5, sticky="ew", padx=4)
        except:
            item_icon_label_5 = customtkinter.CTkLabel(searched_player_item_list_frame, text = "", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_5.grid(row=1, column=5, sticky="ew", padx=4)

        item_6 = searched_player.get('item6')
        try:
            response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/item/{item_6}.png')
            item_img_6 = Image.open(io.BytesIO(response.content))
            item_icon_6 = customtkinter.CTkImage(item_img_6, size=[24, 24])
            item_icon_label_6 = customtkinter.CTkLabel(searched_player_item_list_frame, image = item_icon_6, text = "")
            item_icon_label_6.grid(row=1, column=6, sticky="ew", padx=4)
        except:
            item_icon_label_6 = customtkinter.CTkLabel(searched_player_item_list_frame, text="", width=24, height=24, fg_color=emptyitemgray)
            item_icon_label_6.grid(row=1, column=6, sticky="ew", padx=4)




        #pulling picked champion icon
        response = requests.get(f'https://ddragon.leagueoflegends.com/cdn/{live_patch}/img/champion/{match_champion_name}.png') #fetches icon from league website using icon id
        match_champion_img = Image.open(io.BytesIO(response.content))

        match_champion_icon = customtkinter.CTkImage(match_champion_img, size=[40, 40])

        #picked champion icon
        match_champion_icon_label = customtkinter.CTkLabel(searched_player_performance_frame, image = match_champion_icon, text = "") #loads actual image into the frame
        match_champion_icon_label.grid(row=0, column=0, sticky="ew") #image alignment inside frame

        #picked champion level
        match_champion_level_label = customtkinter.CTkLabel(searched_player_performance_frame, text=match_champion_level, fg_color=darkframe, text_color=offwhite, font=customtkinter.CTkFont(size=12))
        match_champion_level_label.grid(row=0, column=0, sticky='sew')
        match_champion_level_label.place(x=24, y=16)
        
        #picked champion name
        match_champion_name_label = customtkinter.CTkLabel(searched_player_performance_frame, text = match_champion_name, font=customtkinter.CTkFont(size=24, weight='bold'), text_color=offwhite, padx=16)
        match_champion_name_label.grid(row = 0, column = 1, sticky='ew')

        #players own kda per match
        match_own_kda_label = customtkinter.CTkLabel(searched_player_performance_frame, text = match_own_kda, font=customtkinter.CTkFont(size=24), anchor='w', text_color=offwhite)
        match_own_kda_label.grid(row = 0, column = 2, sticky="ew")

        #TODO move this section into match details somehow
        teams_frame = customtkinter.CTkFrame(match_frame, fg_color='transparent')
        teams_frame.grid(row=4, column=0, padx=16, pady=4, sticky='ew', columnspan = 2)
        teams_frame.grid_columnconfigure((0, 1), weight=1)

        team_100 = [p for p in participants if p.get('teamId') == 100]
        team_200 = [p for p in participants if p.get('teamId') == 200]

        left_frame = customtkinter.CTkFrame(teams_frame, fg_color='transparent')
        right_frame = customtkinter.CTkFrame(teams_frame, fg_color='transparent')
        left_frame.grid(row=0, column=0, padx=(0, 8), sticky='nsew')
        right_frame.grid(row=0, column=1, padx=(8, 0), sticky='nsew')

        for participant in team_100:
            create_player_label(left_frame, participant, searched_puuid, searched_display_name=searched_display_name).pack(anchor='w', pady=2)

        for participant in team_200:
            create_player_label(right_frame, participant, searched_puuid, searched_display_name=searched_display_name).pack(anchor='w', pady=2)
        #end of section 


        tags_frame = customtkinter.CTkFrame(match_frame, fg_color='transparent')
        tags_frame.grid(row=3, column=0, padx=16, pady=(4, 8), sticky='ew', columnspan=2)
        tags_frame.grid_columnconfigure(0, weight=1)

        tags_label = customtkinter.CTkLabel(tags_frame, text='Tags: loading...', anchor='w', justify='left', text_color='white')
        tags_label.grid(row=0, column=0, sticky='ew')

        match_frame.tags_label = tags_label
        ranked_count += 1

        if ranked_count == 0:
            msg = customtkinter.CTkLabel(match_list_scroll, text='No ranked matches found in the most recent games.', anchor='w')
            msg.grid(row=0, column=0, padx=8, pady=8, sticky='ew')

        #builds tags for searched player in each match
        raw_player_data = pd.DataFrame(match_rows)

        raw_player_data = pd.DataFrame(match_rows)
        tags_by_match = {}
        if not raw_player_data.empty:
            features = create_features(raw_player_data)
            predictions = predict_playstyle(
                features,
                economy_model,
                economy_scaler,
                map_model,
                map_scaler,
                agg_model,
                agg_scaler,
                confidence_threshold=0.3
            )

            if not predictions.empty:
                for match_id, group in predictions.groupby('match_id'):
                    tags_by_match[match_id] = ', '.join(group['playstyle'].astype(str).unique())

        for child in match_list_scroll.winfo_children():
            if hasattr(child, 'tags_label'):
                header_text = child.winfo_children()[0].cget('text')
                #match_id_value = header_text.split('—')[0].split(':', 1)[1].strip() if '—' in header_text else None
                #print(match_id_value)
                if match_id:
                    child.tags_label.configure(text=f"Tags: {tags_by_match.get(match_id, 'no tags available')}")
                else:
                    print("debug test")


#function to clear match list for given player - allows to reload the match list
def clear_match_list():
    for widget in match_list_scroll.winfo_children():
        widget.destroy()

#function to load player data upon clicking button
def player_name_input_button_event():
    global player_name
    global profile_name
    global icon_id
    global profile_level
    global response
    global profile_img
    global profile_img_frame
    global username_untagged
    global tag_separator
    global user_tag
    player_name = profile_name_input.get() #gets player name from input window

    #fetching player info
    puuid = get_puuid(gameName=player_name.split("#")[0], tagLine=player_name.split("#")[1], api_key=api_key) #fetches player id by name and tag with api key  
    prof_list = get_profile(puuid = puuid, api_key = api_key) #fetches player data by id with api key, uuid will be customizable later   
    icon_id = prof_list['profileIconId'] #gets profile icon id from array
    profile_level = prof_list['summonerLevel'] #gets summoner level from array
    #TODO TO JEST REDUNDANTNE MOŻEMY UŻYC player_name
    profile_name = get_name_and_tag(puuid = prof_list["puuid"], api_key= api_key) #gets profile name and tag from id

    #pull profile image
    response = requests.get(f'http://ddragon.leagueoflegends.com/cdn/{live_patch}/img/profileicon/{icon_id}.png') #fetches icon from league website using icon id
    profile_img = Image.open(io.BytesIO(response.content)) #opens fetched image 
    username_untagged, tag_separator, user_tag = profile_name.partition("#")
    
    #updating elements
    profile_name_label.configure(text=username_untagged)
    profile_tag_label.configure(text=f'{tag_separator}{user_tag}')
    profile_level_label.configure(text=f"Level {profile_level}")
    profile_img_frame = customtkinter.CTkImage(profile_img, size=[64,64]) #create a new image object for the updated icon
    profile_img_label.configure(image=profile_img_frame) #update profile image in the label
    profile_img_label.image = profile_img_frame
    
    
    # build and display the recent ranked match list and playstyle tags
    try:
        recent_match_ids = get_match_list(count=50, nametag=player_name)
        build_match_frames(recent_match_ids, puuid, searched_display_name=player_name)
    except Exception as e:
        clear_match_list()
        error_label = customtkinter.CTkLabel(match_list_scroll, text=f'Failed to load recent matches: {e}', anchor='w', justify='left')
        error_label.grid(row=0, column=0, padx=8, pady=8, sticky='ew')

#main app window
app = customtkinter.CTk() #app initialization
app.minsize(1000, 600) #app minimum size
app.resizable(width=True, height=True) #app dimensions
app.grid_columnconfigure(0, weight=1) #gui columns
app.grid_rowconfigure(0, weight=0) #profile row
#app.grid_rowconfigure(1, weight=0) #input row
app.grid_rowconfigure(2, weight=1) #match list row
app.configure(fg_color=offblack)

#player profile info loading
#puuid jest example, TODO: integracja puuid z profile search

#profile name input frame
profile_name_input_frame = customtkinter.CTkFrame(master = app, fg_color = darkframe, border_color=offwhite, border_width=1) #dimensions
profile_name_input_frame.grid(row = 0, column = 1, sticky="nsew", padx = 16, pady = 16) #alignment in app


#input frame title
profile_name_input_title = customtkinter.CTkLabel(master = profile_name_input_frame, text = 'Player search - currently rate limited', font=customtkinter.CTkFont(size=14))
profile_name_input_title.grid(row=0, column=0, padx=16, pady=(16, 0), sticky="nw", columnspan = 2)

#player profile name input
profile_name_input = customtkinter.CTkEntry(profile_name_input_frame, width = 156, height = 32, placeholder_text="ex. JohnLeague#1234")
profile_name_input.grid(row=1, column=0, padx=16, pady=16, sticky="nw")

#profile input find button
profile_name_input_button = customtkinter.CTkButton(profile_name_input_frame, text= "Find player 🔍", command=player_name_input_button_event, text_color=offblack, fg_color=mainblue, width=64, height=32)
profile_name_input_button.grid(row=1, column=1, padx = (0, 16), pady=16, sticky="nw", ipadx = 4)

# match list scrollable frame
match_list_scroll = customtkinter.CTkScrollableFrame(master=app, width=560, height=360, fg_color='transparent')
match_list_scroll.grid(row=2, column=0, padx=(70, 16), pady=(0,16), sticky='nsew')
match_list_scroll.grid_columnconfigure(0, weight=1)

#player profile image frame
profile_img_frame = customtkinter.CTkImage(profile_img, size=[64,64]) #loads profile image into a frame with 40x40 dimensions

#player profile frame
player_profile_frame = customtkinter.CTkFrame(master=app, border_width=1, border_color=offwhite, fg_color=darkframe) #profile frame to display player info
player_profile_frame.grid(row=0, padx = (86, 36), pady=16, column = 0, sticky="nsew") #profile frame padding and grid alignment

#display profile image
profile_img_label = customtkinter.CTkLabel(player_profile_frame, image = profile_img_frame, text = "") #loads actual image into the frame
profile_img_label.grid(column = 0, row = 0, padx = 16, pady = (16, 0), sticky="nsw", rowspan = 2) #image alignment inside frame

#TODO display user name and tag SEPARATELY

#display player name
profile_name_label = customtkinter.CTkLabel(player_profile_frame, text = username_untagged, font=customtkinter.CTkFont(size=32, weight='bold'), anchor='w', text_color=offwhite)
profile_name_label.grid(column = 1, row = 0, pady=(16, 0), padx = (0,8), sticky='w')

profile_tag_label = customtkinter.CTkLabel(player_profile_frame, text = f'{tag_separator}{user_tag}', font=customtkinter.CTkFont(size=24), anchor='w', text_color=offwhite)
profile_tag_label.grid(column = 2, row = 0, pady=(20,0), padx = (0,16), sticky='w')

#display user level
profile_level_label = customtkinter.CTkLabel(player_profile_frame, text = f"Level {profile_level}", font=customtkinter.CTkFont(size=14), anchor='w', text_color=offwhite)
profile_level_label.grid(column = 1, row= 1, pady=(0,8), padx = (0,16), sticky = "w")



app.mainloop()