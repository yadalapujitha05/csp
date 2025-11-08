
# Simple feed suggestion logic.
# Input: history = list of records with fields: date, feed_type, feed_amount_kg, mortality_pct, weight_avg_grams
# This returns suggestion: recommended_feed_type, recommended_daily_amount_kg, justification
from statistics import mean

def suggest_feed_from_history(history):
    if not history:
        return {'recommended_feed_type':'standard_pellet','recommended_daily_amount_kg':1.0,'justification':'no history, default suggestion'}
    # compute average daily feed in last 7 records
    last = history[-7:]
    try:
        avg_feed = mean([float(r.get('feed_amount_kg',0)) for r in last])
    except Exception:
        avg_feed = 1.0
    # simple rule: if mortality > 5% => reduce feed 20%; if avg weight < 20g => increase by 20%
    mort_rates = [float(r.get('mortality_pct',0)) for r in last]
    weights = [float(r.get('weight_avg_grams',0)) for r in last if r.get('weight_avg_grams') is not None]
    recommendation = avg_feed
    justification = []
    if any(m>5 for m in mort_rates):
        recommendation *= 0.8
        justification.append('high mortality detected -> reduce feed by 20%')
    if weights and mean(weights) < 20:
        recommendation *= 1.2
        justification.append('small average weight detected -> increase feed by 20%')
    # clamp
    if recommendation < 0.1:
        recommendation = 0.1
    return {'recommended_feed_type':'standard_pellet','recommended_daily_amount_kg':round(recommendation,3),'justification':' ; '.join(justification) if justification else 'based on average history'}
