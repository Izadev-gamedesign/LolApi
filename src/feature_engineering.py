
import pandas as pd
import numpy as np

def get_game_stage(game_duration_seconds):
    """Classify game stage based on duration
    Early: 0-15 min
    Mid: 15-25 min  
    Late: 25+ min
    """
    duration_mins = game_duration_seconds / 60
    if duration_mins < 15:
        return 'early'
    elif duration_mins < 25:
        return 'mid'
    else:
        return 'late'

def create_features(df):
    features = pd.DataFrame()
    
    # Keep match_id for sorting/reference
    features['match_id'] = df['match_id']
    
    # Game stage and duration
    features['game_duration_minutes'] = df['gameDuration'] / 60
    features['game_stage'] = df['gameDuration'].apply(get_game_stage)
    
    # Basic stats
    features['kills'] = df['kills']
    features['deaths'] = df['deaths'] 
    features['assists'] = df['assists']
    features['kda'] = (df['kills'] + df['assists']) / (df['deaths'] + 1)  # Avoid division by zero
    
    # Damage metrics (normalized by game stage)
    game_mins = df['gameDuration'] / 60
    features['damage_per_minute'] = df['totalDamageDealtToChampions'] / game_mins
    
    stage_damage_baseline = df['gameDuration'].apply(lambda x: 
        150 if get_game_stage(x) == 'early' else
        400 if get_game_stage(x) == 'mid' else
        600)
    features['damage_efficiency'] = features['damage_per_minute'] / stage_damage_baseline
    
    features['damage_taken_pct'] = df['totalDamageTaken'] / df.groupby('match_id')['totalDamageTaken'].transform('sum')
    features['damage_dealt_relative'] = df['totalDamageDealtToChampions'] / df.groupby('match_id')['totalDamageDealtToChampions'].transform('mean')
    features['damage_taken_relative'] = df['totalDamageTaken'] / df.groupby('match_id')['totalDamageTaken'].transform('mean')
    
    # Farming metrics (Economy efficiency)
    features['minion_kills'] = df['totalMinionsKilled']
    features['minion_kills_per_minute'] = df['totalMinionsKilled'] / game_mins
    

    stage_cs_baseline = df['gameDuration'].apply(lambda x:
        5 if get_game_stage(x) == 'early' else
        7 if get_game_stage(x) == 'mid' else
        6)  # Late game lower baseline since full build players farm less
    features['cs_efficiency'] = features['minion_kills_per_minute'] / stage_cs_baseline
    
    # Gold metrics
    features['gold_earned'] = df['goldEarned']
    features['gold_spent'] = df['goldSpent']
    features['gold_per_minute'] = df['goldEarned'] / game_mins
    features['unspent_gold'] = df['goldEarned'] - df['goldSpent']
    features['unspent_gold_ratio'] = features['unspent_gold'] / (df['goldEarned'] + 1)
    
    # Efficiency metrics
    features['gold_efficiency'] = df['goldSpent'] / (df['goldEarned'] + 1)
    
    # Vision and utility (Map presence)
    features['vision_score_per_minute'] = df['visionScore'] / game_mins
    features['wards'] = df['wardsPlaced']
    features['wards_enemy_jungle'] = df.get('wardsKilled', 0)
    
    # Objective participation
    features['kill_participation'] = (df['kills'] + df['assists']) / df.groupby('match_id')['kills'].transform('sum').fillna(1)
    
    # Ping behavior 
    features['assist_pings'] = df['assistMePings']
    features['danger_pings'] = df['dangerPings']
    

    features = features.replace([np.inf, -np.inf], 0).fillna(0)
    
    return features

def create_playstyle_labels(features_df):

    labels = []
    
    for _, row in features_df.iterrows():
        if row['kda'] > 3 and row['damage_per_minute'] > 800:
            labels.append('carry')
        elif row['vision_score_per_minute'] > 1.5 and row['assist_pings'] > 5:
            labels.append('support')
        elif row['minion_kills_per_minute'] > 9 and row['gold_per_minute'] > 450:
            labels.append('farmer')
        elif row['deaths'] > 8 or row['damage_taken_pct'] > 0.25:
            labels.append('aggressive')
        else:
            labels.append('balanced')
    
    return labels

def create_economy_efficiency_labels(features_df):

    labels = []
    
    for _, row in features_df.iterrows():
        cs_efficiency = row.get('cs_efficiency', 0)
        unspent_ratio = row.get('unspent_gold_ratio', 0)
        gold_efficiency = row.get('gold_efficiency', 0)
        game_stage = row.get('game_stage', 'mid')
        

        if game_stage == 'late':
            if unspent_ratio > 0.3 and gold_efficiency > 0.8:
                labels.append('efficient_farmer')
            elif cs_efficiency > 1.0 and unspent_ratio < 0.1:
                labels.append('good_farmer')
            elif unspent_ratio > 0.5:
                labels.append('poor_farmer')
            else:
                labels.append('average_farmer')
        else:
            if cs_efficiency > 1.1 and gold_efficiency > 0.7:
                labels.append('efficient_farmer')
            elif cs_efficiency > 0.9 and gold_efficiency > 0.5:
                labels.append('good_farmer')
            elif cs_efficiency < 0.6 or gold_efficiency < 0.3:
                labels.append('poor_farmer')
            else:
                labels.append('average_farmer')
    
    return labels

def create_map_presence_labels(features_df):

    labels = []
    
    for _, row in features_df.iterrows():
        vision_per_min = row.get('vision_score_per_minute', 0)
        kill_participation = row.get('kill_participation', 0)
        game_stage = row.get('game_stage', 'mid')
        
        if game_stage == 'early':
            vision_threshold_high = 0.8
            vision_threshold_low = 0.3
        elif game_stage == 'mid':
            vision_threshold_high = 1.5
            vision_threshold_low = 0.6
        else:  # late
            vision_threshold_high = 2.0
            vision_threshold_low = 0.8
        
        if vision_per_min > vision_threshold_high and kill_participation > 0.6:
            labels.append('map_control')
        elif vision_per_min > (vision_threshold_high * 0.7) and kill_participation > 0.4:
            labels.append('objective_oriented')
        elif vision_per_min < vision_threshold_low and kill_participation < 0.2:
            labels.append('passive')
        else:
            labels.append('balanced_presence')
    
    return labels

def create_aggressiveness_labels(features_df):

    labels = []
    
    for _, row in features_df.iterrows():
        kda = row.get('kda', 0)
        damage_taken_pct = row.get('damage_taken_pct', 0)
        deaths = row.get('deaths', 0)
        game_stage = row.get('game_stage', 'mid')
        damage_efficiency = row.get('damage_efficiency', 1.0)
        
        if game_stage == 'early':
            death_threshold_hyper = 5
            death_threshold_passive = 0
        elif game_stage == 'mid':
            death_threshold_hyper = 7
            death_threshold_passive = 2
        else:  # late
            death_threshold_hyper = 8
            death_threshold_passive = 3
        
        if kda > 4 or deaths > death_threshold_hyper:
            labels.append('hyper_aggressive')
        elif (kda > 2.5 and damage_efficiency > 1.0) or (damage_taken_pct > 0.3 and damage_efficiency > 0.9):
            labels.append('aggressive')
        elif kda < 1.0 or (deaths < death_threshold_passive and damage_taken_pct < 0.15):
            labels.append('passive')
        else:
            labels.append('balanced_aggression')
    
    return labels