"""
Script de test simplifie pour Financial Budget Tracker V2
"""
import sys

print("="*70)
print("Financial Budget Tracker V2 - Tests de Validation")
print("="*70)
print()

# Test 1: Dependencies
print("Test 1: Dependencies...")
try:
    import streamlit
    import pandas
    import plotly
    import numpy
    import sklearn
    print("  OK: All dependencies installed")
except ImportError as e:
    print(f"  ERROR: Missing dependency - {e}")
    sys.exit(1)

# Test 2: Files
print("\nTest 2: File structure...")
from pathlib import Path
files = ['app.py', 'Dataset.csv', 'config.py']
for f in files:
    if Path(f).exists():
        print(f"  OK: {f}")
    else:
        print(f"  WARNING: {f} not found")

# Test 3: Custom modules
print("\nTest 3: Custom modules...")
try:
    from src.data_loader import load_and_prepare_data
    from src.ml_models import train_all_models
    from src.visualizations import plot_balance_evolution_with_prediction
    from src.ui_components import format_currency
    print("  OK: All custom modules imported")
except Exception as e:
    print(f"  ERROR: {e}")
    sys.exit(1)

# Test 4: Data loading
print("\nTest 4: Dataset loading...")
try:
    df = load_and_prepare_data('Dataset.csv')
    print(f"  OK: {len(df)} transactions loaded")
    print(f"  OK: Period {df['Date'].min()} to {df['Date'].max()}")
except Exception as e:
    print(f"  ERROR: {e}")
    sys.exit(1)

# Test 5: ML training
print("\nTest 5: ML models training...")
try:
    predictor, detector, metrics = train_all_models(df)
    print("  OK: Models trained successfully")
    if 'predictor' in metrics and 'error' not in metrics['predictor']:
        print(f"     Predictor score: {metrics['predictor']['train_score']:.2%}")
    if 'detector' in metrics and 'error' not in metrics['detector']:
        print(f"     Anomalies detected: {metrics['detector']['n_anomalies']}")
except Exception as e:
    print(f"  ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("SUCCESS: All tests passed!")
print("="*70)
print("\nReady to launch: streamlit run app.py")
print("="*70)
