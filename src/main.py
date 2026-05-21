
#THIS IS REDUNDANT I THINK BUT I LIKE TO TEST API HERE SO IDK
def get_name_and_tag():
    riot_id_input = input('Please enter your Riot ID :3 (GameName#TagLine): ')

    if '#' in riot_id_input:
        gameNameIn, tagLineIn = riot_id_input.split('#', 1)
    else:
        print("Invalid format. Use this: Example#TAG")
        gameNameIn = riot_id_input
        tagLineIn = ''
    return gameNameIn, tagLineIn


get_name_and_tag()