import json
import math
import random
import re
import threading
import time
from collections import deque
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import serial
import serial.tools.list_ports
import streamlit as st

# ============================================================
# STP SENTINEL — COMMAND CENTRE V3
# Live parser supports:
#  1) Existing text sketch (DHT11 + sound)
#  2) Future JSON line with pressure/voltage/current/vibration
# Demo simulator is synthetic and clearly separated from USB Live.
# ============================================================

st.set_page_config(
    page_title="STP Sentinel | Command Centre",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- DESIGN SYSTEM --------------------
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root {
 --bg:#07111d; --panel:#101e2e; --panel2:#14263a; --line:#29415a;
 --muted:#91a7bc; --text:#eaf2f8; --mint:#5be0bd; --cyan:#69c8f4;
 --amber:#ffc873; --red:#ff7586; --violet:#b8a1ff;
}
html,body,[class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {
 background:
 radial-gradient(ellipse at 85% 0%,rgba(36,132,118,.13),transparent 32%),
 radial-gradient(ellipse at 0% 45%,rgba(34,86,139,.12),transparent 38%),
 var(--bg);
 color:var(--text);
}
[data-testid="stHeader"]{background:rgba(7,17,29,.9);}
[data-testid="stSidebar"]{background:#0b1928;border-right:1px solid #243a50;}
.block-container{max-width:1660px;padding-top:1.15rem;padding-bottom:2.5rem;}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;color:var(--text)!important;}
.hero{
 position:relative;overflow:hidden;border-radius:22px;padding:25px 28px 22px;margin-bottom:15px;
 background:linear-gradient(112deg,#122d42 0%,#103b3b 55%,#192a45 100%);
 border:1px solid rgba(91,224,189,.25);box-shadow:0 20px 55px rgba(0,0,0,.2);
}
.hero:after{content:"";position:absolute;right:-70px;top:-150px;width:330px;height:330px;border-radius:50%;
 border:1px solid rgba(91,224,189,.2);box-shadow:0 0 0 34px rgba(91,224,189,.035),0 0 0 72px rgba(91,224,189,.025);}
.kicker{font:700 10px 'DM Mono',monospace;color:var(--mint);letter-spacing:.21em;text-transform:uppercase;}
.hero-title{font:700 36px 'Space Grotesk',sans-serif;color:#f6f9fc;letter-spacing:-.04em;margin-top:7px;}
.hero-sub{font-size:13px;color:#abc1d2;margin-top:5px;}
.hero-chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;}
.chip{border:1px solid rgba(187,216,230,.18);background:rgba(7,21,32,.28);border-radius:999px;
 padding:5px 9px;color:#c8dce7;font:10px 'DM Mono',monospace;letter-spacing:.05em;}
.strip{display:flex;align-items:center;gap:9px;padding:10px 13px;border:1px solid var(--line);
 background:#101e2e;border-radius:12px;margin:10px 0 14px;color:#bdd0df;font-size:12px;}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;}
.dot-on{background:#5be0bd;box-shadow:0 0 12px #5be0bd;}
.dot-demo{background:#ffc873;box-shadow:0 0 12px #ffc873;}
.dot-off{background:#71849a;}
.dot-bad{background:#ff7586;box-shadow:0 0 12px #ff7586;}
.badge{display:inline-block;padding:5px 9px;border-radius:999px;font:700 10px 'DM Mono',monospace;letter-spacing:.06em;}
.good{background:#123e35;color:#94f0d0;border:1px solid #276b5b;}
.demo{background:#483819;color:#ffdc9a;border:1px solid #775a25;}
.pending{background:#243448;color:#bdcbd8;border:1px solid #3b526b;}
.warn{background:#493a1e;color:#ffda91;border:1px solid #78602a;}
.danger{background:#4b202b;color:#ff9eac;border:1px solid #803846;}
.metric-card{background:linear-gradient(150deg,#14283e,#101c2c);border:1px solid #2b435c;border-radius:16px;
 padding:15px 17px;min-height:129px;box-shadow:0 8px 24px rgba(0,0,0,.12);}
.metric-label{display:flex;justify-content:space-between;color:#a5b9cb;text-transform:uppercase;
 letter-spacing:.09em;font-size:10px;font-weight:700;}
.metric-icon{font-size:16px;color:var(--mint);}
.metric-value{font:700 29px 'Space Grotesk',sans-serif;color:#f4f8fc;margin-top:12px;letter-spacing:-.04em;}
.metric-unit{font:11px 'DM Mono',monospace;color:#93a9bd;margin-left:4px;}
.metric-note{font-size:10px;color:#8097ad;margin-top:6px;}
.section{display:flex;justify-content:space-between;align-items:center;margin:21px 0 10px;}
.section strong{font:600 18px 'Space Grotesk',sans-serif;color:#edf4fa;}
.section span{font:10px 'DM Mono',monospace;color:#7f97ad;text-transform:uppercase;letter-spacing:.12em;}
.panel{background:#101e2e;border:1px solid #283f57;border-radius:15px;padding:15px 17px;}
.muted{color:#8fa5ba;font-size:11px;}
.small{font-size:12px;color:#afc1d0;}
.stButton>button{border:1px solid #318f77;background:#146a57;color:white;border-radius:10px;min-height:40px;font-weight:700;}
.stButton>button:hover{background:#1b7f68;color:white;border-color:#5be0bd;}
.stDownloadButton>button{border:1px solid #36536e;background:#162b40;color:#e5eef7;border-radius:10px;}
div[data-testid="stMetric"]{background:#14263a;border:1px solid #29415a;border-radius:13px;padding:12px 15px;}
div[data-testid="stMetricLabel"]{color:#afc1d0;}
div[data-testid="stMetricValue"]{color:#f3f7fb;font-family:'Space Grotesk',sans-serif;}
[data-testid="stDataFrame"]{border:1px solid #29415a;border-radius:10px;overflow:hidden;}
hr{border-color:#263d55;}
footer{visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# -------------------- SESSION STATE --------------------
if "stp_v3" not in st.session_state:
    st.session_state.stp_v3 = {
        "lock": threading.Lock(),
        "stop": threading.Event(),
        "thread": None,
        "serial": None,
        "status": "Disconnected",
        "error": "",
        "latest": {},
        "history": deque(maxlen=1500),
        "raw": deque(maxlen=100),
        "events": deque(maxlen=150),
        "last_state": {},
        "mode": "Demo Simulation",
        "sim_config": {},
    }
S = st.session_state.stp_v3


def parse_json_line(text):
    try:
        obj = json.loads(text)
    except Exception:
        return None
    if not isinstance(obj, dict):
        return None
    aliases = {
        "temperature_c": ["temperature_c", "temperature"],
        "humidity_pct": ["humidity_pct", "humidity"],
        "sound_adc_pp": ["sound_adc_pp", "sound"],
        "pressure_kpa": ["pressure_kpa", "pressure"],
        "voltage_v": ["voltage_v", "voltage", "voltage_rms_v"],
        "current_a": ["current_a", "current", "current_rms_a"],
        "vibration_rms": ["vibration_rms", "vibration"],
        "airflow_lpm": ["airflow_lpm", "airflow"],
    }
    sample = {"timestamp": datetime.now(), "source": "USB LIVE"}
    for target, names in aliases.items():
        for name in names:
            if name in obj:
                try:
                    sample[target] = float(obj[name])
                except (ValueError, TypeError):
                    pass
                break
    if len(sample) > 2:
        return sample
    return None


def parse_text_line(line, pending):
    text = line.strip()
    if not text:
        return None
    checks = [
        (r"Temperature:\s*(-?\d+(?:\.\d+)?)\s*C", "temperature_c", float),
        (r"Humidity:\s*(-?\d+(?:\.\d+)?)\s*%", "humidity_pct", float),
        (r"Sound\s*level\s*\(peak-to-peak ADC\):\s*(\d+)", "sound_adc_pp", int),
    ]
    for pattern, key, cast in checks:
        m = re.search(pattern, text, re.I)
        if m:
            pending[key] = cast(m.group(1))
            if key == "sound_adc_pp":
                return {"timestamp": datetime.now(), "source": "USB LIVE", **pending.copy()}
            return None
    return None


def serial_reader(port, baud, state, stop_event):
    pending = {}
    ser = None
    try:
        ser = serial.Serial(port=port, baudrate=baud, timeout=1, write_timeout=1,
                            dsrdtr=False, rtscts=False)
        with state["lock"]:
            state["serial"] = ser
            state["status"] = f"Connected · {port} · {baud}"
            state["error"] = ""
        time.sleep(2)
        while not stop_event.is_set():
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            with state["lock"]:
                state["raw"].append(f"{datetime.now():%H:%M:%S}  {line}")
            sample = parse_json_line(line) or parse_text_line(line, pending)
            if sample:
                with state["lock"]:
                    state["latest"] = sample
                    state["history"].append(sample)
    except Exception as exc:
        with state["lock"]:
            state["status"] = "Connection error"
            state["error"] = str(exc)
    finally:
        try:
            if ser is not None and ser.is_open:
                ser.close()
        except Exception:
            pass
        with state["lock"]:
            state["serial"] = None
            if state["status"].startswith("Connected"):
                state["status"] = "Disconnected"


def connect_serial(port, baud):
    thread = S.get("thread")
    if thread is not None and thread.is_alive():
        return False, "A serial reader is already active. Disconnect before reconnecting."
    S["stop"] = threading.Event()
    thread = threading.Thread(target=serial_reader, args=(port, baud, S, S["stop"]), daemon=True)
    S["thread"] = thread
    thread.start()
    return True, ""


def disconnect_serial():
    S["stop"].set()
    try:
        ser = S.get("serial")
        if ser is not None and ser.is_open:
            ser.close()
    except Exception:
        pass
    with S["lock"]:
        S["serial"] = None
        S["status"] = "Disconnected"


# -------------------- SIMULATOR --------------------
def simulate_run(cfg, n=180):
    rng = random.Random()
    now = datetime.now()
    rows = []
    scenario = cfg["scenario"]
    depth_cm = cfg["depth_cm"]
    obstruction = cfg["obstruction_pct"] / 100.0
    leak = cfg["leak_pct"] / 100.0
    nominal_voltage = cfg["supply_voltage"]
    rated_current = cfg["rated_current"]
    base_flow = cfg["base_flow"]
    supply_type = cfg["supply_type"]

    voltage_factor = 1.0
    blockage_factor = obstruction
    leak_factor = leak
    clog_factor = 0.0
    vibration_factor = 0.0
    current_factor = 1.0

    if scenario == "Partial blockage":
        blockage_factor = max(obstruction, 0.35)
    elif scenario == "Severe blockage":
        blockage_factor = max(obstruction, 0.78)
    elif scenario == "Air-line leak":
        leak_factor = max(leak, 0.60)
    elif scenario == "Diffuser fouling":
        clog_factor = 1.0
    elif scenario == "Low supply voltage":
        voltage_factor = 0.88
    elif scenario == "High motor load":
        current_factor = 1.5
    elif scenario == "Mechanical imbalance":
        vibration_factor = 1.0
    elif scenario == "Combined fault":
        blockage_factor = max(obstruction, 0.45)
        leak_factor = max(leak, 0.25)
        current_factor = 1.25
        vibration_factor = 0.75

    hydrostatic_kpa = 0.0981 * depth_cm
    # Simplified teaching model: diffuser and tubing losses are illustrative.
    base_pressure = hydrostatic_kpa + 1.25 + 0.35
    obstruction_pressure_add = 4.0 * blockage_factor
    diffuser_pressure_add = 2.8 * clog_factor
    leak_pressure_subtract = 1.4 * leak_factor
    nominal_pressure = max(0.1, base_pressure + obstruction_pressure_add +
                           diffuser_pressure_add - leak_pressure_subtract)

    voltage_nominal = nominal_voltage * voltage_factor
    airflow_factor = (1.0 - 0.70 * blockage_factor) * (1.0 - 0.48 * leak_factor)
    airflow_factor *= (1.0 - 0.58 * clog_factor)
    airflow_factor *= 0.78 if scenario == "Low supply voltage" else 1.0
    airflow_factor = max(0.04, min(1.1, airflow_factor))
    nominal_flow = base_flow * airflow_factor

    # This is a demonstrator model, not a predictive pump model.
    current_nominal = rated_current * current_factor
    if scenario == "Partial blockage" or scenario == "Severe blockage":
        current_nominal *= 1.0 + 0.12 * blockage_factor
    if scenario == "Low supply voltage":
        current_nominal *= 1.08

    vibration_nominal = 0.65 + 0.45 * blockage_factor + 0.5 * clog_factor + 2.4 * vibration_factor
    if scenario == "High motor load":
        vibration_nominal += 0.8

    for i in range(n):
        elapsed = i
        wave = math.sin(i / 9.0) * 0.035
        noise_p = rng.gauss(0, 0.055)
        noise_v = rng.gauss(0, nominal_voltage * (0.004 if supply_type == "AC" else 0.006))
        noise_i = rng.gauss(0, max(0.008, rated_current * 0.025))
        noise_flow = rng.gauss(0, 0.22)
        noise_vib = abs(rng.gauss(0, 0.07))
        p = max(0.0, nominal_pressure + wave + noise_p)
        v = max(0.0, voltage_nominal + noise_v)
        curr = max(0.0, current_nominal + noise_i)
        flow = max(0.0, nominal_flow + noise_flow)
        vib = max(0.0, vibration_nominal + noise_vib)
        temp = 28.0 + 0.7 * math.sin(i / 24.0) + rng.gauss(0, 0.12)
        humidity = 56.0 + 1.8 * math.sin(i / 31.0) + rng.gauss(0, 0.35)
        sound = int(max(0, min(4095, 170 + 120 * vib + rng.gauss(0, 35))))
        rows.append({
            "timestamp": now - timedelta(seconds=(n - i - 1)),
            "pressure_kpa": round(p, 3),
            "voltage_v": round(v, 2),
            "current_a": round(curr, 3),
            "airflow_lpm": round(flow, 2),
            "vibration_rms": round(vib, 3),
            "temperature_c": round(temp, 1),
            "humidity_pct": round(humidity, 1),
            "sound_adc_pp": sound,
            "source": "SIMULATED",
            "scenario": scenario,
        })
    return rows


# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("## STP SENTINEL")
    st.caption("COMMAND CENTRE  /  KAINOTOMOS · eYIC #1369")
    mode = st.radio("Data source", ["Demo Simulation", "USB Live"], index=0,
                    help="Demo Simulation generates illustrative data. USB Live reads from the ESP32-S3.")
    st.markdown("---")
    if mode == "USB Live":
        ports = list(serial.tools.list_ports.comports())
        labels = [f"{p.device} — {p.description}" for p in ports]
        if labels:
            selection = st.selectbox("ESP32-S3 COM port", labels)
            chosen_port = selection.split(" — ", 1)[0]
        else:
            chosen_port = st.text_input("ESP32-S3 COM port", "COM3")
        baud = st.selectbox("Baud rate", [115200, 9600, 57600, 230400], index=0)
        a, b = st.columns(2)
        with a:
            if st.button("Connect", use_container_width=True):
                ok, msg = connect_serial(chosen_port.strip(), baud)
                if not ok:
                    st.warning(msg)
                else:
                    st.toast("Connection requested.")
        with b:
            if st.button("Disconnect", use_container_width=True):
                disconnect_serial()
    else:
        st.info("Simulation mode is isolated from the physical COM port.")
    st.markdown("---")
    st.markdown("### Signal thresholds")
    st.caption("Interface thresholds for demonstration; calibrate with real sensor data.")
    warning_threshold = st.number_input("Pressure warning · kPa", min_value=0.0, max_value=40.0,
                                        value=8.0, step=0.5)
    alert_threshold = st.number_input("Pressure alert · kPa", min_value=0.0, max_value=40.0,
                                      value=12.0, step=0.5)
    sound_warning = st.number_input("Sound warning · ADC p-p", min_value=0, max_value=4095,
                                    value=500, step=25)
    sound_alert = st.number_input("Sound alert · ADC p-p", min_value=0, max_value=4095,
                                  value=1000, step=25)
    st.markdown("---")
    with st.expander("Session controls"):
        if st.button("Clear session data", use_container_width=True):
            with S["lock"]:
                S["history"].clear()
                S["latest"] = {}
                S["raw"].clear()
                S["events"].clear()
                S["last_state"] = {}
            st.toast("Session cleared.")


# -------------------- HEADER --------------------
st.markdown("""
<div class="hero">
 <div class="kicker">KAINOTOMOS  /  eYIC #1369  /  ENGINEERING DEVELOPMENT</div>
 <div class="hero-title">STP Sentinel <span style="color:#5be0bd">/</span> Command Centre</div>
 <div class="hero-sub">Aeration diagnostics research rig · Pneumatic process · Electrical sensing · Edge analytics</div>
 <div class="hero-chips">
  <span class="chip">ESP32-S3 SENSOR NODE</span>
  <span class="chip">RASPBERRY PI 4 EDGE HOST</span>
  <span class="chip">BUILD V3.0</span>
  <span class="chip">PRESSURE · VOLTAGE · CURRENT</span>
 </div>
</div>
""", unsafe_allow_html=True)

if mode == "Demo Simulation":
    st.warning("SIMULATION MODE — all generated readings are synthetic engineering examples, not measurements from your ESP32 or a real STP.")
else:
    if S["status"].startswith("Connected"):
        st.success(f"USB serial connected · {S['status']}")
    elif S["status"] == "Connection error":
        st.error(f"Serial error · {S['error']}")
    else:
        st.info("ESP32-S3 offline. Connect the board from the sidebar. Current firmware only sends DHT + sound text readings; additional channels require updated firmware.")


# -------------------- TABS --------------------
tab_control, tab_sim, tab_circuit, tab_sensors, tab_data = st.tabs([
    "◈  Control room",
    "⚙  Simulation lab",
    "⌘  System circuit",
    "▤  Sensor engineering",
    "▥  Data & events",
])


def add_state_events(latest):
    thresholds = {
        "Pressure": (latest.get("pressure_kpa"), warning_threshold, alert_threshold),
        "Sound": (latest.get("sound_adc_pp"), sound_warning, sound_alert),
    }
    with S["lock"]:
        for name, (value, warn, alarm) in thresholds.items():
            if value is None:
                continue
            state = "ALERT" if value >= alarm else ("WARNING" if value >= warn else "NORMAL")
            prev = S["last_state"].get(name)
            if prev != state:
                S["events"].appendleft({
                    "time": datetime.now(), "channel": name, "state": state,
                    "value": value, "source": latest.get("source", "UNKNOWN")
                })
                S["last_state"][name] = state


# -------------------- CONTROL ROOM --------------------
with tab_control:
    if mode == "Demo Simulation" and "demo_generated" in st.session_state:
        pass
    with S["lock"]:
        latest = dict(S["latest"])
        samples = list(S["history"])
        status = S["status"]
    add_state_events(latest)
    with S["lock"]:
        events = list(S["events"])

    if mode == "Demo Simulation":
        stream_status, dot = "SIMULATED DATA", "dot-demo"
        source_badge = '<span class="badge demo">SYNTHETIC · DEMO</span>'
    elif status.startswith("Connected"):
        stream_status, dot = "USB SERIAL STREAM", "dot-on"
        source_badge = '<span class="badge good">HARDWARE · LIVE</span>'
    else:
        stream_status, dot = "DEVICE OFFLINE", "dot-off"
        source_badge = '<span class="badge pending">AWAITING DEVICE</span>'

    latest_time = latest.get("timestamp")
    last_seen = latest_time.strftime("%H:%M:%S") if latest_time else "—"
    st.markdown(
        f'<div class="strip"><span class="dot {dot}"></span><b>{stream_status}</b>'
        f'<span style="margin-left:auto">LAST SAMPLE · {last_seen}</span> {source_badge}</div>',
        unsafe_allow_html=True
    )

    values = [
        ("AIR PRESSURE", latest.get("pressure_kpa"), "kPa", "PRESSURE MODULE · MODEL TO VERIFY", "◉"),
        ("SUPPLY VOLTAGE", latest.get("voltage_v"), "V", "ZMPT101B AC / DC DIVIDER", "ϟ"),
        ("MOTOR CURRENT", latest.get("current_a"), "A", "ACS712 HALL CURRENT SENSOR", "∿"),
        ("AIRFLOW ESTIMATE", latest.get("airflow_lpm"), "L/min", "SIMULATED / FUTURE FLOW CHANNEL", "⇢"),
        ("VIBRATION RMS", latest.get("vibration_rms"), "mm/s", "FUTURE ACCELEROMETER CHANNEL", "⌁"),
        ("SOUND VARIATION", latest.get("sound_adc_pp"), "ADC p-p", "SOUND MODULE · GPIO 5", "♪"),
    ]
    metric_cols = st.columns(3, gap="medium")
    for idx, (label, value, unit, note, icon) in enumerate(values):
        with metric_cols[idx % 3]:
            shown = f"{value:.2f}" if value is not None else "—"
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}<span class="metric-icon">{icon}</span></div>'
                f'<div class="metric-value">{shown}<span class="metric-unit">{unit}</span></div>'
                f'<div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True
            )
    st.markdown('<div class="section"><strong>Operating overview</strong><span>Signal analysis · session</span></div>',
                unsafe_allow_html=True)

    if samples:
        df = pd.DataFrame(samples)
        if "timestamp" in df:
            df = df.sort_values("timestamp")
        c1, c2 = st.columns([1.7, 1], gap="large")
        with c1:
            st.markdown("**Multi-channel trends**")
            fig = go.Figure()
            palette = {
                "pressure_kpa": ("Pressure · kPa", "#5be0bd"),
                "voltage_v": ("Voltage · V", "#69c8f4"),
                "current_a": ("Current · A", "#ffc873"),
            }
            for key, (label, color) in palette.items():
                if key in df and df[key].notna().any():
                    fig.add_trace(go.Scatter(
                        x=df["timestamp"], y=df[key], mode="lines", name=label,
                        line=dict(color=color, width=2.1)
                    ))
            fig.update_layout(
                height=340, margin=dict(l=8, r=8, t=12, b=8),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#b7c9d8", family="DM Sans"),
                xaxis=dict(showgrid=False, linecolor="#2a4159"),
                yaxis=dict(gridcolor="rgba(145,167,188,.13)", zeroline=False),
                legend=dict(orientation="h", y=1.12, x=0), hovermode="x unified"
            )
            if fig.data:
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("No pressure / voltage / current records yet. Run the simulator or update the firmware to send these channels.")
        with c2:
            st.markdown("**Channel coverage**")
            coverage = [
                ("Temperature / humidity", "Available in current firmware", "good"),
                ("Sound analogue", "Available in current firmware", "good"),
                ("Pressure", "New sensor integration pending", "pending"),
                ("Voltage", "Sensor type depends on pump AC/DC", "pending"),
                ("Current", "ACS712 variant to confirm", "pending"),
                ("Vibration", "Sensor selection pending", "pending"),
            ]
            for name, detail, badge in coverage:
                st.markdown(
                    f'<div style="padding:9px 0;border-bottom:1px solid #263c53">'
                    f'<div style="display:flex;justify-content:space-between;gap:8px">'
                    f'<b style="font-size:12px;color:#e4edf5">{name}</b>'
                    f'<span class="badge {"good" if badge=="good" else "pending"}">'
                    f'{"READY" if badge=="good" else "PLANNED"}</span></div>'
                    f'<div class="muted">{detail}</div></div>',
                    unsafe_allow_html=True
                )
    else:
        st.markdown('<div class="panel small">No data yet. Open Simulation Lab to generate a scenario, or connect the ESP32 in USB Live mode.</div>',
                    unsafe_allow_html=True)


# -------------------- SIMULATION LAB --------------------
with tab_sim:
    st.markdown('<div class="section"><strong>Interactive engineering simulator</strong><span>Illustrative model · not calibrated</span></div>',
                unsafe_allow_html=True)
    st.info("This lab creates synthetic readings so the dashboard can be explored before hardware is ready. It is not a validated blower model and must not be used for safety decisions.")
    with st.form("sim_form"):
        left, right = st.columns(2, gap="large")
        with left:
            scenario = st.selectbox("Fault / operating scenario", [
                "Normal operation", "Partial blockage", "Severe blockage",
                "Air-line leak", "Diffuser fouling", "Low supply voltage",
                "High motor load", "Mechanical imbalance", "Combined fault"
            ])
            supply_type = st.radio("Pump supply type", ["DC", "AC"], horizontal=True,
                                   help="Select AC only if your proposed pump is AC-powered.")
            if supply_type == "AC":
                supply_voltage = st.slider("Nominal AC supply (V RMS)", 180.0, 260.0, 230.0, 1.0)
            else:
                supply_voltage = st.slider("Nominal DC supply (V)", 5.0, 24.0, 12.0, 0.5)
            rated_current = st.number_input("Illustrative rated pump current (A)", 0.05, 30.0,
                                            0.80 if supply_type == "DC" else 0.25, 0.05)
            base_flow = st.number_input("Illustrative free-air flow (L/min)", 1.0, 100.0, 18.0, 1.0)
        with right:
            depth_cm = st.slider("Diffuser submergence depth (cm)", 5, 80, 20, 1)
            obstruction_pct = st.slider("Pipeline restriction (%)", 0, 100, 35, 5)
            leak_pct = st.slider("Leak opening severity (%)", 0, 100, 35, 5)
            pump_label = st.text_input("Test rig label", "Aquarium pump test rig")
            n_samples = st.select_slider("Simulation duration", options=[30, 60, 120, 180, 300],
                                         value=120, format_func=lambda x: f"{x} seconds")
        run_sim = st.form_submit_button("▶  Run simulation", use_container_width=True)

    if run_sim:
        config = {
            "scenario": scenario, "supply_type": supply_type,
            "supply_voltage": supply_voltage, "rated_current": rated_current,
            "base_flow": base_flow, "depth_cm": depth_cm,
            "obstruction_pct": obstruction_pct, "leak_pct": leak_pct,
            "pump_label": pump_label,
        }
        records = simulate_run(config, n=n_samples)
        with S["lock"]:
            S["history"].clear()
            S["events"].clear()
            S["raw"].clear()
            S["latest"] = records[-1]
            S["history"].extend(records)
            S["last_state"] = {}
        st.session_state["demo_generated"] = True
        st.session_state["demo_config"] = config
        st.success(f"Generated {len(records)} synthetic samples for: {scenario}. Switch to Control Room to inspect the trends.")

    if "demo_config" in st.session_state:
        cfg = st.session_state["demo_config"]
        st.markdown('<div class="section"><strong>Latest simulation configuration</strong><span>demo data</span></div>',
                    unsafe_allow_html=True)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Scenario", cfg["scenario"])
        k2.metric("Pump model", cfg["supply_type"])
        k3.metric("Water depth", f'{cfg["depth_cm"]} cm')
        k4.metric("Nominal supply", f'{cfg["supply_voltage"]:.1f} V')
        with S["lock"]:
            records = list(S["history"])
        df = pd.DataFrame(records) if records else pd.DataFrame()
        if not df.empty:
            st.markdown("**Simulated pneumatic and electrical response**")
            c1, c2 = st.columns(2)
            with c1:
                f1 = go.Figure()
                f1.add_trace(go.Scatter(x=df.timestamp, y=df.pressure_kpa, name="Pressure (kPa)",
                                        line=dict(color="#5be0bd", width=2.3)))
                f1.add_trace(go.Scatter(x=df.timestamp, y=df.airflow_lpm, name="Airflow (L/min)",
                                        yaxis="y2", line=dict(color="#69c8f4", width=2.1)))
                f1.update_layout(
                    height=330, margin=dict(l=8,r=8,t=20,b=8),
                    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#b7c9d8"),hovermode="x unified",
                    xaxis=dict(showgrid=False),
                    yaxis=dict(title="Pressure (kPa)",gridcolor="rgba(145,167,188,.13)"),
                    yaxis2=dict(title="Airflow (L/min)",overlaying="y",side="right",showgrid=False),
                    legend=dict(orientation="h",y=1.12,x=0),
                )
                st.plotly_chart(f1,use_container_width=True,config={"displayModeBar":False})
            with c2:
                f2 = go.Figure()
                f2.add_trace(go.Scatter(x=df.timestamp,y=df.voltage_v,name="Voltage",line=dict(color="#69c8f4",width=2.2)))
                f2.add_trace(go.Scatter(x=df.timestamp,y=df.current_a,name="Current",yaxis="y2",
                                        line=dict(color="#ffc873",width=2.2)))
                f2.update_layout(
                    height=330,margin=dict(l=8,r=8,t=20,b=8),
                    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#b7c9d8"),hovermode="x unified",
                    xaxis=dict(showgrid=False),
                    yaxis=dict(title="Voltage (V)",gridcolor="rgba(145,167,188,.13)"),
                    yaxis2=dict(title="Current (A)",overlaying="y",side="right",showgrid=False),
                    legend=dict(orientation="h",y=1.12,x=0),
                )
                st.plotly_chart(f2,use_container_width=True,config={"displayModeBar":False})
            st.caption("All traces are generated by a simplified illustrative model; no sensor is connected in Demo Simulation mode.")


# -------------------- SYSTEM CIRCUIT --------------------
with tab_circuit:
    st.markdown('<div class="section"><strong>Whole-project system circuit</strong><span>Conceptual block-level diagram</span></div>',
                unsafe_allow_html=True)
    st.warning("This is a system architecture / signal-flow diagram, not a wiring or mains-installation drawing. Do not wire 230 V AC circuits from this illustration. Mains measurement must use correctly rated, enclosed equipment and qualified electrical supervision.")
    supply_view = st.radio("View electrical topology", ["12 V / low-voltage DC prototype", "230 V AC blower concept"],
                           horizontal=True)
    fig = go.Figure()
    # Areas
    fig.add_shape(type="rect",x0=0.2,y0=3.5,x1=9.8,y1=7.8,
                  line=dict(color="#31536d",width=1),fillcolor="rgba(34,83,110,.08)")
    fig.add_shape(type="rect",x0=0.2,y0=0.25,x1=9.8,y1=3.15,
                  line=dict(color="#3e665e",width=1),fillcolor="rgba(37,105,86,.07)")
    fig.add_annotation(x=0.45,y=7.48,text="PNEUMATIC PROCESS  /  AIR PATH",showarrow=False,
                       font=dict(color="#73d7c1",size=11))
    fig.add_annotation(x=0.45,y=2.83,text="ELECTRICAL SENSING  /  COMPUTE  /  DATA",showarrow=False,
                       font=dict(color="#83c4ea",size=11))

    def node(x,y,w,h,title,sub,color="#173047"):
        fig.add_shape(type="rect",x0=x-w/2,y0=y-h/2,x1=x+w/2,y1=y+h/2,
                      line=dict(color=color,width=1.5),fillcolor="rgba(19,39,58,.96)")
        fig.add_annotation(x=x,y=y+0.18,text=f"<b>{title}</b>",showarrow=False,
                           font=dict(color="#edf5fb",size=11))
        fig.add_annotation(x=x,y=y-0.22,text=sub,showarrow=False,
                           font=dict(color="#9db5c9",size=9))
    def line(x1,y1,x2,y2,color,width=2,dash=None):
        fig.add_shape(type="line",x0=x1,y0=y1,x1=x2,y1=y2,
                      line=dict(color=color,width=width,dash=dash or "solid"))
    # Pneumatic path
    node(1.15,5.7,1.35,1.05,"AIR PUMP","blower / compressor","#4f826f")
    node(3.3,5.7,1.65,1.05,"PRESSURE TAP","sensor port","#4f826f")
    node(5.55,5.7,1.65,1.05,"TEST VALVES","restriction / leak","#8b7544")
    node(8.35,5.7,1.75,1.05,"TANK + DIFFUSER","open water tank","#4f826f")
    line(1.83,5.7,2.47,5.7,"#69c8f4",4)
    line(4.13,5.7,4.73,5.7,"#69c8f4",4)
    line(6.38,5.7,7.46,5.7,"#69c8f4",4)
    # Sensor bubbles
    node(3.3,4.25,1.65,.75,"PRESSURE SENSOR","model / range verify","#347b79")
    line(3.3,5.17,3.3,4.65,"#5be0bd",2)
    node(1.15,1.75,1.55,.78,"POWER SOURCE","DC supply / AC mains","#3d7194")
    node(3.4,1.75,1.75,.78,"VOLTAGE SENSOR","ZMPT101B (AC only)","#3d7194")
    node(5.7,1.75,1.75,.78,"CURRENT SENSOR","ACS712 · series path","#8b7544")
    node(8.15,1.75,1.55,.78,"ESP32-S3","sensor acquisition","#347b79")
    node(9.35,3.0,1.0,.70,"RPI 4","edge host","#625c91")
    node(8.1,3.0,1.25,.70,"DASHBOARD","alerts / trends","#625c91")
    # Electrical signal / power conceptual lines
    line(1.93,1.75,2.52,1.75,"#69c8f4",3)
    line(3.4,2.15,3.4,2.45,"#69c8f4",2,dash="dot")
    line(4.29,1.75,4.82,1.75,"#ffc873",3)
    line(6.59,1.75,7.35,1.75,"#5be0bd",3)
    # Sensor-to-ESP32 signal bus (conceptual)
    line(4.0,4.25,7.7,2.32,"#5be0bd",2,dash="dot")
    line(5.7,2.15,7.35,1.95,"#ffc873",2,dash="dot")
    line(3.4,1.35,7.7,1.35,"#69c8f4",1.5,dash="dot")
    line(8.15,2.18,8.15,2.63,"#b8a1ff",2)
    line(8.75,3.0,8.85,3.0,"#b8a1ff",2)
    # Context notes
    fig.add_annotation(x=8.35,y=4.75,text="Air bubbles into water",showarrow=False,
                       font=dict(color="#9db5c9",size=9))
    fig.add_annotation(x=5.7,y=.72,text="ACS712 measured conductor is in series with the load; signal output is conditioned before MCU ADC.",
                       showarrow=False,font=dict(color="#9db5c9",size=9))
    fig.add_annotation(x=3.4,y=.98,text="AC: ZMPT101B  |  DC: voltage divider / DC voltage sensor",
                       showarrow=False,font=dict(color="#9db5c9",size=9))
    fig.update_layout(
        height=640,margin=dict(l=5,r=5,t=5,b=5),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=(0,10),visible=False,fixedrange=True),
        yaxis=dict(range=(0,8),visible=False,fixedrange=True,scaleanchor="x"),
        showlegend=False,
    )
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    st.markdown("**Existing ESP32-S3 pin assignments from your wiring table**")
    existing = pd.DataFrame([
        ["DHT11 DATA","GPIO 4","Existing circuit"],
        ["Sound sensor AO","GPIO 5","Existing circuit"],
        ["Green LED","GPIO 6","Existing circuit"],
        ["Yellow LED","GPIO 7","Existing circuit"],
        ["Red LED","GPIO 15","Existing circuit"],
        ["Pressure module DOUT / SCK","TBD / TBD","Assign after exact module + board pinout confirmed"],
        ["Voltage sensor analog output","TBD","Needs analog scaling/conditioning validation"],
        ["ACS712 analog output","TBD","Needs analog scaling/conditioning validation"],
    ],columns=["Signal","ESP32-S3 connection","Status"])
    st.dataframe(existing,use_container_width=True,hide_index=True)
    if supply_view.startswith("12 V"):
        st.success("DC prototype view: ZMPT101B is not used for a DC supply. Use a suitable low-voltage DC measurement circuit instead.")
    else:
        st.warning("AC blower concept: ZMPT101B is intended for AC voltage measurement. This block diagram is not permission to connect mains; use an enclosed, fused, correctly rated setup with a qualified supervisor.")


# -------------------- SENSOR ENGINEERING --------------------
with tab_sensors:
    st.markdown('<div class="section"><strong>Sensor engineering & interface notes</strong><span>Selection / integration guide</span></div>',
                unsafe_allow_html=True)
    st.markdown("#### 01 · Pressure measurement")
    p1, p2 = st.columns([1.15,1],gap="large")
    with p1:
        st.markdown('<div class="panel"><b style="color:#eaf2f8">Team-listed sensor label: HY710B</b>'
                    '<p class="small">The exact part marking and datasheet still need confirmation before buying or wiring.</p>'
                    '<span class="badge warn">MODEL TO VERIFY</span><hr>'
                    '<b style="color:#eaf2f8">Candidate to check: HX710B + MPS20N0040D</b>'
                    '<p class="small">Some commonly sold modules use a 0–40 kPa pressure bridge and a 24-bit HX710B converter with a two-wire data/clock interface. Do not assume this is your module until the PCB marking and datasheet match.</p>'
                    '<span class="badge pending">CANDIDATE ONLY</span></div>',unsafe_allow_html=True)
    with p2:
        st.metric("Illustrative candidate range","0–40 kPa")
        st.caption("Shown only for the HX710B + MPS20N0040D candidate. Not confirmed for the team-listed HY710B.")
        st.metric("Placement concept","Upstream pressure tap")
        st.caption("Use a pressure-rated tee/tap and keep the tank open and unpressurised.")
    st.markdown("#### 02 · Voltage measurement")
    v1,v2=st.columns(2)
    with v1:
        st.markdown('<div class="panel"><b style="color:#eaf2f8">ZMPT101B — AC voltage module</b>'
                    '<p class="small">For AC voltage waveform measurement. It is not a DC voltage sensor.</p>'
                    '<span class="badge good">AC ONLY</span>'
                    '<p class="small">The common module provides an analog waveform output that requires calibration and safe ADC-level conditioning for the ESP32-S3.</p></div>',unsafe_allow_html=True)
    with v2:
        st.markdown('<div class="panel"><b style="color:#eaf2f8">DC pump supply voltage</b>'
                    '<p class="small">For a low-voltage DC pump, use a correctly rated resistor divider or dedicated DC voltage-sensing module.</p>'
                    '<span class="badge pending">ALTERNATIVE FOR DC</span>'
                    '<p class="small">Scale and protect the signal so the ESP32-S3 ADC input never exceeds its permitted range.</p></div>',unsafe_allow_html=True)
    st.markdown("#### 03 · Current measurement")
    variant = st.selectbox("ACS712 current-sensor variant",["ACS712 ±5 A","ACS712 ±20 A","ACS712 ±30 A"])
    variant_data = {
        "ACS712 ±5 A":(5,185),
        "ACS712 ±20 A":(20,100),
        "ACS712 ±30 A":(30,66),
    }
    span,sens=variant_data[variant]
    c1,c2,c3=st.columns(3)
    c1.metric("Nominal measurement span",f"±{span} A")
    c2.metric("Typical sensitivity",f"{sens} mV/A")
    c3.metric("Sensor IC supply","5.0 V")
    st.warning("ACS712 output is an analog signal referenced around half its supply. Many breakout boards run at 5 V, so do not connect their analog output directly to an ESP32-S3 ADC until the actual board output has been measured and appropriately conditioned. Select the range from the pump nameplate and startup current.")
    st.markdown("#### 04 · Channel readiness")
    st.dataframe(pd.DataFrame([
        ["DHT11","Temperature / humidity","GPIO 4","Present in current firmware"],
        ["Sound module","Analog sound variation","GPIO 5","Present in current firmware"],
        ["Pressure module","Pressure (kPa)","TBD","Model and range verification pending"],
        ["ZMPT101B","AC voltage RMS","TBD","Only if pump is AC; mains safety required"],
        ["DC voltage divider","DC supply voltage","TBD","Alternative if pump is DC"],
        ["ACS712","Current (A)","TBD","Variant and signal conditioning pending"],
        ["Vibration sensor","Vibration","TBD","Selection / integration pending"],
    ],columns=["Component","Measurement","MCU pin","Readiness"]),use_container_width=True,hide_index=True)
    st.markdown("#### Calibration record")
    st.caption("Record calibration data before replacing illustrative values with actual engineering limits.")
    cal = st.data_editor(pd.DataFrame([
        ["Pressure","0 kPa reference","","Not calibrated"],
        ["Voltage","Known meter reference","","Not calibrated"],
        ["Current","Known load reference","","Not calibrated"],
    ],columns=["Channel","Reference condition","Measured correction","Status"]),
        use_container_width=True,hide_index=True)


# -------------------- DATA & EVENTS --------------------
with tab_data:
    st.markdown('<div class="section"><strong>Session data & event archive</strong><span>local session memory</span></div>',
                unsafe_allow_html=True)
    with S["lock"]:
        rows = list(S["history"])
        event_rows = list(S["events"])
        serial_rows = list(S["raw"])
    if rows:
        df = pd.DataFrame(rows)
        st.metric("Samples captured",len(df))
        st.dataframe(df.tail(100).sort_values("timestamp",ascending=False),
                     use_container_width=True,hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download full session CSV",csv,
                           "stp_sentinel_full_session.csv","text/csv")
    else:
        st.info("No samples collected yet.")
    st.markdown("**Threshold transition events**")
    if event_rows:
        st.dataframe(pd.DataFrame(event_rows),use_container_width=True,hide_index=True)
    else:
        st.caption("No threshold transitions recorded.")
    with st.expander("Raw ESP32 serial messages"):
        st.code("\n".join(serial_rows[-60:]) if serial_rows else "No serial messages received.",language="text")


# -------------------- FOOTER --------------------
st.markdown("---")
f1,f2,f3=st.columns(3)
f1.markdown("**STP SENTINEL**  \n<span class='muted'>Team Kainotomos · eYIC #1369</span>",unsafe_allow_html=True)
f2.markdown("**COMMAND CENTRE V3**  \n<span class='muted'>ESP32-S3 + Raspberry Pi 4 architecture</span>",unsafe_allow_html=True)
f3.markdown("**ENGINEERING NOTE**  \n<span class='muted'>Simulation is illustrative; validate all thresholds on hardware.</span>",unsafe_allow_html=True)