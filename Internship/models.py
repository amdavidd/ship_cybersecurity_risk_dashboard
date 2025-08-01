#!/usr/bin/env python
# -*- coding: utf-8 -*-

#basic data libraries
import pandas as pd
import numpy as np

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

#LSTM
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Input
from tensorflow.keras.callbacks import EarlyStopping

#LOF
from sklearn.neighbors import LocalOutlierFactor

#Clustering
from sklearn.cluster import HDBSCAN 
#clustering metrics
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
#Optimizing clustering parameters 

#Random Forest
from sklearn.ensemble import RandomForestClassifier
#Splitting for random forest
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

#output explanation
import shap
from shap import TreeExplainer

#time tracking
from tqdm import tqdm
import time

print('code running')

df = pd.read_csv('data3.csv')

def rolling_mad(data):
    return median_abs_deviation(data[~np.isnan(data)], scale="normal") #drop na values

Fwindow = 5
Mwindow = 10
df['vibration_change'] = df['vibration'] - df['vibration'].shift(Mwindow) #subtract from value 5 cells above
df['CPU_change'] = df['CPU_usage_%'] - df['CPU_usage_%'].shift(Mwindow) #subtract from value 10 cells above (more useful in this context)
df['valve_pct_change'] = df['valve_open_pct'] - df['valve_open_pct'].shift(Fwindow)
df['network_packet_change'] = df['network_packets'] - df['network_packets'].shift(Fwindow)
df['GPS_change'] = df['GPS_spoofing_score'] - df['GPS_spoofing_score'].shift(Fwindow)

print('creating complex features')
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

start_time = time.time()
df.dropna(inplace=True)
def create_sequences(data, sequence_length=10):
    sequences = []
    for i in range(len(data) - sequence_length):
        # select columns that balance system-level and attack-specific signals
        seq = data[['norm_CPU_usage', 'norm_network', 'norm_vibration', 'norm_intrusion_attempts', 'norm_GPS_change', 'attack_6_score']].iloc[i:i + sequence_length].values
        sequences.append(seq)
    return np.array(sequences)
sequenced_data = create_sequences(df, sequence_length=10)
end_time = time.time()
print("Create Sequences time: {:.2f} seconds".format(end_time - start_time))

con_df = df
quantile_score_list = [0.6, 0.8, 0.95, 0.995]
attack_1_quantiles = con_df['attack_1_score'].quantile(quantile_score_list).values
con_df['hi_intrusion_network'] = np.select(
    [
        con_df['attack_1_score'] <= attack_1_quantiles[0],
        con_df['attack_1_score'] <= attack_1_quantiles[1],
        con_df['attack_1_score'] <= attack_1_quantiles[2],
        con_df['attack_1_score'] <= attack_1_quantiles[3],
        con_df['attack_1_score'] > attack_1_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_2_quantiles = con_df['attack_2_score'].quantile(quantile_score_list).values
con_df['hi_intrusion_rise_CPU'] = np.select(
    [
        con_df['attack_2_score'] <= attack_2_quantiles[0],
        con_df['attack_2_score'] <= attack_2_quantiles[1],
        con_df['attack_2_score'] <= attack_2_quantiles[2],
        con_df['attack_2_score'] <= attack_2_quantiles[3],
        con_df['attack_2_score'] > attack_2_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_3_quantiles = con_df['attack_3_score'].quantile(quantile_score_list).values
con_df['hi_CPU_network_change_pump_valve'] = np.select(
    [
        con_df['attack_3_score'] <= attack_3_quantiles[0],
        con_df['attack_3_score'] <= attack_3_quantiles[1],
        con_df['attack_3_score'] <= attack_3_quantiles[2],
        con_df['attack_3_score'] <= attack_3_quantiles[3],
        con_df['attack_3_score'] > attack_3_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_4_quantiles = con_df['attack_4_score'].quantile(quantile_score_list).values
con_df['abnormal_valve_pump_w_vibration_CO2'] = np.select(
    [
        con_df['attack_4_score'] <= attack_4_quantiles[0],
        con_df['attack_4_score'] <= attack_4_quantiles[1],
        con_df['attack_4_score'] <= attack_4_quantiles[2],
        con_df['attack_4_score'] <= attack_4_quantiles[3],
        con_df['attack_4_score'] > attack_4_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
con_df['abnormal_valve_pump_w_vibration_CO2'] = np.where(
    (con_df['pump_command_state'] == 1), 1, con_df['abnormal_valve_pump_w_vibration_CO2'])
attack_5_quantiles = con_df['attack_5_score'].quantile(quantile_score_list).values
con_df['vibration_rise_without_pumps'] = np.select(
    [
        con_df['attack_5_score'] <= attack_5_quantiles[0],
        con_df['attack_5_score'] <= attack_5_quantiles[1],
        con_df['attack_5_score'] <= attack_5_quantiles[2],
        con_df['attack_5_score'] <= attack_5_quantiles[3],
        con_df['attack_5_score'] > attack_5_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_6_quantiles = con_df['attack_6_score'].quantile(quantile_score_list).values
con_df['hi_CPU_network_const_vibrate'] = np.select(
    [
        con_df['attack_6_score'] <= attack_6_quantiles[0],
        con_df['attack_6_score'] <= attack_6_quantiles[1],
        con_df['attack_6_score'] <= attack_6_quantiles[2],
        con_df['attack_6_score'] <= attack_6_quantiles[3],
        con_df['attack_6_score'] > attack_6_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_7_quantiles = con_df['attack_7_score'].quantile(quantile_score_list).values
con_df['const_CPU_network_lo_vibrate'] = np.select(
    [
        con_df['attack_7_score'] <= attack_7_quantiles[0],
        con_df['attack_7_score'] <= attack_7_quantiles[1],
        con_df['attack_7_score'] <= attack_7_quantiles[2],
        con_df['attack_7_score'] <= attack_7_quantiles[3],
        con_df['attack_7_score'] > attack_7_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
con_df['const_CPU_network_lo_vibrate'] = np.where(
    (con_df['vibration'] >= con_df['vibration'].quantile(0.4)), 1, con_df['const_CPU_network_lo_vibrate'])
attack_8_quantiles = con_df['attack_8_score'].quantile(quantile_score_list).values
con_df['hi_CPU_network_rise_GPS'] = np.select(
    [
        con_df['attack_8_score'] <= attack_8_quantiles[0],
        con_df['attack_8_score'] <= attack_8_quantiles[1],
        con_df['attack_8_score'] <= attack_8_quantiles[2],
        con_df['attack_8_score'] <= attack_8_quantiles[3],
        con_df['attack_8_score'] > attack_8_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_9_quantiles = con_df['attack_9_score'].quantile(quantile_score_list).values
con_df['hi_intrusion_CPU_lo_vibration_abnormal_valve'] = np.select(
    [
        con_df['attack_9_score'] <= attack_9_quantiles[0],
        con_df['attack_9_score'] <= attack_9_quantiles[1],
        con_df['attack_9_score'] <= attack_9_quantiles[2],
        con_df['attack_9_score'] <= attack_9_quantiles[3],
        con_df['attack_9_score'] > attack_9_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
attack_10_quantiles = con_df['attack_10_score'].quantile(quantile_score_list).values
con_df['vibration_rise_prior_to_pumps'] = np.select(
    [
        con_df['attack_10_score'] <= attack_10_quantiles[0],
        con_df['attack_10_score'] <= attack_10_quantiles[1],
        con_df['attack_10_score'] <= attack_10_quantiles[2],
        con_df['attack_10_score'] <= attack_10_quantiles[3],
        con_df['attack_10_score'] > attack_10_quantiles[3]
    ],
    [1, 2, 3, 4, 5],
    default=1
)
con_df['vibration_rise_prior_to_pumps'] = np.where(
    (con_df['pump_command_state'] == con_df['pump_command_state'].shift(1)), 1, con_df['vibration_rise_prior_to_pumps'])
con_df.dropna(inplace=True)

bin_df = df
boundary_1 = bin_df['attack_1_score'].quantile(0.85)
bin_df['hi_intrusion_network'] = (
    bin_df['attack_1_score'] >= boundary_1
).astype(int)
boundary_2 = bin_df['attack_2_score'].quantile(0.85)
bin_df['hi_intrusion_rise_CPU'] = (
    bin_df['attack_2_score'] >= boundary_2
).astype(int)
boundary_3 = bin_df['attack_3_score'].quantile(0.8)
bin_df['hi_CPU_network_change_pump_valve'] = (
    bin_df['attack_3_score'] >= boundary_3
).astype(int)
boundary_4 = bin_df['attack_4_score'].quantile(0.8)
bin_df['abnormal_valve_pump_w_vibration_CO2'] = (
    (bin_df['attack_4_score'] >= boundary_4) &
    (bin_df['pump_command_state'] != bin_df['pump_command_state'].shift(1))
).astype(int)
boundary_5 = bin_df['attack_5_score'].quantile(0.8)
bin_df['vibration_rise_without_pumps'] = (
    (bin_df['attack_5_score'] >= boundary_5) &
    (bin_df['pump_command_state'] == 0)
).astype(int)
boundary_6 = bin_df['attack_6_score'].quantile(0.8)
bin_df['hi_CPU_network_const_vibrate'] = (
    bin_df['attack_6_score'] >= boundary_6
).astype(int)
boundary_7 = bin_df['attack_7_score'].quantile(0.8)
bin_df['const_CPU_network_lo_vibrate'] = (
    (bin_df['attack_7_score'] >= boundary_7) &
    (bin_df['vibration'] < bin_df['vibration'].quantile(0.4))
).astype(int)
boundary_8 = bin_df['attack_8_score'].quantile(0.8)
bin_df['hi_CPU_network_rise_GPS'] = (
    bin_df['attack_8_score'] >= boundary_8
).astype(int)
boundary_9 = bin_df['attack_9_score'].quantile(0.8)
bin_df['hi_intrusion_CPU_lo_vibration_abnormal_valve'] = (
    bin_df['attack_9_score'] >= boundary_9
).astype(int)
boundary_10 = bin_df['attack_10_score'].quantile(0.85)
bin_df['vibration_rise_prior_to_pumps'] = (
    (bin_df['attack_10_score'] >= boundary_10) &
    (bin_df['pump_command_state'] == bin_df['pump_command_state'].shift(1))
).astype(int)
bin_df.dropna(inplace=True)


columns = ['temperature_C', 'humidity_%', 'vibration', 'CPU_usage_%',
    'network_packets', 'CO2_ppm', 'GPS_spoofing_score',
    'intrusion_attempts', 'drone_detection_prob', 'pump_command_state',
    'valve_open_pct', 'sea_pressure_hPa', 'wind_load_m_s', 'hi_intrusion_network', 
    'hi_intrusion_rise_CPU', 'hi_CPU_network_change_pump_valve', 'abnormal_valve_pump_w_vibration_CO2',
    'vibration_rise_without_pumps', 'hi_CPU_network_const_vibrate', 'const_CPU_network_lo_vibrate', 
    'hi_CPU_network_rise_GPS', 'hi_intrusion_CPU_lo_vibration_abnormal_valve', 'vibration_rise_prior_to_pumps']
    
# Ensure only existing columns are selected
con_df = con_df[[col for col in columns if col in bin_df.columns]]
#as a final check, only accept integer types
con_df = con_df.select_dtypes(include=['float64', 'int64', 'bool'])

bin_df = bin_df.select_dtypes(include=['float64', 'int64', 'bool'])
bin_df = bin_df[[col for col in columns if col in bin_df.columns]]

#initialize standard scaler
S_scaler = StandardScaler()

#fit scaler to cleaned data 
scaled_data = S_scaler.fit_transform(con_df) #save as numpy array

#save back in dataframe form and print
con_df = pd.DataFrame(scaled_data, columns = con_df.columns)

#initalize quantile transformer, more aggressive towards highlighting anomalies
Q_scaler = QuantileTransformer(output_distribution='normal')  

#fit scaler to cleaned data 
Q_scaled_data = Q_scaler.fit_transform(bin_df) #save as numpy array

#save back in dataframe form and print
bin_df = pd.DataFrame(Q_scaled_data, columns = bin_df.columns)

print('reducing data dimensions')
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
    print(pca.n_components_) #check # of components
    return reduced_df, pca_data
con_df, con_pca_data = reduce_data(con_df)
bin_df, bin_pca_data = reduce_data(bin_df)

print('training lstm')
def train_lstm(df, sequenced_data, sequence_length=10):
    n_features = sequenced_data.shape[2]  # Number of features in each sequence
    
    # Model architecture
    model = Sequential([
        Input(shape=(sequence_length, n_features)),
        LSTM(64, return_sequences=True),
        LSTM(32, return_sequences=True),
        Dense(n_features)  # Output a sequence with n_features at each time step
    ])
    
    # Compile and train
    model.compile(optimizer='adam', loss='mse')
    
    # Split for validation to end epochs early. Shuffles data to prevent focusing on one time preiod and overfitting
    sequenced_data = sequenced_data[np.random.permutation(len(sequenced_data))]
    history = model.fit(sequenced_data, sequenced_data, epochs=50, verbose=1, batch_size = 32, validation_split = 0.2, callbacks=[EarlyStopping(patience=5, monitor='val_loss')])

    print(f"Final training loss: {history.history['loss'][-1]}")

    # Detect anomalies
    reconstruction = model.predict(sequenced_data)
     # Mean Squared Error values to show how well the model reconstructs the input sequences
    errors = np.mean((sequenced_data - reconstruction) ** 2, axis=(1, 2)) 
    threshold = np.percentile(errors, 97)  # Set threshold at 97th percentile
    anomalies = errors > threshold  # numpy array of booleans indicating anomalies

    print('lstm_threshold:', threshold)
    print(f"Number of anomalies detected: {np.sum(anomalies)}")
    
    #align indices with the original dataframe
    indices = df.index[sequence_length - 1:sequence_length - 1 + len(errors)]
    
    # Ensure indices are valid
    valid_indices = [idx for idx in indices if idx in df.index]
    
    errors = errors[:len(valid_indices)]  # Truncate to match
    anomalies = anomalies[:len(valid_indices)]  # Truncate to match
    
    if len(valid_indices) != len(errors):
        print(f"Warning: Length mismatch. Valid indices: {len(valid_indices)}, errors: {len(errors)}")

    return model, errors, threshold, anomalies, valid_indices

#retrieve LSTM model and errors
lstm_model, lstm_errors, lstm_threshold, lstm_anomalies, valid_indices = train_lstm(con_df, sequenced_data)

#use min-max normalization and add it to the dataframe
normalized_errors = (lstm_errors - np.min(lstm_errors)) / (np.max(lstm_errors) - np.min(lstm_errors))
con_df['lstm_anomaly_score'] = np.nan  # or 0 if preferred
bin_df['lstm_anomaly_score'] = np.nan  # or 0 if preferred
con_df.loc[valid_indices, 'lstm_anomaly_score'] = normalized_errors
bin_df.loc[valid_indices, 'lstm_anomaly_score'] = normalized_errors
con_df.dropna(inplace=True)
bin_df.dropna(inplace=True)
print(len(con_df), len(bin_df))
#convert column names to strings before LOF
con_df.columns = con_df.columns.astype(str)
bin_df.columns = bin_df.columns.astype(str)
feature_names = con_df.columns.tolist()
print("Feature names:", feature_names)
print("Type of feature_names:", type(feature_names))
print("Type of each feature name:", [type(name) for name in feature_names])

print('running LOF')
def run_lof(df):
    
    train_size = int(0.7 * len(df))  # 70% of dataset
    train_df, test_df = df[:train_size], df[train_size:]  # Split data
    index_test = test_df.index  # Use row indices for test set

    scores = []
    n_neighbors_range = [5, 10, 50]  # Test n_neighbors from 5 to 50
    best_n_neighbors = None
    best_score = float('-inf')
    best_lof = None

    for n in tqdm(n_neighbors_range):
        # Initialize and fit LOF
        lof = LocalOutlierFactor(n_neighbors=n, novelty=True)
        lof.fit(train_df)
        # Compute average negative decision function score on test data
        score = -lof.decision_function(test_df).mean()
        scores.append(score)
        # Update best parameters if score is higher (less negative)
        if score > best_score:
            best_score = score
            best_n_neighbors = n
            best_lof = lof

    # 4. Plot n_neighbors vs. scores to visualize tuning
    plt.figure(figsize=(10, 5))
    plt.plot(n_neighbors_range, scores, marker='o')
    plt.xlabel('Number of Neighbors (n_neighbors)')
    plt.ylabel('Average Negative Decision Function Score')
    plt.title(f'LOF Tuning (Best n_neighbors: {best_n_neighbors})')
    plt.grid(True)
    plt.tight_layout()
    plt.show(block=False)
    plt.pause(10)
    plt.close()

    # 5. Detect anomalies using the best model
    anomaly_scores = best_lof.decision_function(test_df)
    # Set threshold at 1st percentile
    threshold = np.percentile(anomaly_scores, 1)
    is_anomaly = anomaly_scores < threshold  # Boolean array for anomalies

    # 6. Plot anomalies over time using row indices
    plt.figure(figsize=(12, 6))
    # Plot all test data using row indices
    plt.plot(index_test, anomaly_scores, label='Anomaly Score', color='blue', alpha=0.5)
    # Highlight anomalies
    anomaly_points = anomaly_scores[is_anomaly]
    anomaly_indices = index_test[is_anomaly]
    plt.scatter(anomaly_indices, anomaly_points, color='red', label='Anomalies', s=100, marker='x')
    plt.xlabel('Row Index')
    plt.ylabel('Anomaly Score')
    plt.title(f'Anomaly Detection Over Indices (n_neighbors={best_n_neighbors})')
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show(block=False)
    plt.pause(10)
    plt.close()

    # 7. Print results
    print(f"Best n_neighbors: {best_n_neighbors}")
    print(f"Best average negative decision function score: {best_score:.4f}")
    anomalies = pd.DataFrame({
        'index': anomaly_indices,
        'value': anomaly_points.flatten(),
        'anomaly_score': anomaly_scores[is_anomaly]
    })
    print("\nDetected Anomalies:")
    print(anomalies)
    return best_lof, anomalies
best_con_lof, anomalies = run_lof(con_df)
best_bin_lof, anomalies = run_lof(bin_df)

print('running hdbscan')

def run_hdbscan(df, n_samples=100000):

    #tuple of min_cluster_size and models
    models = []
    
    #compiles output information into a dataframe with specific columns (use min_cluster_size as row index)
    results_df = pd.DataFrame(columns=[
        'n_clusters',
        'noise_points',
        'sil_score',
        'db_score',
        'ch_score',
    ])

    #initalize pca for visualization
    pca = PCA(n_components=3)
    df_3d = pca.fit_transform(df[:n_samples])

    #shows which features contribute more to the principal dimensions
    print(pd.DataFrame(pca.components_, columns=df.columns)) #makes a dataframe containing feature contribution and column name

    for curr_min_cluster_size in tqdm([10, 50, 100, 500, 1000]): #use tqdm to keep track of iteration time, optimal parameter is 10
        print(f'Checking min_cluster_size={curr_min_cluster_size}...')
        
        # Create HDBSCAN instance with basic parameters
        print('Starting HDBSCAN fit...')
        hdb = HDBSCAN(
            min_cluster_size=curr_min_cluster_size, #set to current looping variable
            min_samples= 2 * len(df.columns), #principle of 2 * number of features
            cluster_selection_method='eom',  #Faster at selecting clusters
            algorithm='ball_tree',      #faster for high-dimensional data and is efficient for large datasets
        ).fit(df_3d[:n_samples])
        models.append((curr_min_cluster_size, hdb))

        #save and print labels/label count
        labels = hdb.labels_
        print(np.unique(labels, return_counts=True))
        
        mask = labels != -1  #Ignore noise points for score
        n_valid_samples = np.sum(mask)
        #initalize first to prevent valueError in S_results_df
        db_score = np.nan
        ch_score = np.nan
        n_clusters = len(set(labels[mask])) if n_valid_samples > 0 else 0
        if n_valid_samples > 1 and n_clusters > 1:
            try:
                sil_score = silhouette_score(df[:n_samples][mask], labels[mask])
                db_score = davies_bouldin_score(df[:n_samples][mask], labels[mask])
                ch_score = calinski_harabasz_score(df[:n_samples][mask], labels[mask])
                print(f"Silhouette Score: {sil_score:.4f}")
                print(f"Davies-Bouldin Score: {db_score:.4f}")
                print(f"Calinski-Harabasz Score: {ch_score:.4f}")
            except ValueError as e:
                print(f"Error computing scores: {e}")
        else:
            print(f"Skipping score calculation: {n_valid_samples} valid samples, {n_clusters} clusters")

        # Create a new row for the results
        new_row = {
            'min_cluster_size': curr_min_cluster_size,
            'n_clusters': len(set(labels)) - (1 if -1 in labels else 0),
            'noise_points': np.sum(labels == -1),
            'sil_score': sil_score,
            'db_score': db_score,
            'ch_score': ch_score,
        }
        # Append to results DataFrame
        results_df.loc[curr_min_cluster_size] = new_row

        #visualize clusters with scatter plot
        fig = plt.figure(figsize=(8, 6))
        ax = fig.add_subplot(111, projection='3d')
        scatter = ax.scatter(df_3d[:, 0], df_3d[:, 1], df_3d[:, 2], c = labels, cmap = 'Spectral', s = 10, alpha = 0.6, edgecolors = 'none' )
        ax.set_xlabel('Dimension 1')
        ax.set_ylabel('Dimension 2')
        ax.set_zlabel('Dimension 3')
        for label in range(len(np.unique(labels))):
            #adds 0.1 to x pos each time
            ax.text2D(0.1 + (label / 20), 0.95, f'C{label}', transform=ax.transAxes, fontsize=16, color=scatter.cmap(scatter.norm(label)))

        plt.tight_layout()
        plt.show(block=False)
        plt.pause(10)
        plt.close()
    
    #iterate through results_df to normalize and combine scores
    for idx in results_df.index:
        sil = results_df.loc[idx, 'sil_score']
        db = results_df.loc[idx, 'db_score']
        ch = results_df.loc[idx, 'ch_score']
        sil_min, sil_max = results_df['sil_score'].min(), results_df['sil_score'].max()
        db_min, db_max = results_df['db_score'].min(), results_df['db_score'].max()
        ch_min, ch_max = results_df['ch_score'].min(), results_df['ch_score'].max()
        # Normalize SIL (higher is better) DB (lower is better) and CH (higher is better)
        norm_sil = (sil - sil_min) / (sil_max - sil_min) if sil_max != sil_min else 0
        norm_db = (db_max - db) / (db_max - db_min) if db_max != db_min else 0
        norm_ch = (ch - ch_min) / (ch_max - ch_min) if ch_max != ch_min else 0
         # Combine scores (equal weighting)
        results_df.loc[idx, 'combined_score'] = (
            0.25 * norm_sil + 
            0.55 * norm_db + 
            0.2 * norm_ch
        )  
        
    print(results_df)    
        
    #find the best min_cluster_size based on the index of the highest combined score   
    best_min_cluster_size = results_df['combined_score'].idxmax()
    for min_size, model in models:
        if min_size == best_min_cluster_size:
            best_model = model
            break

    return results_df, best_model

con_results, best_con_hdbscan = run_hdbscan(con_df)
bin_results, best_bin_hdbscan = run_hdbscan(bin_df)


print('running forest')
def run_forest_classifier(df, model):
    labels = model.labels_
    
    feature_train, feature_test, label_train, label_test = train_test_split(df, labels, test_size = 0.2, random_state = 3, stratify = labels) #stratify helps ensure similar proportions of labels
    
    # Train classifier to approximate HDBSCAN's decisions
    forest = RandomForestClassifier(n_estimators=1000, random_state=42)                              
    start_time = time.time()
    forest.fit(feature_train, label_train)
    end_time = time.time()
    print(f"Model training time: {end_time - start_time:.2f} seconds")

    # Evaluate accuracy with test sample
    label_pred = forest.predict(feature_test)
    model_score = accuracy_score(label_test, label_pred)
    print(f"Test set accuracy: {model_score:.4f}")

    # Calculate prediction scores (probabilities) for test set
    pred_scores = forest.predict_proba(feature_test)
    # Print summary of prediction scores
    print("\nPrediction Scores Summary (Test Set):")
    for i, class_name in enumerate(forest.classes_): #get the actual column and the label of that column
        class_scores = pred_scores[:, i] #select the column containing the probabilities of that label for each row
        print(f"Class {class_name}: Mean probability = {np.mean(class_scores):.4f}, "
              f"Min = {np.min(class_scores):.4f}, Max = {np.max(class_scores):.4f}")

    print('running SHAP')
    #calculate using SHAP, initialize tree explainer
    start_time = time.time()
    explainer = TreeExplainer(forest, approximate=True)
    #set to data subset to reduce calculation time
    subset_df = df.sample(n=3000, random_state=3)
    shap_values = []
    for i in tqdm(range(0, len(subset_df), 100), desc="Computing SHAP values"):
        batch = subset_df.iloc[i:i+100]
        shap_values.append(explainer.shap_values(batch))
    shap_values = np.concatenate(shap_values, axis=0)
    end_time = time.time()
    print(f"SHAP Calculation time: {end_time - start_time:.2f} seconds")
    # Plot summary (for all clusters)
    feature_names = [str(name) for name in df.columns.tolist()]
    class_names = [str(c) for c in forest.classes_]
    print("Feature names:", feature_names)
    print("Class names:", class_names)
    print("Shape of df:", df.shape)
    print("SHAP values shapes:", [sv.shape for sv in shap_values])
    shap.summary_plot(shap_values, subset_df, plot_type="bar", class_names=forest.classes_, feature_names=subset_df.columns.tolist())
    return forest, pred_scores, model_score

con_forest, con_pred_scores, con_forest_accuracy = run_forest_classifier(con_df, best_con_hdbscan)
bin_forest, bin_pred_scores, bin_forest_accuracy = run_forest_classifier(bin_df, best_bin_hdbscan)
