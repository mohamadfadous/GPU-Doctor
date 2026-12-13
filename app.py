import json
from datetime import datetime, timezone
from dataclasses import asdict
import pandas as pd
import psutil
import streamlit as st
from gpu_doctor import demo, read_gpu, warnings
from analysis_engine import analyze, summarize

st.set_page_config(page_title='GPU Doctor 2.0', page_icon='🩺', layout='wide')
st.title('GPU Doctor 2.0')
st.caption('Hardware telemetry • NVIDIA NVML • Read-only diagnostics')
mode = st.sidebar.radio('Data source', ['Demo (simulated)', 'Live NVIDIA'])
index = st.sidebar.number_input('GPU index', min_value=0, value=0, step=1)
threshold = st.sidebar.slider('Temperature warning (°C)', 60, 100, 85)
run = st.sidebar.toggle('Auto refresh', value=True)
key = (mode, index)
if st.session_state.get('source') != key or st.sidebar.button('Clear history'):
    st.session_state.source = key
    st.session_state.history = []

def fmt(v, unit):
    return 'Unavailable' if v is None else f'{v:.1f} {unit}'

@st.fragment(run_every=2 if run else None)
def dashboard():
    simulated = mode.startswith('Demo')
    if simulated: st.info('GPU readings are simulated. CPU and RAM readings are real local measurements.')
    st.button('Refresh now')
    try:
        s = demo() if simulated else read_gpu(index)
    except Exception as e:
        st.error(f'Cannot read NVIDIA GPU: {e}')
        return
    cpu, ram = psutil.cpu_percent(), psutil.virtual_memory().percent
    st.subheader(s.name)
    if s.driver: st.caption(f'Driver: {s.driver}')
    for col, (label, value, unit) in zip(st.columns(4), [('Temperature',s.temperature,'°C'),('GPU load',s.utilization,'%'),('VRAM used',s.used_mb,'MiB'),('Power',s.watts,'W')]):
        col.metric(label, fmt(value,unit))
    for col, (label, value, unit) in zip(st.columns(4), [('Fan',s.fan,'%'),('Graphics clock',s.clock,'MHz'),('CPU load',cpu,'%'),('System RAM',ram,'%')]):
        col.metric(label,fmt(value,unit))
    if s.total_mb and s.used_mb is not None: st.progress(min(1.,max(0.,s.used_mb/s.total_mb)),text=f'VRAM: {s.used_mb:.0f} / {s.total_mb:.0f} MiB')
    row = {'timestamp':datetime.now(timezone.utc).isoformat(),'source':mode,**asdict(s),'cpu':cpu,'ram':ram}
    history = st.session_state.history
    history.append(row)
    st.session_state.history = history = history[-600:]
    alerts = warnings(s,threshold)+analyze(history,threshold)
    st.subheader('Diagnostic signals')
    for alert in alerts: st.warning(alert)
    if not alerts: st.info('No configured warning triggered. This does not certify hardware health.')
    df = pd.DataFrame(history).set_index('timestamp')
    a,b = st.columns(2)
    with a:
        st.subheader('Temperature (°C)'); st.line_chart(df[['temperature']])
        st.subheader('Power (W)'); st.line_chart(df[['watts']])
    with b:
        st.subheader('Utilization (%)'); st.line_chart(df[['utilization','cpu','ram']])
        st.subheader('VRAM (MiB)'); st.line_chart(df[['used_mb']])
    report = {'source':mode,'gpu':s.name,'threshold_c':threshold,'signals':alerts,'summary':summarize(history)}
    st.subheader('Session report')
    st.json(report, expanded=False)
    a,b = st.columns(2)
    a.download_button('Export CSV',df.to_csv(),'gpu_report.csv','text/csv')
    b.download_button('Export JSON',json.dumps(report,indent=2),'diagnostic_report.json','application/json')
    st.dataframe(df.tail(10))
    st.caption('Read-only monitoring. No stress test, fan control, or hardware fault certification.')

dashboard()
