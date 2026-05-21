from data_collection import collect_player_data
from feature_engineering import (
    create_features, 
    create_economy_efficiency_labels, 
    create_map_presence_labels, 
    create_aggressiveness_labels
)
from playstyle_classifier import (
    train_economy_efficiency_model, 
    train_map_presence_model, 
    train_aggressiveness_model
)
import pandas as pd
import time

def main():
    players = ['Mave#0108','Anrteus#rdctd','Mandorix#2711','szolim#meow','16 γραμμες#11111'] 
    all_features = []
    
    for player in players:
        try:
            print(f"Processing {player}...")
            raw_data = collect_player_data(player, num_matches=50)
            print(f"Raw data shape: {raw_data.shape}")
            if raw_data.empty:
                print(f"No data for {player}")
                continue
            features = create_features(raw_data)
            all_features.append(features)
            print(f"Features shape: {features.shape}")
        except Exception as e:
            print(f"Error processing {player}: {e}")

        # Stupid rate limiter for training data
        time.sleep(120)

    if not all_features:
        print("No features collected. Cannot train model.")
        return
    
    # Combine all data
    combined_features = pd.concat(all_features, ignore_index=True)
    
    # Train models for each category
    print("Training economy efficiency model...")
    economy_labels = create_economy_efficiency_labels(combined_features)
    economy_model, economy_scaler = train_economy_efficiency_model(combined_features, economy_labels)
    
    print("Training map presence model...")
    map_labels = create_map_presence_labels(combined_features)
    map_model, map_scaler = train_map_presence_model(combined_features, map_labels)
    
    print("Training aggressiveness model...")
    agg_labels = create_aggressiveness_labels(combined_features)
    agg_model, agg_scaler = train_aggressiveness_model(combined_features, agg_labels)
    
    print("All models trained successfully!")

if __name__ == "__main__":
    main()