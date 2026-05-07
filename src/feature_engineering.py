
import pandas as pd
import numpy as np

def create_features(df):
    """Create features for classification"""
    features = pd.DataFrame()
    
    # Keep match_id for sorting/reference
    features['match_id'] = df['match_id']
    
    # Basic stats
    features['kills'] = df['kills']
    features['deaths'] = df['deaths'] 
    features['assists'] = df['assists']
    features['kda'] = (df['kills'] + df['assists']) / (df['deaths'] + 1)  # Avoid division by zero
    
    # Damage metrics
    features['damage_per_minute'] = df['totalDamageDealtToChampions'] / (df['gameDuration'] / 60)
    features['damage_taken_pct'] = df['totalDamageTaken'] / df.groupby('match_id')['totalDamageTaken'].transform('sum')
    
    # Farming metrics
    features['cs_per_minute'] = df['totalMinionsKilled'] / (df['gameDuration'] / 60)
    features['gold_per_minute'] = df['goldEarned'] / (df['gameDuration'] / 60)
    
    # Vision and utility
    features['vision_score_per_minute'] = df['visionScore'] / (df['gameDuration'] / 60)
    features['wards_placed'] = df['wardsPlaced']
    
    # Objective participation
    features['kill_participation'] = (df['kills'] + df['assists']) / df.groupby('match_id')['kills'].transform('sum').fillna(1)
    
    # Ping behavior (communication style)
    features['assist_pings'] = df['assistMePings']
    features['danger_pings'] = df['dangerPings']
    
    # Handle infinite and NaN values
    features = features.replace([np.inf, -np.inf], 0).fillna(0)
    
    return features

def create_playstyle_labels(features_df):

    labels = []
    
    for _, row in features_df.iterrows():
        if row['kda'] > 3 and row['damage_per_minute'] > 800:
            labels.append('carry')
        elif row['vision_score_per_minute'] > 1.5 and row['assist_pings'] > 5:
            labels.append('support')
        elif row['cs_per_minute'] > 9 and row['gold_per_minute'] > 450:
            labels.append('farmer')
        elif row['deaths'] > 8 or row['damage_taken_pct'] > 0.25:
            labels.append('aggressive')
        else:
            labels.append('balanced')
    
    return labels
    
    return labels