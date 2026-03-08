# UDP Heart Rate Processor for PC
import socket
import json
import time
import threading
from collections import deque
import numpy as np
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Try to import scipy for advanced filtering, fallback to simple filter if not available
try:
    from scipy.signal import find_peaks, butter, filtfilt
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("Warning: scipy not available, using simplified signal processing")

from .analytics import calculate_hrv, get_valid_rhr, assess_cardiovascular_risk, detect_stress_level, assess_trend
from .database import log_data

UDP_IP = '0.0.0.0'
UDP_PORT = 5006  # Changed from 5005 to avoid permission issues

BUFFER_SIZE = 1024
SAMPLE_RATE = 100  # Hz
WINDOW_SIZE = SAMPLE_RATE * 10  # 10 seconds
BPM_HISTORY_SIZE = 60

ppg_buffer = deque(maxlen=WINDOW_SIZE)
bpm_history = deque(maxlen=BPM_HISTORY_SIZE)

last_peak_times = []

# Bandpass filter for PPG signal (0.5Hz - 4.0Hz)
def create_bandpass_filter(lowcut=0.5, highcut=4.0, fs=100.0, order=4):
    if SCIPY_AVAILABLE:
        nyquist = 0.5 * fs
        low = lowcut / nyquist
        high = highcut / nyquist
        b, a = butter(order, [low, high], btype='band')
        return b, a
    else:
        # Fallback: return None, will use simple moving average
        return None, None

# Apply bandpass filter to signal
def apply_bandpass_filter(signal, b, a):
    if SCIPY_AVAILABLE and b is not None and a is not None:
        return filtfilt(b, a, signal)
    else:
        # Fallback: simple moving average filter
        window_size = 5
        if len(signal) < window_size:
            return signal
        return np.convolve(signal, np.ones(window_size)/window_size, mode='same')

# Peak detection with fallback
def find_peaks_fallback(signal, distance=40, prominence=0.5):
    if SCIPY_AVAILABLE:
        peaks, _ = find_peaks(signal, distance=distance, prominence=prominence*np.std(signal))
        return peaks
    else:
        # Simple peak detection fallback
        peaks = []
        threshold = np.mean(signal) + 0.5 * np.std(signal)
        min_distance = distance

        for i in range(1, len(signal) - 1):
            if (signal[i] > signal[i-1] and signal[i] > signal[i+1] and
                signal[i] > threshold and
                (len(peaks) == 0 or i - peaks[-1] >= min_distance)):
                peaks.append(i)
        return np.array(peaks)

# Heart rate classification
def classify_bpm(bpm):
    if bpm < 60:
        return 'Bradycardia'
    elif bpm <= 100:
        return 'Normal'
    else:
        return 'Tachycardia'

# UDP listener thread
def udp_listener():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((UDP_IP, UDP_PORT))
        print(f"UDP listener bound to {UDP_IP}:{UDP_PORT}")
    except OSError as e:
        print(f"Failed to bind UDP socket: {e}")
        print("UDP listener will not start. Check if port is already in use.")
        return

    while True:
        data, _ = sock.recvfrom(BUFFER_SIZE)
        try:
            msg = json.loads(data.decode())
            if 'batch' in msg:
                # Handle batched data
                for sample in msg['batch']:
                    ppg_buffer.append(sample['ir'])  # Use IR for heart rate
            else:
                # Fallback for single samples (backward compatibility)
                ppg_buffer.append(msg['ir'])
        except Exception:
            continue

def process_ppg():
    global last_peak_times
    # Create bandpass filter
    b, a = create_bandpass_filter()

    while True:
        if len(ppg_buffer) < SAMPLE_RATE * 3:
            time.sleep(0.5)
            continue
        arr = np.array(ppg_buffer)

        # Apply bandpass filter to remove noise (0.5Hz - 4.0Hz)
        filtered = apply_bandpass_filter(arr, b, a)

        # Peak detection on filtered signal
        peaks = find_peaks_fallback(filtered, distance=int(SAMPLE_RATE*0.4), prominence=0.5)
        now = time.time()

        # Calculate BPM
        if len(peaks) > 1:
            # Create timestamps for peaks (convert to milliseconds for HRV calculation)
            peak_times_ms = (np.linspace(now - len(arr)/SAMPLE_RATE, now, len(arr))[peaks] * 1000).tolist()

            intervals = np.diff(np.linspace(now - len(arr)/SAMPLE_RATE, now, len(arr))[peaks])
            if len(intervals) > 0:
                bpm = 60.0 / np.mean(intervals)
                bpm_history.append(bpm)
                last_peak_times = peak_times_ms

                # Use analytics functions
                hrv = calculate_hrv(peak_times_ms)
                valid_rhr = get_valid_rhr(list(bpm_history))
                risk_assessment = assess_cardiovascular_risk(bpm)
                stress_level = detect_stress_level(hrv, valid_rhr)

                # RHR (use valid RHR if available, otherwise fallback)
                rhr_display = valid_rhr if valid_rhr is not None else (np.mean(list(bpm_history)[-10:]) if len(bpm_history) >= 10 else bpm)

                # Classification
                label = classify_bpm(bpm)

                # Temporal trend (compare last 60s to last 5min)
                trend_str = assess_trend(list(bpm_history))

                # Log data to database
                cardiac_workload = "Increased" if bpm > 100 else ("Low" if bpm < 60 else "Normal")
                log_data(int(bpm), label, stress_level, cardiac_workload)

                # Output enhanced analysis
                print(f"BPM: {bpm:.1f} | RHR: {rhr_display:.1f} | {label}")
                print(f"HRV (RMSSD): {hrv:.4f}s | Risk: {risk_assessment['category'].title()}")
                print(f"Trend: {trend_str} | Stress: {stress_level}")
                print(f"Description: {risk_assessment['description']}")
                print("-" * 60)
        time.sleep(1)

if __name__ == '__main__':
    threading.Thread(target=udp_listener, daemon=True).start()
    process_ppg()
