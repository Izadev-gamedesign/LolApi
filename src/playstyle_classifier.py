import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report
import joblib

ECONOMY_FEATURES = [
    'minion_kills',
    'minion_kills_per_minute',
    'time_spent_holding_gold',
    'spending_gold'
]

MAP_PRESENCE_FEATURES = [
    'assists_killed_drakes',
    'assists_killed_baron_nashor',
    'assists_killed_void_herald',
    'assists_killed_void_grubs',
    'assists_destroyed_towers',
    'wards',
    'wards_enemy_jungle'
]

AGGRESSIVENESS_FEATURES = [
    'kills',
    'assists',
    'damage_taken_relative',
    'damage_dealt_relative'
]

def train_economy_efficiency_model(features_df, labels):
    return _train_category_model(features_df, labels, ECONOMY_FEATURES, 'economy_efficiency')

def train_map_presence_model(features_df, labels):
    return _train_category_model(features_df, labels, MAP_PRESENCE_FEATURES, 'map_presence')

def train_aggressiveness_model(features_df, labels):
    return _train_category_model(features_df, labels, AGGRESSIVENESS_FEATURES, 'aggressiveness')

def _train_category_model(features_df, labels, feature_cols, category_name):
    
    available_features = [col for col in feature_cols if col in features_df.columns]
    if not available_features:
        print(f"No features available for {category_name}")
        return None, None
    
    features_to_train = features_df[available_features]
    
    if len(labels) < 5:
        X_train = features_to_train
        y_train = labels
        X_test = pd.DataFrame()
        y_test = []
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            features_to_train, labels, test_size=0.2, random_state=42
        )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    if not X_test.empty:
        X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_scaled, y_train)
    
    # Evaluate if test data
    if not X_test.empty:
        y_pred = model.predict(X_test_scaled)
        print(f"Classification report for {category_name}:")
        print(classification_report(y_test, y_pred))
    else:
        print(f"Not enough data for evaluation of {category_name}.")
    
    # Save model and scaler
    joblib.dump(model, f'models/{category_name}_model.pkl')
    joblib.dump(scaler, f'models/{category_name}_scaler.pkl')
    
    return model, scaler

def predict_playstyle(new_data, economy_model, economy_scaler, map_model, map_scaler, agg_model, agg_scaler, confidence_threshold=0.3):
    
    # Extract match_id
    match_ids = new_data['match_id'].values if 'match_id' in new_data.columns else range(len(new_data))
    
    results = []
    
    # Predict for each category
    categories = [
        ('economy_efficiency', economy_model, economy_scaler, ECONOMY_FEATURES),
        ('map_presence', map_model, map_scaler, MAP_PRESENCE_FEATURES),
        ('aggressiveness', agg_model, agg_scaler, AGGRESSIVENESS_FEATURES)
    ]
    
    for category_name, model, scaler, features in categories:
        if model is None or scaler is None:
            continue
            
        # Filter available features
        available_features = [col for col in features if col in new_data.columns]
        if not available_features:
            continue
            
        # Scale and predict
        scaled_data = scaler.transform(new_data[available_features])
        predictions = model.predict(scaled_data)
        probabilities = model.predict_proba(scaled_data)
        
        # Get all classes
        classes = model.classes_
        
        # Create results for this category
        for idx, (match_id, pred) in enumerate(zip(match_ids, predictions)):
            for class_idx, class_name in enumerate(classes):
                confidence = probabilities[idx, class_idx]
                if confidence >= confidence_threshold:
                    results.append({
                        'match_id': match_id,
                        'category': category_name,
                        'playstyle': class_name,
                        'confidence': confidence
                    })
    
    results_df = pd.DataFrame(results)
    
    # Sort by match_id, category, then confidence (highest first)
    return results_df.sort_values(['match_id', 'category', 'confidence'], ascending=[True, True, False]).reset_index(drop=True)