from statistics import mean

def analyze(rows, threshold=85):
    result = []
    temps = [r['temperature'] for r in rows if r.get('temperature') is not None]
    if len(temps) >= 5 and all(t >= threshold for t in temps[-5:]):
        result.append('Sustained high temperature: last five available readings exceed threshold.')
    if len(temps) >= 5 and temps[-1] - temps[-5] >= 10:
        result.append('Temperature increased by at least 10°C over five available readings.')
    return result

def summarize(rows):
    report = {'samples': len(rows)}
    for key in ('temperature', 'utilization', 'watts', 'used_mb', 'cpu', 'ram'):
        values = [r[key] for r in rows if r.get(key) is not None]
        report[key] = {'mean': round(mean(values), 2), 'max': max(values)} if values else None
    return report
