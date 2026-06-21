from Ranks import get_player_rank

def winrate(nametag=None):
    matches = get_player_rank(nametag=nametag.split('#'))
    comparison = matches["wins"]/matches["losses"]

    return comparison

def all_matches(nametag=None):
    matches = get_player_rank(nametag=nametag)
    general_matches = matches["wins"] + matches["losses"]

    return general_matches

def is_streak(nametag=None):
    matches = get_player_rank(nametag=nametag.split('#')[0])
    if matches["hotStreak"] == "true":
        return "true"
    else:
        return "false"

def rank(nametag=None):
    matches = get_player_rank(nametag=nametag.split('#')[0])
    player_rank = matches["rank"],
    player_tier = matches["tier"],
    player_lp = matches["leaguePoints"]

    return player_rank, player_tier, player_lp

def veterancy(nametag=None):
    matches = get_player_rank(nametag=nametag.split('#')[0])
    player_veteran = matches["veteran"],
    if player_veteran == "true":
        return "true"
    else:
        return "false"

winrate("Izaaa4#EUNE")
rank("Izaaa4#EUNE")
veterancy("Izaaa4#EUNE")
