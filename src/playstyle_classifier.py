import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report
import joblib

def train_playstyle_model(features_df, labels):
    """Train a random forest classifier for playstyles"""
    
    # Exclude match_id if present (it's metadata, not a feature)
    feature_cols = [col for col in features_df.columns if col != 'match_id']
    features_to_train = features_df[feature_cols]
    
    # Split data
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
        print(classification_report(y_test, y_pred))
    else:
        print("Not enough data for evaluation.")
    
    # Save model and scaler
    joblib.dump(model, 'models/playstyle_model.pkl')
    joblib.dump(scaler, 'models/feature_scaler.pkl')
    
    return model, scaler

def predict_playstyle(new_data, model, scaler, confidence_threshold=0.3):
    """Predict playstyle for new match data with all classifications above threshold"""
    # Extract match_id before scaling
    match_ids = new_data['match_id'].values if 'match_id' in new_data.columns else range(len(new_data))
    
    # Scale features (exclude match_id)
    feature_cols = [col for col in new_data.columns if col != 'match_id']
    scaled_data = scaler.transform(new_data[feature_cols])
    predictions = model.predict(scaled_data)
    probabilities = model.predict_proba(scaled_data)
    
    # Get all classes
    classes = model.classes_
    
    # Create results with all classifications above threshold
    results = []
    for idx, (match_id, pred) in enumerate(zip(match_ids, predictions)):
        for class_idx, class_name in enumerate(classes):
            confidence = probabilities[idx, class_idx]
            if confidence >= confidence_threshold:
                results.append({
                    'match_id': match_id,
                    'playstyle': class_name,
                    'confidence': confidence
                })
    
    results_df = pd.DataFrame(results)
    
    # Sort by match_id, then confidence (highest first)
    return results_df.sort_values(['match_id', 'confidence'], ascending=[True, False]).reset_index(drop=True)