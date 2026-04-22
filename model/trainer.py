import os
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import sys

# Proje ana dizinini path'e ekle
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer.feature_extractor import extract_features

def train_model():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, 'data', 'normal_traffic.csv')
    
    if not os.path.exists(csv_path):
        print(f"Hata: Eğitim verisi bulunamadı -> {csv_path}")
        return
        
    print(f"Veri yükleniyor: {csv_path}")
    df = pd.read_csv(csv_path)
    
    if 'domain' not in df.columns:
        print("Hata: CSV dosyasında 'domain' sütunu bulunamadı.")
        return
        
    print("Özellikler (features) çıkarılıyor...")
    features_list = []
    for domain in df['domain']:
        features_list.append(extract_features(domain))
        
    features_df = pd.DataFrame(features_list)
    
    feature_cols = ['query_length', 'subdomain_length', 'shannon_entropy', 'unique_char_ratio', 'digit_ratio']
    X = features_df[feature_cols]
    
    print("Isolation Forest modeli eğitiliyor (contamination=0.05)...")
    # contamination=0.05 veri setindeki beklenen anomali oranıdır
    model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
    model.fit(X)
    
    # model klasörü yoksa oluştur
    model_dir = os.path.join(base_dir, 'model')
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'trained_model.pkl')
    joblib.dump(model, model_path)
    print(f"Model başarıyla kaydedildi: {model_path}")

if __name__ == "__main__":
    train_model()
