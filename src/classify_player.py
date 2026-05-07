from data_collection import collect_player_data
from feature_engineering import create_features
from playstyle_classifier import predict_playstyle
import joblib

# Load trained model and scaler
model = joblib.load('models/playstyle_model.pkl')
scaler = joblib.load('models/feature_scaler.pkl')

# Input player name
player = input('Enter player Riot ID (GameName#TagLine): ')

# Collect and process data
raw_data = collect_player_data(player, num_matches=50)
features = create_features(raw_data)

# Classify
var_confidence_threshold = 0.5
results = predict_playstyle(features, model, scaler, confidence_threshold=var_confidence_threshold)
print(f"\n{player}'s Playstyle Classifications (by match):")
print(f"(Showing all playstyles with confidence >= {var_confidence_threshold*100:.0f}%)\n")
print(results.to_string(index=False))