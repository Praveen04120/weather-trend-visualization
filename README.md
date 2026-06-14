# Weather Trend Visualization Dashboard

A professional Streamlit dashboard for analyzing historical weather data and visualizing temperature trends over time using time-series analysis. This project is ideal for internship submissions and GitHub portfolios.

## Features
- **Data Upload**: Upload your own CSV containing historical weather data (must include 'Date', 'High Temperature', 'Low Temperature', 'Average Temperature').
- **Auto-Generation**: If no file is uploaded, the app automatically generates a realistic 1-year sample dataset.
- **Interactive Visualizations**: Includes monthly trend charts for High, Low, and Average temperatures, and a comparison chart.
- **KPI Metrics**: Displays Highest/Lowest recorded temperatures, Average Annual Temperature, and the Hottest Month.
- **Responsive Dark UI**: Designed with a professional, dark theme inspired by premium analytical dashboards.
- **Export Capabilities**: Easily download your filtered weather data as a CSV file.

## Setup & Installation

1. **Clone the repository** (or download the files):
   ```bash
   git clone <your-repo-url>
   cd "Weather Trend Visualization"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

## Technologies Used
- **Python**: Core programming language.
- **Pandas**: Data manipulation and analysis.
- **Matplotlib & Seaborn**: Data visualization.
- **Streamlit**: Web application framework.

## Data Structure
The app expects a CSV with the following columns (if providing custom data):
- `Date` (Format: YYYY-MM-DD)
- `High Temperature` (Numeric)
- `Low Temperature` (Numeric)
- `Average Temperature` (Numeric)
