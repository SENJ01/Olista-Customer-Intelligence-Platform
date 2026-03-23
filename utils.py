import numpy as np

def calc_health_score(metrics, weights):
    """
    Calculates weighted health score based on business priorities.
    metrics: dict containing avg_review, late_rate, repeat_rate, etc.
    weights: dict containing w_revenue, w_delivery, etc.
    """
    total_w = sum(weights.values())
    if total_w == 0: return 50

    s_delivery = max(0, 100 - (metrics['late_rate'] * 3))
    s_reviews = (metrics['avg_review'] / 5) * 100 if not np.isnan(metrics['avg_review']) else 50
    s_retention = min(100, metrics['repeat_rate'] * 10)
    s_revenue = 70  # Baseline

    score = ((s_revenue * weights['revenue'] +
              s_delivery * weights['delivery'] +
              s_reviews * weights['reviews'] +
              s_retention * weights['retention']) / total_w)
    
    return round(score, 1)