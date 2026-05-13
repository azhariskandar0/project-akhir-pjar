import subprocess
import platform
import speedtest
import re

def measure_latency(host="8.8.8.8"):
    """
    Measures latency to a host using the system's ping command to avoid root privilege requirements.
    """
    if platform.system().lower() == 'windows':
        command = ['ping', '-n', '1', '-w', '1000', host]
    elif platform.system().lower() == 'darwin':
        command = ['ping', '-c', '1', '-W', '1000', host] # macOS timeout is in ms
    else:
        command = ['ping', '-c', '1', '-W', '1', host] # Linux timeout is in seconds
    
    try:
        output = subprocess.check_output(command, stderr=subprocess.STDOUT, universal_newlines=True)
        
        # Parse output for time=XX ms
        if platform.system().lower() == 'windows':
            match = re.search(r'time[=<](\d+)ms', output)
        else:
            match = re.search(r'time=([\d\.]+)\s*ms', output)
            
        if match:
            return float(match.group(1))
        return None
    except subprocess.CalledProcessError:
        return None
    except Exception:
        return None

def run_speedtest():
    """
    Runs a full speedtest (Download/Upload).
    This can take 10-20 seconds.
    """
    try:
        st = speedtest.Speedtest(secure=True)
        st.get_best_server()
        download_bps = st.download()
        upload_bps = st.upload()
        
        # Convert to Mbps
        download_mbps = download_bps / 1_000_000
        upload_mbps = upload_bps / 1_000_000
        
        return {
            "download": round(download_mbps, 2),
            "upload": round(upload_mbps, 2),
            "ping": round(st.results.ping, 2),
            "server": st.results.server['sponsor'] + " (" + st.results.server['name'] + ")"
        }
    except speedtest.ConfigRetrievalError:
        return {"error": "Could not connect to speedtest servers. Check your internet connection."}
    except Exception as e:
        return {"error": str(e)}

def get_wifi_info():
    """
    Instantly gets local WiFi signal strength and link speed (Transmit Rate).
    Supports macOS and Windows.
    """
    try:
        if platform.system().lower() == 'darwin':
            output = subprocess.check_output(['system_profiler', 'SPAirPortDataType'], stderr=subprocess.STDOUT, universal_newlines=True)
            signal_match = re.search(r'Signal / Noise: ([-0-9]+) dBm', output)
            rate_match = re.search(r'Transmit Rate: ([0-9]+)', output)
            
            signal = int(signal_match.group(1)) if signal_match else None
            rate = float(rate_match.group(1)) if rate_match else None
            
            if signal is not None or rate is not None:
                return {"signal_dbm": signal, "link_speed_mbps": rate}
                
        elif platform.system().lower() == 'windows':
            output = subprocess.check_output(['netsh', 'wlan', 'show', 'interfaces'], stderr=subprocess.STDOUT, universal_newlines=True)
            signal_match = re.search(r'Signal\s*:\s*([0-9]+)%', output)
            rate_match = re.search(r'Receive rate \(Mbps\)\s*:\s*([0-9\.]+)', output)
            
            if signal_match:
                quality = int(signal_match.group(1))
                signal = (quality / 2) - 100
            else:
                signal = None
                
            rate = float(rate_match.group(1)) if rate_match else None
            
            if signal is not None or rate is not None:
                return {"signal_dbm": signal, "link_speed_mbps": rate}
    except Exception:
        pass
    return None
