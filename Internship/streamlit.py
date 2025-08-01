#use timestamp for lof graph

from functions import get_time_stamp, build_rolling_features, clean_data, createComplexFeatures, createScores, create_sequences, create_continous_scores, create_binary_scores, run_lstm, reduce_data, scale_data_Q, scale_data_S, run_best_lof, run_random_forest
from suggestioned_actions import suggestions_dict

import pandas as pd
import numpy as np

import streamlit as st
import time
from io import BytesIO

def add_complex_features():
    timestamps = get_time_stamp(df['timestamp'])
            
    # Create complex features
    time.sleep(0.5)
    progress_bar, status_text, curr_progress = update_progress(curr_progress, 4, progress_bar, status_text, "Building complex features...")
    df = build_rolling_features(df, 5, 10)
    df = createComplexFeatures(df, 5, 10)
    df = createScores(df)
    
    # Create sequences with sufficient data
    if len(df) > 50:
        sequences = create_sequences(df)
    
    # Create scores
    time.sleep(0.5)
    progress_bar, status_text, curr_progress = update_progress(curr_progress, 15, progress_bar, status_text, "Generating attack scores...")
    con_df = create_continous_scores(df, [0.6, 0.8, 0.95, 0.995])
    bin_df = create_binary_scores(df)

    time.sleep(0.5)
    progress_bar, status_text, curr_progress = update_progress(curr_progress, 5, progress_bar, status_text, "Cleaning/scaling data...")
    con_df = clean_data(con_df)
    bin_df = clean_data(bin_df)
    con_df = scale_data_S(con_df)
    bin_df = scale_data_Q(bin_df)
    st.subheader("Scaled Data")
    st.write(con_df.head(3))
    st.write(bin_df.head(3))
    con_df, con_pca_data = reduce_data(con_df)
    bin_df, bin_pca_data = reduce_data(bin_df)
    return con_df, bin_df, sequences

def get_message(attack_num, column_name):
    risk_score = con_df[column_name]
    return suggestions_dict[(attack_num, risk_score)]

def update_progress(current_progress, increment, progress_bar, status_text, status_message):
    new_progress = min(current_progress + increment, 100)
    progress_bar.progress(new_progress)
    status_text.write(f"{status_message} - {new_progress}%")
    return progress_bar, status_text, new_progress

# load sample file from computer
def load_default_file(path):
    try:
        with open(path, "rb") as file:
            # Read file content into BytesIO for compatibility with file_uploader
            buffer = BytesIO(file.read())
            buffer.name = path.split("/")[-1]  # Set file name to the last portion of split
            return buffer
    except FileNotFoundError:
        st.error(f"Default file not found at {path}.")
        return None
    except Exception as e:
        st.error(f"Error loading default file: {str(e)}")
        return None

st.title("Ship Cybersecurity Risk Dashboard")
st.markdown("Upload a CSV file to analyze cybersecurity risks and view anomaly distributions.")
st.subheader("Note: Different summary reports are generated based on whether a single sample or multiple samples are uploaded.")

# Initialize session state for tracking default file
if 'default_file_uploaded' not in st.session_state:
    st.session_state.default_file_uploaded = None

uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

st.write("Or use a default dataset:")
if st.button('Default dataset (single row)'):
    st.write('using default dataset (single row)...')
    st.session_state.default_file_uploaded = load_default_file('data_test_single.csv')
    
if st.button('Default dataset (multiple rows)'):
    st.write('using default datasets (multiple rows)...')
    st.session_state.default_file_uploaded = load_default_file('data_test_multi.csv')
  
#use default file when button is pressed
if st.session_state.default_file_uploaded is not None:
    data_file = st.session_state.default_file_uploaded
#override if user inputs a file    
elif uploaded_file is not None:
   data_file = uploaded_file

if data_file is not None:
    try:
        #progress bar and status text
        curr_progress = 0
        progress_bar = st.progress(curr_progress)
        status_text = st.empty()
        status_text.write("Reading CSV file... - 0%")
        df = pd.read_csv(data_file)
        st.subheader("Uploaded Data")
        
        if df.empty:
            st.error("The uploaded CSV file is empty. Please upload a valid file.")
        
        required_columns = [
            'temperature_C', 'humidity_%', 'vibration', 'CPU_usage_%',
            'network_packets', 'CO2_ppm', 'GPS_spoofing_score',
            'intrusion_attempts', 'drone_detection_prob', 'pump_command_state',
            'valve_open_pct'
        ]
        # Check for missing columns
        missing_columns = [col for col in required_columns if col not in df.columns]
        progress_bar, status_text, curr_progress = update_progress(curr_progress, 1, progress_bar, status_text, "Checking for missing columns...")
        #if missing columns exist, raise an error
        if not missing_columns:
            if len(df) > 1:
                #generate summary report
                st.write("Multiple samples detected. Generating summary report for multiple samples.")
                st.write(df.head(3))
                time.sleep(0.5)
                progress_bar, status_text, curr_progress = update_progress(curr_progress, 5, progress_bar, status_text, "Getting column statistics...")
                st.subheader("Summary Statistics")
                st.write(df.describe())
                con_df, bin_df, sequences = add_complex_features()
                
                if len(df) > 50: 
                    #run lstm
                    time.sleep(0.5)
                    progress_bar, status_text, curr_progress = update_progress(curr_progress, 10, progress_bar, status_text, "Running LSTMs")
                    errors, anomalies = run_lstm(sequences)
                    st.subheader("Anomalies Detected")
                    st.write(f"Total Anomalies Detected using LSTM: {np.sum(anomalies)}")

                #run lof
                time.sleep(0.5)
                progress_bar, status_text, curr_progress = update_progress(curr_progress, 10, progress_bar, status_text, "Plotting anomalies over time...")
                st.write("Anomalies over time:")
                st.write("Continous Scoring:")
                fig, con_anomalies = run_best_lof(con_df, df['timestamp'], 1, 'con')
                st.pyplot(fig)
                st.write("Binary Scoring:")
                fig, bin_anomalies = run_best_lof(bin_df, df['timestamp'], 1, 'bin')
                st.pyplot(fig)
                st.write(f"Total Anomalies Detected using LOF: {(np.sum(con_anomalies) + np.sum(bin_anomalies)) / 2}")
                
                #run random forest
                time.sleep(0.5)
                progress_bar, status_text, curr_progress = update_progress(curr_progress, 10, progress_bar, status_text, "Running HDBSCAN...")
                # Run HDBSCAN clustering
                run_random_forest(con_df, "con")
                run_random_forest(bin_df, "bin")
                
            else:
                #generate simple report
                st.write("Single sample detected. Generating summary report for single sample.")
                st.subheader("Uploaded column:")
                st.write(df.head(1))
                con_df, bin_df, sequences = add_complex_features()

                st.write(f"Total risk score: {con_df[['attack_1_score', 'attack_2_score', 'attack_3_score', 'attack_4_score', 'attack_5_score', 'attack_6_score', 'attack_7_score', 'attack_8_score', 'attack_9_score', 'attack_10_score']].sum(axis=1)}")
                
                st.subheader("Individual Attack Risk Report")

                #run lof
                time.sleep(0.5)
                progress_bar, status_text, curr_progress = update_progress(curr_progress, 10, progress_bar, status_text, "Plotting anomalies over time...")
                fig, con_anomalies = run_best_lof(con_df, df['timestamp'], 1, 'con')
                st.pyplot(fig)
                fig, bin_anomalies = run_best_lof(bin_df, df['timestamp'], 1, 'bin')
                st.pyplot(fig)

                st.write(f"based on LOF, this dataset is likely an {'anomaly' if bin_anomalies[0] == 1 else 'regular sample'}")
                st.write(f"Specific probability breakdown: ")
                
                st.write(f"Credential Harvesting & Recon")
                st.write(f"{get_message(1, 'hi_intrusion_network')}")
                
                st.write(f"Brute Force & SMB Exploits")
                st.write(f"{get_message(1, 'hi_intrusion_rise_CPU')}")
                
                st.write(f" Remote Desktop & Pass-the-Hash into OT Maintenance")
                st.write(f"{get_message(1, 'hi_CPU_network_change_pump_valve')}")
                
                st.write(f"Command Injection to Actuators")
                st.write(f"{get_message(1, 'abnormal_valve_pump_w_vibration_CO2')}")
                
                st.write(f"Forced Oscillations / Mechanical Destabilization")
                st.write(f"{get_message(1, 'vibration_rise_without_pumps')}")
                
                st.write(f"Resource Hijacking for Crypto Mining")
                st.write(f"{get_message(1, 'hi_CPU_network_const_vibrate')}")
                
                st.write(f"Data Exfiltration Over HTTPS or DNS Tunnels")
                st.write(f"{get_message(1, 'const_CPU_network_lo_vibrate')}")
                
                st.write(f"Slow GNSS Spoofing to Evade Geofences")
                st.write(f"{get_message(1, 'hi_CPU_network_rise_GPS')}")
                
                st.write(f"Distraction with Crew IT Flood + Hidden OT Manipulation")
                st.write(f"{get_message(1, 'hi_intrusion_CPU_lo_vibration_abnormal_valve')}")
                
                st.write(f"Reverse Trigger — Spoofing Vibration to Engage Pumps")
                st.write(f"{get_message(1, 'vibration_rise_prior_to_pumps')}")
                
                st.write("Disclaimer: Scores in the above scale are manually calculated based on percentiles of attack likelihood, which is based on weighted multi/complex columns.")
                st.write("Advice is AI generated , but manually verified and edited to align with IMO and ICS standards.")
                
                #run random forest
                time.sleep(0.5)
                progress_bar, status_text, curr_progress = update_progress(curr_progress, 10, progress_bar, status_text, "Running HDBSCAN...")
                # Run HDBSCAN clustering
                run_random_forest(con_df, "con")
                run_random_forest(bin_df, "bin")
        else:
            raise KeyError(f"Missing required columns in DataFrame: {', '.join(missing_columns)}")

    except Exception as e:
        st.error(f"Error reading CSV file: {e}")
        
st.markdown("[Project ReadMe](https://www.example.com)")