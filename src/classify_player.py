from data_collection import collect_player_data
from feature_engineering import create_features
from playstyle_classifier import predict_playstyle
import joblib

# Load trained models and scalers
economy_model = joblib.load('models/economy_efficiency_model.pkl')
economy_scaler = joblib.load('models/economy_efficiency_scaler.pkl')
map_model = joblib.load('models/map_presence_model.pkl')
map_scaler = joblib.load('models/map_presence_scaler.pkl')
agg_model = joblib.load('models/aggressiveness_model.pkl')
agg_scaler = joblib.load('models/aggressiveness_scaler.pkl')

# Input player name
player = input('Enter player Riot ID (GameName#TagLine): ')

# Collect and process data
raw_data = collect_player_data(player, num_matches=50)
features = create_features(raw_data)

# Classify
var_confidence_threshold = 0.5
results = predict_playstyle(features, economy_model, economy_scaler, map_model, map_scaler, agg_model, agg_scaler, confidence_threshold=var_confidence_threshold)
print(f"\n{player}'s Playstyle Classifications (by match and category):")
print(f"(Showing all playstyles with confidence >= {var_confidence_threshold*100:.0f}%)\n")
print(results.to_string(index=False))