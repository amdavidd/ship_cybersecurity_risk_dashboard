#!/usr/bin/env python
# -*- coding: utf-8 -*-
from models import lstm_model, lstm_threshold, best_con_lof, best_bin_lof, con_forest, bin_forest

#basic data libraries
import pandas as pd
import numpy as np
import numba

#data visualization tools
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from mpl_toolkits.mplot3d import Axes3D

#complex features
from scipy.stats import median_abs_deviation

#data normalization 
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import QuantileTransformer

#data processing
from sklearn.decomposition import PCA

#Clustering
from sklearn.cluster import HDBSCAN 

#Optimizing clustering parameters 
from sklearn.cluster import KMeans 
from sklearn.neighbors import NearestNeighbors 

#clustering metrics
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

#outlier detection 
from sklearn.neighbors import LocalOutlierFactor

#output explanation
import shap
from shap import TreeExplainer
from sklearn.ensemble import RandomForestClassifier

#autoencoding

#cluster visualization
from sklearn.manifold import TSNE

#time tracking
from tqdm import tqdm
import time

def get_time_stamp(timestamp_series):
    #change timestamp to int/float
    timestamp = pd.to_datetime(timestamp_series, format='%Y-%m-%d %H:%M:%S')
    timestamp = timestamp.apply(lambda x: x.value // 10 ** 9 - 1748736000) #convert from nanoseconds to seconds
    return timestamp

def rolling_mad(data):
    return median_abs_deviation(data[~np.isnan(data)], scale="normal") #drop na values

def build_rolling_features(df, Fwindow, Mwindow):
    start_time = time.time()
    df['vibration_change'] = df['vibration'] - df['vibration'].shift(Mwindow) #subtract from value 5 cells above
    df['CPU_change'] = df['CPU_usage_%'] - df['CPU_usage_%'].shift(Mwindow) #subtract from value 10 cells above (more useful in this context)
    df['valve_pct_change'] = df['valve_open_pct'] - df['valve_open_pct'].shift(Fwindow)
    df['network_packet_change'] = df['network_packets'] - df['network_packets'].shift(Fwindow)
    df['GPS_change'] = df['GPS_spoofing_score'] - df['GPS_spoofing_score'].shift(Fwindow)
    end_time = time.time()
    print(f"Compute Rolling Features time: {end_time - start_time:.2f} seconds")
    return df

# In[10]:

def createComplexFeatures(df, Fwindow, Mwindow):
    df['5_min_intrusion_attempts'] = df['intrusion_attempts'].rolling(Fwindow, min_periods=1).sum()
    med_intrusion_attempts = df['5_min_intrusion_attempts'].median()
    madev_intrusion_attempts = rolling_mad(df['5_min_intrusion_attempts'])
    df['norm_intrusion_attempts'] = 1 / (1 + np.exp(-(df['5_min_intrusion_attempts'] - med_intrusion_attempts) / madev_intrusion_attempts))
    
    med_network = df['network_packets'].median()
    madev_network = rolling_mad(df['network_packets'])
    df['norm_network'] = 1 / (1 + np.exp((df['network_packets'] - med_network) / madev_network))
    
    med_network_change = df['network_packet_change'].median()
    madev_network_change = rolling_mad(df['network_packet_change'])
    df['norm_network_change'] = 1 / (1 + np.exp((df['network_packet_change'] - med_network_change) / madev_network_change))

    df['dist_network_med'] = abs(df['network_packets'] - med_network)
    mean_dist_network_med = df['dist_network_med'].mean()
    stdev_dist_network_med = df['dist_network_med'].std()
    df['norm_network_const'] = 1 / (1 + np.exp((df['dist_network_med'] - mean_dist_network_med) / stdev_dist_network_med))
    
    df['network_packet_spikes'] = (
        ((df['network_packets'] - med_network).abs() / madev_network) > 2.5
    ).astype(int)
    df['10_min_network_spikes'] = df['network_packet_spikes'].rolling(10, min_periods=1).sum()
    mean_network_spikes = df['10_min_network_spikes'].mean()
    stdev_network_spikes = df['10_min_network_spikes'].std()
    df['norm_network_spikes'] = 1 / (1 + np.exp(-(df['10_min_network_spikes'] - mean_network_spikes) / stdev_network_spikes))

    med_CPU_usage = df['CPU_usage_%'].median()
    madev_CPU_usage = rolling_mad(df['CPU_usage_%'])
    df['norm_CPU_usage'] = 1 / (1 + np.exp((df['CPU_usage_%'] - med_CPU_usage) / madev_CPU_usage))
    
    mean_CPU_change = df['CPU_change'].mean()
    std_CPU_change = df['CPU_change'].std()
    df['norm_CPU_change'] = 1 / (1 + np.exp(-(df['CPU_change'] - mean_CPU_change) / std_CPU_change))

    df['dist_CPU_med'] = abs(df['CPU_usage_%'] - med_CPU_usage)
    mean_dist_CPU_med = df['dist_CPU_med'].mean()
    stdev_dist_CPU_med = df['dist_CPU_med'].std()
    df['norm_CPU_const'] = 1 / (1 + np.exp((df['dist_CPU_med'] - mean_dist_CPU_med) / stdev_dist_CPU_med))
    
    df['CPU_spikes'] = (
        (((df['CPU_usage_%'] - med_CPU_usage).abs() / madev_CPU_usage) > 2.5)
    ).astype(int)
    df['10_min_CPU_spikes'] = df['CPU_spikes'].rolling(Mwindow, min_periods=1).sum()
    med_10_min_CPU_spikes = df['10_min_CPU_spikes'].median()
    df['norm_CPU_spikes'] = 1 / (1 + np.exp(-(df['10_min_CPU_spikes'] - med_10_min_CPU_spikes) / 2))
    
    mean_valve_pct_change = df['valve_pct_change'].mean()
    std_valve_pct_change = df['valve_pct_change'].std()
    df['norm_valve_pct_change'] = 1 / (1 + np.exp(-(df['valve_pct_change'] - mean_valve_pct_change) / std_valve_pct_change))

    vibration_median = df['vibration'].median()
    vibration_madev = rolling_mad(df['vibration'])
    df['norm_vibration'] = 1 / (1 + np.exp(-(df['CO2_ppm'] - vibration_median) / vibration_madev))

    mean_vibration_change = df['vibration_change'].mean()
    stdev_vibration_change = df['vibration_change'].std()
    df['norm_vibration_change'] = 1 / (1 + np.exp(-(df['vibration_change'] - mean_vibration_change) / stdev_vibration_change))

    df['vibration_total_osc'] = df['vibration_change'].abs().rolling(Mwindow, min_periods=1).sum()
    med_vibration_total_osc = df['vibration_total_osc'].mean()
    madev_vibration_total_osc = rolling_mad(df['vibration_total_osc'])
    df['norm_vibration_total_osc'] = 1 / (1 + np.exp(-(df['vibration_total_osc'] - med_vibration_total_osc) / madev_vibration_total_osc))

    df['dist_vibration_med'] = abs(df['vibration'] - vibration_median)
    mean_dist_vibration_med = df['dist_vibration_med'].mean()
    stdev_dist_vibration_med = df['dist_vibration_med'].std()
    df['norm_vibration_const'] = 1 / (1 + np.exp((df['dist_vibration_med'] - mean_dist_vibration_med) / stdev_dist_vibration_med))
    
    mean_CO2_ppm = df['CO2_ppm'].mean()
    stdev_CO2_ppm = df['CO2_ppm'].std()
    df['norm_CO2_ppm'] = 1 / (1 + np.exp(-(df['CO2_ppm'] - mean_CO2_ppm) / stdev_CO2_ppm))

    mean_GPS_change = df['GPS_change'].mean()
    stdev_GPS_change = df['GPS_change'].std()
    df['norm_GPS_change'] = 1 / (1 + np.exp((df['GPS_change'] - mean_GPS_change) / stdev_GPS_change))
    
    mean_valve_open_pct = df['valve_open_pct'].mean()
    stdev_valve_open_pct = df['valve_open_pct'].std()
    df['norm_valve_open_pct'] = 1 / (1 + np.exp((df['GPS_change'] - mean_valve_open_pct) / stdev_valve_open_pct))
    
    return df

# In[11]:

def createScores(df):
    df['attack_1_score'] = (
        0.7 * df['norm_intrusion_attempts'] +
        0.3 * df['norm_network_spikes']
    )
    df['attack_2_score'] = (
        0.75 * df['norm_intrusion_attempts'] +
        0.25 * df['norm_CPU_change']
    )
    df['attack_3_score'] = (
        0.4 * df['norm_network_spikes'] +
        0.35 * np.where(df['pump_command_state'] != df['pump_command_state'].shift(1), 1, df['norm_valve_pct_change']) +
        0.25 * df['norm_CPU_spikes']
    )
    df['attack_4_score'] = (
        0.5 * df['norm_valve_pct_change'] +
        0.3 * df['norm_vibration'] +
        0.2 * df['norm_CO2_ppm']
    )
    df['attack_5_score'] = (
        0.65 * df['norm_vibration_total_osc'] +
        0.35 * df['norm_vibration_change']
    )
    df['attack_6_score'] = (
        0.35 * df['norm_network'] +
        0.35 * df['norm_CPU_usage'] +
        0.15 * df['norm_network_change'] +
        0.10 * df['norm_CPU_change'] +
        0.05 * df['norm_vibration_const']
    )
    df['attack_7_score'] = (
        0.3 * df['norm_network'] +
        0.25 * df['norm_network_const'] +
        0.25 * df['norm_CPU_usage'] +
        0.2 * df['norm_CPU_const']
    )
    df['attack_8_score'] = (
        0.5 * df['GPS_spoofing_score'] +
        0.2 * df['norm_network'] +
        0.2 * df['norm_CPU_usage'] +
        0.1 * df['norm_GPS_change']
    )
    df['attack_9_score'] = (
        0.35 * df['norm_intrusion_attempts'] +
        0.3 * df['norm_valve_open_pct'] +
        0.2 * df['norm_CPU_spikes'] +
        0.15 * (1 - df['norm_vibration'])
    )
    df['attack_10_score'] = df['norm_vibration_change']
    return df

# In[12]:

def create_sequences(data, sequence_length=10):
    sequences = []
    for i in range(len(data) - sequence_length):
        # select columns that balance system-level and attack-specific signals
        seq = data[['norm_CPU_usage', 'norm_network', 'norm_vibration', 'norm_intrusion_attempts', 'norm_GPS_change', 'attack_6_score']].iloc[i:i + sequence_length].values
        sequences.append(seq)
    return np.array(sequences)

def create_continous_scores(df, quantile_score_list):
    attack_1_quantiles = df['attack_1_score'].quantile(quantile_score_list).values
    df['hi_intrusion_network'] = np.select(
        [
            df['attack_1_score'] <= attack_1_quantiles[0],
            df['attack_1_score'] <= attack_1_quantiles[1],
            df['attack_1_score'] <= attack_1_quantiles[2],
            df['attack_1_score'] <=attack_1_quantiles[3],
            df['attack_1_score'] > attack_1_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_2_quantiles = df['attack_2_score'].quantile(quantile_score_list).values
    df['hi_intrusion_rise_CPU'] = np.select(
        [
            df['attack_2_score'] <= attack_2_quantiles[0],
            df['attack_2_score'] <= attack_2_quantiles[1],
            df['attack_2_score'] <= attack_2_quantiles[2],
            df['attack_2_score'] <= attack_2_quantiles[3],
            df['attack_2_score'] > attack_2_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_3_quantiles = df['attack_3_score'].quantile(quantile_score_list).values
    df['hi_CPU_network_change_pump_valve'] = np.select(
        [
            df['attack_3_score'] <= attack_3_quantiles[0],
            df['attack_3_score'] <= attack_3_quantiles[1],
            df['attack_3_score'] <= attack_3_quantiles[2],
            df['attack_3_score'] <= attack_3_quantiles[3],
            df['attack_3_score'] > attack_3_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_4_quantiles = df['attack_4_score'].quantile(quantile_score_list).values
    df['abnormal_valve_pump_w_vibration_CO2'] = np.select(
        [
            df['attack_4_score'] <= attack_4_quantiles[0],
            df['attack_4_score'] <= attack_4_quantiles[1],
            df['attack_4_score'] <= attack_4_quantiles[2],
            df['attack_4_score'] <= attack_4_quantiles[3],
            df['attack_4_score'] > attack_4_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    df['abnormal_valve_pump_w_vibration_CO2'] = np.where(
        (df['pump_command_state'] == 1), 1, df['abnormal_valve_pump_w_vibration_CO2'])
    attack_5_quantiles = df['attack_5_score'].quantile(quantile_score_list).values
    df['vibration_rise_without_pumps'] = np.select(
        [
            df['attack_5_score'] <= attack_5_quantiles[0],
            df['attack_5_score'] <= attack_5_quantiles[1],
            df['attack_5_score'] <= attack_5_quantiles[2],
            df['attack_5_score'] <= attack_5_quantiles[3],
            df['attack_5_score'] > attack_5_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_6_quantiles = df['attack_6_score'].quantile(quantile_score_list).values
    df['hi_CPU_network_const_vibrate'] = np.select(
        [
            df['attack_6_score'] <= attack_6_quantiles[0],
            df['attack_6_score'] <= attack_6_quantiles[1],
            df['attack_6_score'] <= attack_6_quantiles[2],
            df['attack_6_score'] <= attack_6_quantiles[3],
            df['attack_6_score'] > attack_6_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_7_quantiles = df['attack_7_score'].quantile(quantile_score_list).values
    df['const_CPU_network_lo_vibrate'] = np.select(
        [
            df['attack_7_score'] <= attack_7_quantiles[0],
            df['attack_7_score'] <= attack_7_quantiles[1],
            df['attack_7_score'] <= attack_7_quantiles[2],
            df['attack_7_score'] <= attack_7_quantiles[3],
            df['attack_7_score'] > attack_7_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    df['const_CPU_network_lo_vibrate'] = np.where(
        (df['vibration'] >= df['vibration'].quantile(0.4)), 1, df['const_CPU_network_lo_vibrate'])
    attack_8_quantiles = df['attack_8_score'].quantile(quantile_score_list).values
    df['hi_CPU_network_rise_GPS'] = np.select(
        [
            df['attack_8_score'] <= attack_8_quantiles[0],
            df['attack_8_score'] <= attack_8_quantiles[1],
            df['attack_8_score'] <= attack_8_quantiles[2],
            df['attack_8_score'] <= attack_8_quantiles[3],
            df['attack_8_score'] > attack_8_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_9_quantiles = df['attack_9_score'].quantile(quantile_score_list).values
    df['hi_intrusion_CPU_lo_vibration_abnormal_valve'] = np.select(
        [
            df['attack_9_score'] <= attack_9_quantiles[0],
            df['attack_9_score'] <= attack_9_quantiles[1],
            df['attack_9_score'] <= attack_9_quantiles[2],
            df['attack_9_score'] <= attack_9_quantiles[3],
            df['attack_9_score'] > attack_9_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    attack_10_quantiles = df['attack_10_score'].quantile(quantile_score_list).values
    df['vibration_rise_prior_to_pumps'] = np.select(
        [
            df['attack_10_score'] <= attack_10_quantiles[0],
            df['attack_10_score'] <= attack_10_quantiles[1],
            df['attack_10_score'] <= attack_10_quantiles[2],
            df['attack_10_score'] <= attack_10_quantiles[3],
            df['attack_10_score'] > attack_10_quantiles[3]
        ],
        [1, 2, 3, 4, 5],
        default=1
    )
    df['vibration_rise_prior_to_pumps'] = np.where(
        (df['pump_command_state'] == df['pump_command_state'].shift(1)), 1, df['vibration_rise_prior_to_pumps'])
    df.dropna(inplace=True)
    return df

# In[13]:

def create_binary_scores(df): 
    boundary_1 = df['attack_1_score'].quantile(0.85)
    df['hi_intrusion_network'] = (
        df['attack_1_score'] >= boundary_1
    ).astype(int)
    boundary_2 = df['attack_2_score'].quantile(0.85)
    df['hi_intrusion_rise_CPU'] = (
        df['attack_2_score'] >= boundary_2
    ).astype(int)
    boundary_3 = df['attack_3_score'].quantile(0.8)
    df['hi_CPU_network_change_pump_valve'] = (
        df['attack_3_score'] >= boundary_3
    ).astype(int)
    boundary_4 = df['attack_4_score'].quantile(0.8)
    df['abnormal_valve_pump_w_vibration_CO2'] = (
        (df['attack_4_score'] >= boundary_4) &
        (df['pump_command_state'] != df['pump_command_state'].shift(1))
    ).astype(int)
    boundary_5 = df['attack_5_score'].quantile(0.8)
    df['vibration_rise_without_pumps'] = (
        (df['attack_5_score'] >= boundary_5) &
        (df['pump_command_state'] == 0)
    ).astype(int)
    boundary_6 = df['attack_6_score'].quantile(0.8)
    df['hi_CPU_network_const_vibrate'] = (
        df['attack_6_score'] >= boundary_6
    ).astype(int)
    boundary_7 = df['attack_7_score'].quantile(0.8)
    df['const_CPU_network_lo_vibrate'] = (
        (df['attack_7_score'] >= boundary_7) &
        (df['vibration'] < df['vibration'].quantile(0.4))
    ).astype(int)
    boundary_8 = df['attack_8_score'].quantile(0.8)
    df['hi_CPU_network_rise_GPS'] = (
        df['attack_8_score'] >= boundary_8
    ).astype(int)
    boundary_9 = df['attack_9_score'].quantile(0.8)
    df['hi_intrusion_CPU_lo_vibration_abnormal_valve'] = (
        df['attack_9_score'] >= boundary_9
    ).astype(int)
    boundary_10 = df['attack_10_score'].quantile(0.85)
    df['vibration_rise_prior_to_pumps'] = (
        (df['attack_10_score'] >= boundary_10) &
        (df['pump_command_state'] == df['pump_command_state'].shift(1))
    ).astype(int)
    df.dropna(inplace=True)
    return df

# In[14]:

def clean_data(df):
    columns = ['temperature_C', 'humidity_%', 'vibration', 'CPU_usage_%',
       'network_packets', 'CO2_ppm', 'GPS_spoofing_score',
       'intrusion_attempts', 'drone_detection_prob', 'pump_command_state',
       'valve_open_pct', 'sea_pressure_hPa', 'wind_load_m_s', 'hi_intrusion_network', 
       'hi_intrusion_rise_CPU', 'hi_CPU_network_change_pump_valve', 'abnormal_valve_pump_w_vibration_CO2',
       'vibration_rise_without_pumps', 'hi_CPU_network_const_vibrate', 'const_CPU_network_lo_vibrate', 
       'hi_CPU_network_rise_GPS', 'hi_intrusion_CPU_lo_vibration_abnormal_valve', 'vibration_rise_prior_to_pumps']
    
    df = df[[col for col in columns if col in df.columns]]  # Ensure only existing columns are selected
    #as a final check, only accept integer types
    df = df.select_dtypes(include=['float64', 'int64', 'bool'])
    return df

# In[18]:

def scale_data_S(con_df):
    #initialize standard scaler
    S_scaler = StandardScaler()

    #fit scaler to cleaned data 
    scaled_data = S_scaler.fit_transform(con_df) #save as numpy array

    #save back in dataframe form and print
    df_cleaned_S_scaled = pd.DataFrame(scaled_data, columns = con_df.columns)
    
    return df_cleaned_S_scaled

def scale_data_Q(bin_df):
    #initalize quantile transformer, more aggressive towards highlighting anomalies
    Q_scaler = QuantileTransformer(output_distribution='normal')  

    #fit scaler to cleaned data 
    Q_scaled_data = Q_scaler.fit_transform(bin_df) #save as numpy array

    #save back in dataframe form and print
    df_cleaned_Q_scaled = pd.DataFrame(Q_scaled_data, columns = bin_df.columns)
    
    return df_cleaned_Q_scaled

def reduce_data(df):
    #initalize pca to reduce dimensions
    pca = PCA(n_components=0.95, random_state = 3) #maintain 95% variance
    #fit pca to scaled data 
    pca_data = pca.fit_transform(df)
    #save back in dataframe form
    reduced_df = pd.DataFrame(pca_data, columns=range(pca.n_components_))
    print(reduced_df.head())
    #shows which features contribute more to the principal dimensions
    components_df = pd.DataFrame(pca.components_, columns=df.columns) #makes a dataframe containing feature contribution and column name
    column_sums = components_df.abs().sum() #get the sum of each column
    components_df = components_df[column_sums.sort_values(ascending=False).head(5).index] #sorts columns by sorting the list of sums and then retrieving columns with the largest sums first 
    print(str(components_df) + '\n')
    print(pca.n_components_) #check # of components
    return reduced_df, pca_data

# In[19]:

def run_lstm(new_sequences, sequence_length=10):
    if new_sequences.shape[1:] != (10, 6):
        raise ValueError("new_sequences must have shape [n_samples, 10, 6]")

    reconstruction = lstm_model.predict(new_sequences)
    errors = np.mean(np.abs(reconstruction - new_sequences), axis=1)
    anomalies = errors > lstm_threshold

    print(f"Number of anomalies detected: {np.sum(anomalies)}")

    return errors, anomalies

def run_best_lof(df, timestamps, percentile, type):
    if type == 'con':
        anomaly_scores = best_con_lof.decision_function(df)
    elif type == 'bin':
        anomaly_scores = best_bin_lof.decision_function(df)
        
    # Set threshold at 1st percentile
    threshold = np.percentile(anomaly_scores, percentile)
    is_anomaly = anomaly_scores < threshold  # Boolean array for anomalies

    # 6. Plot anomalies over time using row indices
    plt.figure(figsize=(12, 6))
    # Plot all test data using row indices
    plt.plot(timestamps, anomaly_scores, label='Anomaly Score', color='blue', alpha=0.5)
    # Highlight anomalies
    anomaly_points = anomaly_scores[is_anomaly]
    anomaly_indices = timestamps[is_anomaly]
    fig, ax = plt.subplots
    ax.scatter(anomaly_indices, anomaly_points, color='red', label='Anomalies', s=100, marker='x')
    ax.set_xlabel('Row Index')
    ax.set_ylabel('Anomaly Score')
    ax.set_title(f'Anomaly Detection Over Time (LOF)')
    ax.legend()
    ax.set_xticks(rotation=45)
    ax.tight_layout()
    return fig, is_anomaly

def run_random_forest(df, type):
    if type == 'con':
        forest = con_forest
    elif type == 'bin':
        forest = bin_forest
    
    # Use random forest classifier to predict new data
    predictions = forest.predict(df)
    print(f"Forest prediction time: {end_time - start_time:.2f} seconds")

    # Set maximum amount of rows for SHAP
    if len(df) > 5000: 
        df.sample(n=5000, random_state = 3, inplace=True)
        
    #calculate using SHAP, initialize tree explainer
    start_time = time.time()
    explainer = TreeExplainer(forest)
    shap_values = explainer.shap_values(df)
    end_time = time.time()
    print(f"SHAP Calculation time: {end_time - start_time:.2f} seconds")
    # Plot summary (for all clusters)
    feature_names = [str(name) for name in df.columns.tolist()]
    class_names = [str(c) for c in forest.classes_]
    print("Feature names:", feature_names)
    print("Class names:", class_names)
    print("Shape of df:", df.shape)
    print("SHAP values shapes:", [sv.shape for sv in shap_values])
    shap.summary_plot(shap_values, df, plot_type="bar", class_names=forest.classes_, feature_names=df.columns.tolist())