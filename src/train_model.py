from data_collection import collect_player_data
from feature_engineering import create_features, create_playstyle_labels
from playstyle_classifier import train_playstyle_model
import pandas as pd
import os

def main():
    players = ['Anrteus#rdctd', 'Mandorix#2711']  # Top leaderboard players z opgg
    all_features = []
    all_labels = []
    
    for player in players:
        try:
            print(f"Processing {player}...")
            raw_data = collect_player_data(player, num_matches=50)
            print(f"Raw data shape: {raw_data.shape}")
            if raw_data.empty:
                print(f"No data for {player}")
                continue
            features = create_features(raw_data)
            labels = create_playstyle_labels(features)
            
            all_features.append(features)
            all_labels.extend(labels)
            print(f"Features shape: {features.shape}, Labels count: {len(labels)}")
        except Exception as e:
            print(f"Error processing {player}: {e}")
    
    if not all_features:
        print("No features collected. Cannot train model.")
        return
    
    # Combine all data
    combined_features = pd.concat(all_features, ignore_index=True)
    
    # Train model
    model, scaler = train_playstyle_model(combined_features, all_labels)
    
    print("Model trained successfully!")

if __name__ == "__main__":
    main()