import numpy as np
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.persistence import StageTracker

def reanalyze_eeg():
    ds = load_dataset("neural_eeg")
    channels = ['AF3', 'F3', 'F4', 'AF4']
    channel_data = ds.channel_data()
    
    # Corrected filter: b, a = butter(...), filtfilt(b, a, X)
    fs = 128
    
    results = {}
    
    for ch in channels:
        raw = channel_data[ch]
        raw = (raw - np.mean(raw)) / np.std(raw)
        
        # Bandpass (example: alpha 8-13Hz)
        b, a = butter(3, [8, 13], btype='band', fs=fs)
        filtered = filtfilt(b, a, raw)
        
        # Sanity check: Filtered RMS vs Raw RMS
        filtered_rms = np.sqrt(np.mean(filtered**2))
        raw_rms = np.sqrt(np.mean(raw**2))
        ratio = filtered_rms / raw_rms
        
        # Gate: ratio ∈ [1e-3, 1e2]
        if not (1e-3 <= ratio <= 1e2):
            print(f"Filter sanity gate failed for {ch}: ratio {ratio}")
            continue
            
        results[ch] = {'rms_ratio': ratio, 'filtered_data_std': np.std(filtered)}
        
    tracker = StageTracker('triple_cell_realdata_v1')
    tracker.save_stage('corrected_eeg_metrics', results)
    print("Corrected EEG metrics (with RMS gate) saved.")

if __name__ == '__main__':
    reanalyze_eeg()
