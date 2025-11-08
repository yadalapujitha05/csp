
# Simple water quality analyzer.
# Expects a dict with potential keys: pH, dissolved_oxygen_mg_l, ammonia_mg_l, turbidity_NTU, salinity_ppt
def analyze_water_report(report):
    # set defaults if missing
    ph = report.get('pH')
    do = report.get('dissolved_oxygen_mg_l')
    nh3 = report.get('ammonia_mg_l')
    turb = report.get('turbidity_NTU')
    sal = report.get('salinity_ppt')

    status = []
    risk_score = 0

    if ph is not None:
        if ph < 6.5 or ph > 9.0:
            status.append('pH out of optimal range (6.5-9.0)')
            risk_score += 2
    if do is not None:
        if do < 4.0:
            status.append('Low dissolved oxygen (<4 mg/L)')
            risk_score += 3
    if nh3 is not None:
        if nh3 > 0.5:
            status.append('High ammonia (>0.5 mg/L)')
            risk_score += 4
    if turb is not None:
        if turb > 50:
            status.append('Very turbid water')
            risk_score += 1
    # Basic classification
    if risk_score >= 5:
        quality = 'Poor'
        suggested_feed = 'low-protein, slow-sinking'
        safe_daily_feed_kg_per_m3 = 0.01
    elif risk_score >= 2:
        quality = 'Moderate'
        suggested_feed = 'moderate-protein, sinking'
        safe_daily_feed_kg_per_m3 = 0.02
    else:
        quality = 'Good'
        suggested_feed = 'standard pellet, balanced protein'
        safe_daily_feed_kg_per_m3 = 0.03

    return {
        'quality': quality,
        'reasons': status,
        'suggested_feed_type': suggested_feed,
        'safe_daily_feed_kg_per_m3': safe_daily_feed_kg_per_m3,
        'risk_score': risk_score
    }
