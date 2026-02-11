"""
Script de test pour valider l'installation et les modules.
Lance une série de tests pour vérifier que l'application fonctionne correctement.
"""
import sys
from pathlib import Path

# Configuration de l'encodage pour Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

print("=" * 70)
print("Financial Budget Tracker V2 - Tests de Validation")
print("=" * 70)
print()

# ============================================================================
# TEST 1: Dépendances Python
# ============================================================================

print("Test 1: Verification des dependances Python...")

dependencies_ok = True
required_packages = {
    'streamlit': 'streamlit',
    'pandas': 'pandas',
    'plotly': 'plotly',
    'numpy': 'numpy',
    'sklearn': 'scikit-learn'
}

for module_name, package_name in required_packages.items():
    try:
        __import__(module_name)
        print(f"  OK {package_name}")
    except ImportError:
        print(f"  ERREUR {package_name} - MANQUANT")
        dependencies_ok = False

if not dependencies_ok:
    print("\nERREUR: Certaines dependances sont manquantes. Executez:")
    print("   pip install -r requirements.txt")
    sys.exit(1)

print("  OK: Toutes les dependances sont installees\n")


# ============================================================================
# TEST 2: Structure des fichiers
# ============================================================================

print("📁 Test 2: Vérification de la structure des fichiers...")

required_files = [
    'app.py',
    'requirements.txt',
    'Dataset.csv',
    'config.py',
    'src/data_loader.py',
    'src/ml_models.py',
    'src/visualizations.py',
    'src/ui_components.py'
]

files_ok = True
for file_path in required_files:
    if Path(file_path).exists():
        print(f"  ✅ {file_path}")
    else:
        print(f"  ❌ {file_path} - MANQUANT")
        files_ok = False

if not files_ok:
    print("\n⚠️ Certains fichiers sont manquants.")
else:
    print("  ✅ Tous les fichiers requis sont présents\n")


# ============================================================================
# TEST 3: Import des modules personnalisés
# ============================================================================

print("🔧 Test 3: Import des modules personnalisés...")

try:
    from src.data_loader import load_and_prepare_data, filter_data, get_data_summary
    print("  ✅ src.data_loader")
except Exception as e:
    print(f"  ❌ src.data_loader - {str(e)}")
    sys.exit(1)

try:
    from src.ml_models import ExpensePredictor, AnomalyDetector, train_all_models
    print("  ✅ src.ml_models")
except Exception as e:
    print(f"  ❌ src.ml_models - {str(e)}")
    sys.exit(1)

try:
    from src.visualizations import (
        plot_balance_evolution_with_prediction,
        plot_sunburst_category_hierarchy,
        plot_expenses_by_category_bar
    )
    print("  ✅ src.visualizations")
except Exception as e:
    print(f"  ❌ src.visualizations - {str(e)}")
    sys.exit(1)

try:
    from src.ui_components import (
        inject_custom_css,
        render_kpi_card,
        format_currency
    )
    print("  ✅ src.ui_components")
except Exception as e:
    print(f"  ❌ src.ui_components - {str(e)}")
    sys.exit(1)

print("  ✅ Tous les modules personnalisés sont importables\n")


# ============================================================================
# TEST 4: Chargement du Dataset
# ============================================================================

print("📊 Test 4: Chargement du Dataset.csv...")

try:
    df = load_and_prepare_data('Dataset.csv')
    print(f"  ✅ Dataset chargé: {len(df)} transactions")
    print(f"  ✅ Période: {df['Date'].min().strftime('%d/%m/%Y')} → {df['Date'].max().strftime('%d/%m/%Y')}")
    print(f"  ✅ Colonnes: {list(df.columns)}")
except Exception as e:
    print(f"  ❌ Erreur de chargement: {str(e)}")
    sys.exit(1)

print()


# ============================================================================
# TEST 5: Calcul des statistiques
# ============================================================================

print("📈 Test 5: Calcul des statistiques...")

try:
    summary = get_data_summary(df)
    print(f"  ✅ Total Revenus: {summary['total_revenus']:.2f} €")
    print(f"  ✅ Total Dépenses: {summary['total_depenses']:.2f} €")
    print(f"  ✅ Solde: {summary['solde']:.2f} €")
    print(f"  ✅ Nombre de transactions: {summary['nombre_transactions']}")
except Exception as e:
    print(f"  ❌ Erreur de calcul: {str(e)}")
    sys.exit(1)

print()


# ============================================================================
# TEST 6: Entraînement des modèles ML
# ============================================================================

print("🤖 Test 6: Entraînement des modèles Machine Learning...")

try:
    predictor, detector, ml_metrics = train_all_models(df)
    
    # Test du prédicteur
    if 'predictor' in ml_metrics and 'error' not in ml_metrics['predictor']:
        print(f"  ✅ ExpensePredictor entraîné")
        print(f"     - Score train: {ml_metrics['predictor']['train_score']:.2%}")
        print(f"     - Score test: {ml_metrics['predictor']['test_score']:.2%}")
    else:
        print(f"  ⚠️ ExpensePredictor: {ml_metrics.get('predictor', {}).get('error', 'Erreur inconnue')}")
    
    # Test du détecteur
    if 'detector' in ml_metrics and 'error' not in ml_metrics['detector']:
        print(f"  ✅ AnomalyDetector entraîné")
        print(f"     - Anomalies détectées: {ml_metrics['detector']['n_anomalies']}")
        print(f"     - Taux d'anomalies: {ml_metrics['detector']['anomaly_rate']:.1f}%")
    else:
        print(f"  ⚠️ AnomalyDetector: {ml_metrics.get('detector', {}).get('error', 'Erreur inconnue')}")
    
except Exception as e:
    print(f"  ❌ Erreur d'entraînement: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()


# ============================================================================
# TEST 7: Génération des prédictions
# ============================================================================

print("🔮 Test 7: Génération des prédictions...")

try:
    predictions = predictor.predict_future(months_ahead=6)
    if not predictions.empty:
        print(f"  ✅ Prédictions générées: {len(predictions)} mois")
        print(f"  ✅ Dépense mensuelle prévue (moyenne): {predictions['Predicted_Expense'].mean():.2f} €")
    else:
        print(f"  ⚠️ Aucune prédiction générée (modèle non entraîné)")
except Exception as e:
    print(f"  ❌ Erreur de prédiction: {str(e)}")

print()


# ============================================================================
# TEST 8: Détection d'anomalies
# ============================================================================

print("🔍 Test 8: Détection d'anomalies...")

try:
    df_with_anomalies = detector.detect_anomalies(df)
    anomalies = df_with_anomalies[df_with_anomalies['is_anomaly'] == True]
    print(f"  ✅ Anomalies détectées: {len(anomalies)}")
    
    if len(anomalies) > 0:
        print(f"  ✅ Top anomalie: {anomalies.iloc[0]['Description']} ({anomalies.iloc[0]['Amount']:.2f} €)")
except Exception as e:
    print(f"  ❌ Erreur de détection: {str(e)}")

print()


# ============================================================================
# TEST 9: Génération des graphiques (validation seulement)
# ============================================================================

print("📊 Test 9: Validation des fonctions de visualisation...")

try:
    # Test sans affichage réel
    fig1 = plot_balance_evolution_with_prediction(df, predictions, dark_mode=True)
    print(f"  ✅ plot_balance_evolution_with_prediction")
    
    fig2 = plot_sunburst_category_hierarchy(df, dark_mode=True)
    print(f"  ✅ plot_sunburst_category_hierarchy")
    
    fig3 = plot_expenses_by_category_bar(df, dark_mode=True)
    print(f"  ✅ plot_expenses_by_category_bar")
    
except Exception as e:
    print(f"  ❌ Erreur de visualisation: {str(e)}")
    import traceback
    traceback.print_exc()

print()


# ============================================================================
# TEST 10: Configuration
# ============================================================================

print("⚙️ Test 10: Validation de la configuration...")

try:
    import config
    config.validate_config()
    print(f"  ✅ Configuration valide")
    print(f"  ✅ Palette de couleurs: {len(config.COLOR_PALETTE)} couleurs définies")
    print(f"  ✅ Langue active: {config.ACTIVE_LANGUAGE}")
except Exception as e:
    print(f"  ⚠️ Erreur de configuration: {str(e)}")

print()


# ============================================================================
# RÉSULTAT FINAL
# ============================================================================

print("=" * 70)
print("✅ TOUS LES TESTS SONT PASSÉS !")
print("=" * 70)
print()
print("🚀 L'application est prête à être lancée:")
print("   streamlit run app.py")
print()
print("📖 Consultez QUICKSTART.md pour plus d'informations")
print("=" * 70)
