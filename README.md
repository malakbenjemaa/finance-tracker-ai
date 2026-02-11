# Financial Budget Tracker V2 🚀

**Enhanced Dashboard with Machine Learning & Adaptive Dark/Light Mode**

## Overview

This is the V2 of the Financial Budget Tracker - a complete rewrite featuring:
- 🤖 **Machine Learning Models** (Random Forest Forecasting & Isolation Forest Anomaly Detection)
- 🎨 **Adaptive UI** (Auto-detects system dark/light mode)
- 📊 **Advanced Visualizations** (Sunburst charts, ML forecasts, contextual anomaly detection)
- 🎯 **Professional Design** (Custom color palette with smooth animations)

## Features

### 1. Data Engineering Pipeline
- Automatic CSV loading with ISO-8859-1 encoding support
- Smart `Amount` recalculation from Debit/Credit columns
- Robust date parsing and validation
- Automatic Month Number & Weekday extraction/conversion

### 2. Machine Learning Capabilities

#### Forecasting Model (Random Forest)
- **Features Used**: Month Number + Weekday
- **Purpose**: Captures seasonal patterns and weekly spending habits
- **Output**: 6-month expense forecast with cumulative balance prediction
- **Minimum Data**: Requires 10+ expense transactions

#### Anomaly Detection (Isolation Forest)
- **Features Used**: Amount (absolute) + Weekday + Category (encoded)
- **Purpose**: Contextual anomaly detection (e.g., $50 on Monday = normal, $50 on Sunday = anomaly)
- **Contamination Rate**: 10% (configurable)
- **Output**: Flagged unusual transactions with detailed view

### 3. Visualizations

#### Balance Evolution Chart
- Historical balance with smooth line
- ML-powered 6-month forecast (dashed line)
- Interactive tooltips with date and amount
- Delta percentage calculation

#### Sunburst Chart (Expense Hierarchy)
- Interactive drill-down: Category → Sub-category
- Proportional sizing based on expense amounts
- Custom color palette matching brand identity
- Hover details with transaction descriptions

#### Anomaly Detection Scatter Plot
- Normal transactions (green dots)
- Anomalies (red X markers)
- Weekday context in tooltips
- Expandable table with anomaly details

### 4. UI/UX Design

#### Adaptive Color System
```css
Dark Mode (default):
- Background: #0A0F27, #121833
- Cards: #1B1F3E
- Accent: #06D998 (emerald), #5D26B6 (purple), #EA6044 (coral)

Light Mode (auto-detected):
- Background: #FFFFFF, #F8F9FA
- Cards: #FFFFFF with subtle shadows
- Same accent colors (high contrast)
```

#### Interactive Elements
- Hover animations on KPI cards (lift effect)
- Smooth color transitions
- Gradient buttons with scale effect
- Fixed footer with shadow

#### Typography
- Font: Inter (Google Fonts)
- Weights: 300-700 for hierarchy
- Uppercase labels with letter spacing

## CSV Format

Expected columns (semicolon-separated):
```
Date;Description;Debit;Credit;Sub-category;Category;Category Type;Month Number;Weekday;Amount
```

### Column Details:
- **Date**: Any standard date format (auto-parsed)
- **Description**: Transaction description (text)
- **Debit**: Negative amounts (optional if Amount provided)
- **Credit**: Positive amounts (optional if Amount provided)
- **Sub-category**: Secondary categorization
- **Category**: Primary categorization
- **Category Type**: Transaction type (Income/Expense)
- **Month Number**: 1-12 (auto-calculated if missing)
- **Weekday**: 1-7 or name (auto-calculated if missing)
- **Amount**: Final amount (auto-calculated from Debit/Credit if needed)

### Amount Logic:
```python
Amount = Credit - Debit
# Negative = Expense
# Positive = Revenue
```

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
streamlit run app.py
```

### 3. Access Dashboard
Open browser at: `http://localhost:8501`

## Usage

### Step 1: Load Data
- **Option A**: Upload CSV via sidebar file uploader
- **Option B**: Place `Dataset.csv` in project root (auto-loaded)

### Step 2: Apply Filters
- **Date Range**: Select start and end dates
- **Categories**: Multi-select categories to analyze

### Step 3: View Insights
- **KPI Cards**: Revenue, Expenses, Balance, Transaction count
- **ML Models**: Automatic training on filtered data
- **Forecasts**: 6-month balance prediction with delta %
- **Anomalies**: Review flagged unusual transactions

### Step 4: Export/Analyze
- All charts are interactive (zoom, pan, download)
- Transaction table is sortable and searchable
- Anomaly details are expandable

## Technical Architecture

### File Structure
```
project/
├── app.py                 # Main application (V2 complete rewrite)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── Dataset.csv           # Optional default data file
```

### Technology Stack
- **Framework**: Streamlit 1.28+
- **Data Processing**: Pandas 2.0+
- **Visualization**: Plotly 5.18+
- **ML**: scikit-learn 1.3+
- **Numerical**: NumPy 1.24+

### Performance Optimizations
- `@st.cache_data` for data loading (prevents re-reads)
- `@st.cache_resource` for ML models (trains once per dataset)
- Efficient date filtering with boolean masks
- Lazy evaluation of expensive operations

## Customization

### Color Palette
Edit the `get_color_palette()` function in `app.py`:
```python
def get_color_palette():
    return {
        'primary': '#06D998',      # Emerald (positive)
        'secondary': '#5D26B6',    # Purple (neutral)
        'tertiary': '#EA6044',     # Coral (negative/alerts)
        # Add your custom colors here
    }
```

### ML Model Parameters
Edit hyperparameters in training functions:
```python
# Forecasting
model = RandomForestRegressor(
    n_estimators=100,  # Number of trees
    max_depth=10,      # Tree depth
    random_state=42
)

# Anomaly Detection
model = IsolationForest(
    contamination=0.1,  # % of anomalies (default 10%)
    random_state=42
)
```

## Browser Compatibility

### Dark/Light Mode Detection
The app uses CSS media queries:
```css
@media (prefers-color-scheme: light) {
    /* Light mode styles */
}
```

**Supported Browsers**:
- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support (macOS auto-switch)
- Mobile: ✅ Responsive design

## Troubleshooting

### Issue: CSV not loading
**Solution**: 
- Check encoding is ISO-8859-1
- Verify semicolon (;) separator
- Ensure Date column exists

### Issue: ML models not training
**Solution**:
- Forecasting needs 10+ expense transactions
- Anomaly detection needs varied categories
- Check data has negative amounts (expenses)

### Issue: Colors look wrong
**Solution**:
- Check system theme settings
- Force dark mode: Add `?embed=true&theme=dark` to URL
- Clear browser cache

### Issue: Footer overlaps content
**Solution**:
- Add bottom padding in main content
- Or disable fixed footer in CSS

## Footer

The footer is fixed to bottom with:
```html
© Copyright - All rights reserved | Financial Budget Tracker V2 | Powered by ML & Adaptive UI
```

Streamlit branding is hidden via CSS:
```css
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
```

## Future Enhancements

Potential V3 features:
- [ ] Budget goal tracking with alerts
- [ ] Multi-currency support
- [ ] Category recommendations (ML-based)
- [ ] Export to PDF/Excel
- [ ] Email alerts for anomalies
- [ ] Historical comparison (YoY, MoM)
- [ ] Drill-down by time period
- [ ] API integration for bank data

## License

All rights reserved © 2026

---

**Developed by**: Senior Full-Stack Data Scientist Team
**Version**: 2.0
**Last Updated**: February 2026