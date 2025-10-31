# Hinge Data Analyzer 💕

A Streamlit web app for analyzing your Hinge dating app data. Visualize your match statistics, compare commented vs plain likes, and get insights into your dating patterns.

## Features

- 📊 **Overview Statistics**: Total likes sent, matches made, match rates
- 📈 **Interactive Visualizations**: 
  - Pie charts for likes sent/received breakdown
  - Bar chart comparing commented vs plain likes performance
- 💬 **Comment Analysis**: See if adding comments to your likes improves match rates
- 📋 **Detailed Statistics Table**: Comprehensive breakdown of all metrics

## Setup

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app:**
   ```bash
   streamlit run app.py
   ```

3. **Open in browser:**
   The app will automatically open at `http://localhost:8501`

### Deployment (Streamlit Cloud)

1. Push this repository to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Connect your GitHub repository
4. Deploy!

## Usage

1. Export your Hinge data:
   - Open Hinge app → Settings → Account Settings → "Download my data"
   - Wait for email with export zip file
   - Unzip and locate the JSON file

2. Upload the JSON file using the sidebar in the app

3. View your personalized analytics!

## Privacy

- All data processing happens locally or in your deployed instance
- No data is stored or transmitted to third parties
- Uploaded files are processed in memory and not saved to disk

## Requirements

- Python 3.8+
- Streamlit
- Pandas
- Matplotlib
- NumPy

## License

MIT

