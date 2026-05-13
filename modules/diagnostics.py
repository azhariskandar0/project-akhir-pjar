def calculate_health_score(latency, download=None, upload=None):
    """
    Calculates a 0-100 health score for the network connection.
    If speed test data is not available, it calculates based on latency alone.
    """
    score = 100
    
    # Latency penalty
    if latency is None:
        return 0 # Connection offline
        
    if latency > 150:
        score -= 40
    elif latency > 80:
        score -= 20
    elif latency > 40:
        score -= 5
        
    # Speed penalty
    if download is not None:
        if download < 10:
            score -= 30
        elif download < 25:
            score -= 15
        elif download < 50:
            score -= 5
            
    if upload is not None:
        if upload < 2:
            score -= 15
        elif upload < 5:
            score -= 5

    # Ensure score stays in bounds
    return max(0, min(100, score))

def get_basic_issues(latency, download=None, upload=None):
    """
    Returns a list of detected issues based on the metrics.
    """
    issues = []
    
    if latency is None:
        issues.append({
            "severity": "critical",
            "title": "Network Offline",
            "description": "Could not reach the internet.",
            "fix": "Check your WiFi connection or restart your router."
        })
        return issues
        
    if latency > 100:
        issues.append({
            "severity": "warning",
            "title": "High Latency (Slow Response)",
            "description": f"Your latency is {latency:.0f}ms. The network feels sluggish.",
            "fix": "1. Close bandwidth-heavy apps\n2. Move closer to the router\n3. Restart modem"
        })
        
    if download is not None and download < 15:
        issues.append({
            "severity": "warning",
            "title": "Slow Download Speed",
            "description": f"Your download speed is only {download} Mbps.",
            "fix": "If you are paying for faster internet, contact your ISP. Ensure nobody is downloading large files."
        })
        
    if upload is not None and upload < 5:
        issues.append({
            "severity": "info",
            "title": "Slow Upload Speed",
            "description": f"Your upload speed is {upload} Mbps. Video calls might be choppy.",
            "fix": "Close any apps syncing large files (like Google Drive or Dropbox)."
        })
        
    return issues
