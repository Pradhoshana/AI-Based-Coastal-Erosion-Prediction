# pip install streamlit pandas scikit-learn joblib
# Run: streamlit run app.py
import streamlit as st
import pandas as pd
import joblib

st.set_page_config(page_title='Tamil Nadu Coastal Erosion Monitor', layout='wide')
st.title('Tamil Nadu Coastal Erosion Prediction & Monitoring')
st.caption('Prototype using satellite-derived shoreline observations and ML')
try:
    pack = joblib.load('coastal_erosion_model.joblib')
except FileNotFoundError:
    st.error('Model file missing. Prepare shoreline_observations.csv and run train_model.py first.')
    st.stop()
df, model, codes = pack['data'].copy(), pack['model'], pack['segment_codes']
segment = st.selectbox('Coastal segment', sorted(df['segment_id'].astype(str).unique()))
years_ahead = st.slider('Prediction horizon (years)', 1, 10, 1)
sub = df[df['segment_id'].astype(str)==segment].sort_values('date')
latest = sub.iloc[-1]
future_year = sub['year_num'].max() + years_ahead
Xf = pd.DataFrame({'segment_code':[codes[segment]], 'years_since_start':[future_year-sub['year_num'].min()]})
forecast = float(model.predict(Xf)[0])
change = forecast - float(latest['shoreline_position_m'])
a,b,c = st.columns(3)
a.metric('Latest observation', latest['date'].strftime('%Y-%m-%d'))
b.metric('Predicted shoreline position (m)', f'{forecast:.1f}')
c.metric(f'Predicted change in {years_ahead} year(s)', f'{change:+.1f} m')
st.subheader('Historical shoreline observations')
st.line_chart(sub.set_index('date')['shoreline_position_m'])
st.warning('Interpretation depends on the transect sign convention. Validate shoreline extraction, tide/season effects and model uncertainty. This is not an official hazard forecast.')
