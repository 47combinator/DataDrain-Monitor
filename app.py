from flask import Flask, render_template_string, jsonify
import numpy as np, json
from logic import generate_data, merge_sort, linear_search_violators, broadcast_percent, flag_power_users

app = Flask(__name__)
NUM_USERS, NUM_DAYS, DAILY_CAP = 20, 30, 50

@app.route('/')
def dashboard():
    users = generate_data(NUM_USERS, NUM_DAYS)
    totals = [(uid, round(sum(d), 2)) for uid, d in users.items()]
    sorted_users = merge_sort(totals)
    sorted_users.reverse()
    violators = linear_search_violators(users, DAILY_CAP, 5)
    user_ids, usage_array, percent_of_cap = broadcast_percent(users, DAILY_CAP)
    broadcast = [{'uid': uid, 'avg': round(float(np.mean(percent_of_cap[i])), 1),
                  'max': round(float(np.max(percent_of_cap[i])), 1)} for i, uid in enumerate(user_ids)]
    power, mu, sigma, threshold, monthly = flag_power_users(usage_array, user_ids)
    power_list = [{'uid': u, 'total': round(t, 2)} for u, t in power]
    all_totals = [{'uid': uid, 'total': round(float(monthly[i]), 2),
                   'flagged': float(monthly[i]) > threshold} for i, uid in enumerate(user_ids)]
    chart_data = json.dumps([{'uid': uid, 'total': round(float(monthly[i]), 2)} for i, uid in enumerate(user_ids)])

    return render_template_string(HTML,
        NUM_USERS=NUM_USERS, NUM_DAYS=NUM_DAYS, DAILY_CAP=DAILY_CAP,
        sample_uid=user_ids[0], sample=users[user_ids[0]][:5],
        sorted_users=sorted_users, violators=violators,
        broadcast=broadcast, shape=usage_array.shape,
        mu=round(mu, 2), sigma=round(sigma, 2), threshold=round(threshold, 2),
        power=power_list, all_totals=all_totals, chart_data=chart_data,
        network_total=round(float(monthly.sum()), 2))

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data-Drain | ISP Usage Monitor</title>
    <meta name="description" content="ISP Power User Detection using Merge Sort, Linear Search, NumPy Broadcasting, and Statistical Analysis">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
        :root {
            --bg: #09090b; --bg-raised: #111113; --bg-card: #141416;
            --bg-hover: #1c1c1f; --border: #1e1e22; --border-light: #2a2a2e;
            --text: #fafafa; --text-sec: #a1a1aa; --text-muted: #71717a;
            --danger: #ef4444; --danger-soft: rgba(239,68,68,0.1);
            --success: #22c55e; --success-soft: rgba(34,197,94,0.1);
            --warning: #f59e0b; --warning-soft: rgba(245,158,11,0.1);
            --radius: 12px;
        }
        html { scroll-behavior: smooth; }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background: var(--bg); color: var(--text);
            line-height: 1.6; -webkit-font-smoothing: antialiased;
            overflow-x: hidden;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
        a { color: var(--text); text-decoration: none; }

        /* ═══════ Scroll Progress ═══════ */
        .scroll-progress {
            position: fixed; top: 0; left: 0; height: 3px; z-index: 200;
            background: linear-gradient(90deg, var(--danger), var(--warning), var(--success));
            width: 0%; border-radius: 0 2px 2px 0;
        }

        /* ═══════ Navbar ═══════ */
        .navbar {
            position: fixed; top: 3px; width: 100%; z-index: 100;
            background: rgba(9,9,11,0.7); backdrop-filter: blur(24px) saturate(180%);
            border-bottom: 1px solid var(--border); height: 64px;
            transition: all 0.4s cubic-bezier(.4,0,.2,1);
        }
        .navbar.scrolled { background: rgba(9,9,11,0.96); box-shadow: 0 8px 40px rgba(0,0,0,0.5); }
        .navbar .container { display: flex; align-items: center; justify-content: space-between; height: 100%; }
        .nav-logo { font-size: 18px; font-weight: 800; letter-spacing: -0.5px; transition: transform 0.3s; }
        .nav-logo:hover { transform: scale(1.04); }
        .nav-logo span { font-weight: 400; color: var(--text-muted); }
        .nav-links { display: flex; gap: 28px; list-style: none; }
        .nav-links a {
            font-size: 13px; color: var(--text-sec); font-weight: 400;
            transition: color 0.3s; position: relative; padding: 4px 0;
        }
        .nav-links a:hover { color: var(--text); }
        .nav-links a.active { color: var(--text); }
        .nav-links a::after {
            content: ''; position: absolute; bottom: -2px; left: 0; width: 0; height: 2px;
            background: var(--text); transition: width 0.3s ease; border-radius: 1px;
        }
        .nav-links a:hover::after, .nav-links a.active::after { width: 100%; }
        .nav-cta {
            padding: 8px 20px; border-radius: 8px; background: var(--text);
            color: var(--bg); font-size: 13px; font-weight: 600;
            border: none; cursor: pointer; transition: all 0.3s;
        }
        .nav-cta:hover { opacity: 0.85; transform: scale(1.04); }

        /* ═══════ Shared ═══════ */
        .badge {
            display: inline-block; padding: 6px 16px;
            border: 1px solid var(--border-light); border-radius: 999px;
            font-size: 11px; font-weight: 500; letter-spacing: 2px;
            text-transform: uppercase; color: var(--text-muted); margin-bottom: 24px;
            transition: all 0.3s;
        }
        .badge:hover { border-color: var(--text-sec); color: var(--text-sec); }
        .btn {
            display: inline-block; padding: 12px 28px; border-radius: 8px;
            font-size: 14px; font-weight: 600; cursor: pointer;
            transition: all 0.35s cubic-bezier(.4,0,.2,1); border: 1px solid; text-decoration: none;
            position: relative; overflow: hidden;
        }
        .btn-primary { background: var(--text); color: var(--bg); border-color: var(--text); }
        .btn-primary:hover { opacity: 0.85; transform: translateY(-3px); box-shadow: 0 6px 24px rgba(250,250,250,0.15); }
        .btn-outline { background: transparent; color: var(--text); border-color: var(--border-light); }
        .btn-outline:hover { border-color: var(--text-sec); background: var(--bg-raised); transform: translateY(-3px); }

        /* ═══════ Hero ═══════ */
        .hero {
            position: relative; min-height: 100vh; display: flex;
            align-items: center; justify-content: center;
            text-align: center; padding: 140px 24px 100px; overflow: hidden;
        }
        .hero-canvas { position: absolute; inset: 0; pointer-events: none; }
        .hero::before {
            content: ''; position: absolute; inset: 0;
            background-image: radial-gradient(rgba(255,255,255,0.04) 1px, transparent 1px);
            background-size: 28px 28px; pointer-events: none;
            animation: grid-drift 20s linear infinite;
        }
        @keyframes grid-drift { 0% { transform: translateY(0); } 100% { transform: translateY(28px); } }
        .hero::after {
            content: ''; position: absolute; width: 900px; height: 600px;
            top: 50%; left: 50%; transform: translate(-50%, -50%);
            background: radial-gradient(ellipse, rgba(255,255,255,0.03) 0%, transparent 60%);
            pointer-events: none; animation: pulse-glow 5s ease-in-out infinite alternate;
        }
        @keyframes pulse-glow {
            0% { opacity: 0.5; transform: translate(-50%, -50%) scale(0.9); }
            100% { opacity: 1; transform: translate(-50%, -50%) scale(1.1); }
        }
        .hero-content { position: relative; z-index: 1; max-width: 720px; }
        .hero .badge { animation: pop-in 0.7s 0.1s cubic-bezier(.16,1,.3,1) both; }
        .hero h1 {
            font-size: clamp(36px, 5vw, 58px); font-weight: 800; line-height: 1.08;
            letter-spacing: -1.5px; margin-bottom: 20px;
            animation: hero-rise 1s 0.2s cubic-bezier(.16,1,.3,1) both;
        }
        .hero p {
            font-size: 16px; color: var(--text-sec); line-height: 1.7;
            max-width: 560px; margin: 0 auto 36px;
            animation: hero-rise 1s 0.35s cubic-bezier(.16,1,.3,1) both;
        }
        .hero-buttons {
            display: flex; gap: 12px; justify-content: center;
            animation: hero-rise 1s 0.5s cubic-bezier(.16,1,.3,1) both;
        }
        @keyframes hero-rise { from { opacity:0; transform:translateY(40px); filter:blur(6px); } to { opacity:1; transform:translateY(0); filter:blur(0); } }
        @keyframes pop-in { from { opacity:0; transform:scale(0.8) translateY(20px); } to { opacity:1; transform:scale(1) translateY(0); } }

        .scroll-hint {
            position: absolute; bottom: 36px; left: 50%; transform: translateX(-50%);
            display: flex; flex-direction: column; align-items: center; gap: 6px;
            animation: bounce-hint 2s infinite, hero-rise 1s 0.7s cubic-bezier(.16,1,.3,1) both;
        }
        .scroll-hint span { font-size: 10px; color: var(--text-muted); letter-spacing: 3px; text-transform: uppercase; }
        .scroll-hint .mouse {
            width: 22px; height: 34px; border: 2px solid var(--text-muted); border-radius: 11px;
            display: flex; justify-content: center; padding-top: 6px;
        }
        .scroll-hint .mouse::before {
            content: ''; width: 3px; height: 8px; border-radius: 2px; background: var(--text-muted);
            animation: scroll-wheel 1.5s infinite;
        }
        @keyframes scroll-wheel { 0% { opacity:1; transform:translateY(0); } 100% { opacity:0; transform:translateY(8px); } }
        @keyframes bounce-hint { 0%,100%{ transform:translateX(-50%) translateY(0); } 50%{ transform:translateX(-50%) translateY(6px); } }

        /* ═══════ Live Stats Ticker ═══════ */
        .live-stats {
            padding: 80px 0; border-top: 1px solid var(--border);
            position: relative; overflow: hidden;
        }
        .live-stats::before {
            content: ''; position: absolute; top: 0; left: 0; width: 200%;
            height: 1px; background: linear-gradient(90deg, transparent, var(--border-light), var(--text-muted), var(--border-light), transparent);
            animation: shimmer-line 3s linear infinite;
        }
        @keyframes shimmer-line { from { transform: translateX(-50%); } to { transform: translateX(0); } }
        .stats-row {
            display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px;
        }
        .live-stat {
            text-align: center; padding: 28px 16px; border-radius: 16px;
            border: 1px solid var(--border); background: var(--bg-raised);
            transition: all 0.4s cubic-bezier(.4,0,.2,1); cursor: default;
            position: relative; overflow: hidden;
        }
        .live-stat::after {
            content: ''; position: absolute; inset: 0;
            background: radial-gradient(circle at var(--mx,50%) var(--my,50%), rgba(255,255,255,0.03), transparent 60%);
            opacity: 0; transition: opacity 0.4s;
        }
        .live-stat:hover::after { opacity: 1; }
        .live-stat:hover { transform: translateY(-6px); border-color: var(--border-light); box-shadow: 0 16px 40px rgba(0,0,0,0.4); }
        .live-stat .stat-val { font-size: 36px; font-weight: 900; letter-spacing: -1.5px; line-height: 1; }
        .live-stat .stat-lbl { font-size: 11px; color: var(--text-muted); margin-top: 10px; text-transform: uppercase; letter-spacing: 1.5px; }

        /* ═══════ Bar Chart ═══════ */
        .chart-section { padding: 100px 0; border-top: 1px solid var(--border); }
        .chart-wrap {
            background: var(--bg-raised); border: 1px solid var(--border); border-radius: 20px;
            padding: 40px 32px 32px; position: relative; overflow: hidden;
        }
        .chart-wrap::before {
            content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
            background: linear-gradient(90deg, transparent, var(--border-light), transparent);
        }
        .chart-title { font-size: 16px; font-weight: 700; margin-bottom: 4px; }
        .chart-subtitle { font-size: 13px; color: var(--text-muted); margin-bottom: 24px; }
        .chart-canvas-wrap { position: relative; width: 100%; }
        #chartCanvas { width: 100%; display: block; border-radius: 8px; cursor: crosshair; }
        .chart-tooltip {
            position: absolute; pointer-events: none; opacity: 0;
            background: rgba(20,20,22,0.95); border: 1px solid var(--border-light);
            border-radius: 10px; padding: 12px 16px; font-size: 13px;
            backdrop-filter: blur(12px); transition: opacity 0.2s;
            z-index: 20; min-width: 140px;
        }
        .chart-tooltip.show { opacity: 1; }
        .chart-tooltip .tt-uid { font-weight: 700; font-size: 14px; margin-bottom: 4px; }
        .chart-tooltip .tt-val { color: var(--text-sec); }
        .chart-tooltip .tt-flag { color: var(--danger); font-weight: 600; font-size: 12px; margin-top: 4px; }
        .chart-legend {
            display: flex; gap: 24px; margin-top: 16px; justify-content: center;
        }
        .chart-legend-item { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--text-muted); }
        .chart-legend-dot { width: 10px; height: 10px; border-radius: 3px; }
        .chart-legend-dot.normal { background: #3f3f46; }
        .chart-legend-dot.flagged { background: var(--danger); }
        .chart-legend-dot.threshold { width: 20px; height: 2px; border-radius: 0; border-top: 2px dashed var(--danger); background: none; }

        /* ═══════ Radar + Flagging ═══════ */
        .flagging-section { padding: 100px 0; border-top: 1px solid var(--border); }
        .radar-grid { display: grid; grid-template-columns: 280px 1fr; gap: 48px; align-items: start; }
        .radar-box {
            background: var(--bg-raised); border: 1px solid var(--border); border-radius: 20px;
            padding: 36px; display: flex; flex-direction: column; align-items: center;
            position: relative; overflow: hidden;
        }
        .radar-box::before {
            content: ''; position: absolute; inset: 0;
            background: radial-gradient(circle at 50% 40%, rgba(239,68,68,0.04), transparent 70%);
        }
        .radar-wrap { position: relative; width: 160px; height: 160px; margin-bottom: 20px; }
        .radar-ring {
            position: absolute; border-radius: 50%;
            border: 1px solid rgba(239,68,68,0.15);
        }
        .radar-ring:nth-child(1) { inset: 0; }
        .radar-ring:nth-child(2) { inset: 20px; }
        .radar-ring:nth-child(3) { inset: 40px; }
        .radar-ring:nth-child(4) { inset: 60px; }
        .radar-sweep {
            position: absolute; top: 50%; left: 50%; width: 50%; height: 2px;
            background: linear-gradient(90deg, rgba(239,68,68,0.8), transparent);
            transform-origin: left center; animation: sweep 2.5s linear infinite;
            filter: blur(0.5px);
        }
        .radar-trail {
            position: absolute; top: 50%; left: 50%; width: 50%; height: 100%;
            transform-origin: left top;
            background: conic-gradient(from 0deg, transparent 0deg, rgba(239,68,68,0.08) 40deg, transparent 50deg);
            animation: sweep 2.5s linear infinite;
        }
        .radar-center {
            position: absolute; top: 50%; left: 50%; width: 8px; height: 8px;
            background: var(--danger); border-radius: 50%;
            transform: translate(-50%, -50%);
            box-shadow: 0 0 16px var(--danger), 0 0 40px rgba(239,68,68,0.2);
            animation: center-pulse 2s infinite;
        }
        @keyframes sweep { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        @keyframes center-pulse { 0%,100% { box-shadow: 0 0 16px var(--danger); } 50% { box-shadow: 0 0 24px var(--danger), 0 0 50px rgba(239,68,68,0.3); } }

        /* Radar blips */
        .radar-blip {
            position: absolute; width: 6px; height: 6px; border-radius: 50%;
            background: var(--danger);
            animation: blip-ping 3s infinite;
        }
        @keyframes blip-ping {
            0%, 70%, 100% { opacity: 0; transform: scale(0); }
            75% { opacity: 1; transform: scale(1); }
            95% { opacity: 0.5; transform: scale(2); }
        }
        .radar-status { font-size: 12px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 2px; }
        .radar-count { font-size: 48px; font-weight: 900; color: var(--danger); margin: 4px 0; letter-spacing: -2px; }

        .metric-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 24px 0; }
        .metric {
            background: var(--bg-card); border: 1px solid var(--border);
            border-radius: 14px; padding: 24px;
            transition: all 0.4s cubic-bezier(.4,0,.2,1); cursor: default;
        }
        .metric:hover { transform: translateY(-4px) scale(1.01); border-color: var(--border-light); box-shadow: 0 12px 30px rgba(0,0,0,0.3); }
        .metric-label { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 8px; }
        .metric-value { font-size: 28px; font-weight: 800; letter-spacing: -1px; }
        .alert {
            border-radius: 12px; padding: 18px 24px; margin-bottom: 10px;
            background: var(--bg-card); transition: all 0.3s;
            border-left: 3px solid transparent; cursor: default;
        }
        .alert-danger { border-left-color: var(--danger); }
        .alert-danger strong { color: var(--danger); }
        .alert-danger:hover { background: var(--danger-soft); transform: translateX(4px); }
        .alert-success { border-left-color: var(--success); }
        .alert-success strong { color: var(--success); }
        .alert-success:hover { background: var(--success-soft); }

        /* ═══════ Ranking Table ═══════ */
        .section { padding: 100px 0; border-top: 1px solid var(--border); }
        .section-header { margin-bottom: 48px; }
        .section-header h2 { font-size: clamp(24px, 3vw, 36px); font-weight: 800; letter-spacing: -0.8px; margin-bottom: 12px; }
        .section-header p { font-size: 15px; color: var(--text-sec); max-width: 600px; }
        .card {
            background: var(--bg-raised); border: 1px solid var(--border);
            border-radius: 16px; padding: 32px; margin-bottom: 20px;
            transition: all 0.3s; position: relative; overflow: hidden;
        }
        .card:hover { border-color: var(--border-light); }
        .card-dark {
            background: var(--bg-card); border: 1px solid var(--border);
            border-radius: 16px; padding: 32px; transition: border-color 0.3s;
        }
        .card-dark:hover { border-color: var(--border-light); }
        table { width: 100%; border-collapse: collapse; }
        thead th {
            text-align: left; padding: 14px 16px;
            border-bottom: 1px solid var(--border-light);
            font-size: 11px; font-weight: 600; text-transform: uppercase;
            letter-spacing: 1.5px; color: var(--text-muted);
        }
        tbody td { padding: 14px 16px; border-bottom: 1px solid var(--border); font-size: 14px; color: #d4d4d8; }
        tbody tr { transition: all 0.25s; }
        tbody tr:hover { background: var(--bg-hover); }
        .rank-cell { font-weight: 700; color: var(--text-muted); }
        .tag { display: inline-flex; align-items: center; gap: 5px; font-size: 12px; font-weight: 600; letter-spacing: 0.5px; }
        .tag-danger { color: var(--danger); }
        .tag-success { color: var(--success); }
        .tag-warning { color: var(--warning); }
        .tag-dot { width: 6px; height: 6px; border-radius: 50%; display: inline-block; }
        .tag-danger .tag-dot { background: var(--danger); box-shadow: 0 0 8px var(--danger); animation: dot-pulse 1.5s infinite; }
        .tag-success .tag-dot { background: var(--success); }
        .tag-warning .tag-dot { background: var(--warning); animation: dot-pulse 2s infinite; }
        @keyframes dot-pulse { 0%,100%{opacity:1;} 50%{opacity:0.4;} }

        /* ═══════ Code Block ═══════ */
        .code-block {
            background: #0c0c0e; border: 1px solid var(--border); border-radius: 12px;
            padding: 20px 24px; margin-top: 16px; font-family: 'JetBrains Mono', 'Courier New', monospace;
            font-size: 13px; color: #a5f3fc; line-height: 1.9; overflow-x: auto;
            position: relative;
        }
        .code-block .line-num { color: #3f3f46; user-select: none; margin-right: 16px; }

        /* ═══════ Features Grid ═══════ */
        .features { padding: 100px 0; border-top: 1px solid var(--border); }
        .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }
        .feature-card {
            background: var(--bg-raised); border: 1px solid var(--border);
            border-radius: 16px; padding: 36px 28px; text-align: center;
            transition: all 0.4s cubic-bezier(.4,0,.2,1); position: relative; overflow: hidden; cursor: default;
        }
        .feature-card::before {
            content: ''; position: absolute; inset: 0;
            background: radial-gradient(circle at var(--mx,50%) var(--my,50%), rgba(255,255,255,0.04), transparent 60%);
            opacity: 0; transition: opacity 0.4s;
        }
        .feature-card:hover::before { opacity: 1; }
        .feature-card:hover { border-color: var(--border-light); transform: translateY(-6px); box-shadow: 0 20px 50px rgba(0,0,0,0.4); }
        .feature-icon {
            width: 52px; height: 52px; margin: 0 auto 20px;
            border: 1px solid var(--border-light); border-radius: 14px;
            display: flex; align-items: center; justify-content: center;
            transition: all 0.4s;
        }
        .feature-card:hover .feature-icon { border-color: var(--text-sec); transform: scale(1.1) rotate(4deg); box-shadow: 0 0 24px rgba(255,255,255,0.04); }
        .feature-icon svg { width: 24px; height: 24px; stroke: var(--text-sec); fill: none; }
        .feature-card h3 { font-size: 16px; font-weight: 600; margin-bottom: 10px; }
        .feature-card p { font-size: 13px; color: var(--text-muted); line-height: 1.6; }

        /* ═══════ Tech Strip ═══════ */
        .tech-strip { padding: 40px 0; border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }
        .tech-strip p { text-align: center; font-size: 11px; font-weight: 500; letter-spacing: 3px; text-transform: uppercase; color: var(--text-muted); margin-bottom: 28px; }
        .tech-logos { display: flex; justify-content: center; align-items: center; gap: 48px; flex-wrap: wrap; }
        .tech-item { display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 500; color: var(--text-sec); transition: all 0.3s; cursor: default; }
        .tech-item:hover { color: var(--text); transform: translateY(-2px); }
        .tech-item svg { width: 20px; height: 20px; fill: var(--text-sec); transition: fill 0.3s; }
        .tech-item:hover svg { fill: var(--text); }

        /* ═══════ Summary ═══════ */
        .summary-section { padding: 120px 0; border-top: 1px solid var(--border); background: var(--bg-raised); }
        .summary-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: start; }
        .summary-section h2 { font-size: clamp(28px, 3.5vw, 40px); font-weight: 800; letter-spacing: -1px; margin-bottom: 16px; }

        /* ═══════ Footer ═══════ */
        footer { padding: 60px 0 40px; border-top: 1px solid var(--border); }
        .footer-grid { display: flex; justify-content: space-between; align-items: start; gap: 40px; flex-wrap: wrap; }
        .footer-brand { max-width: 320px; }
        .footer-brand h4 { font-size: 18px; font-weight: 800; margin-bottom: 12px; }
        .footer-brand p { font-size: 13px; color: var(--text-muted); line-height: 1.6; }
        .footer-links h5 { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; color: var(--text-muted); margin-bottom: 16px; }
        .footer-links ul { list-style: none; }
        .footer-links li { margin-bottom: 10px; }
        .footer-links a { font-size: 13px; color: var(--text-sec); transition: all 0.2s; display: inline-block; }
        .footer-links a:hover { color: var(--text); transform: translateX(4px); }
        .footer-bottom { margin-top: 48px; padding-top: 24px; border-top: 1px solid var(--border); text-align: center; font-size: 12px; color: var(--text-muted); }

        /* ═══════ Animations ═══════ */
        .fade-up { opacity: 0; transform: translateY(40px); transition: opacity 0.8s cubic-bezier(.16,1,.3,1), transform 0.8s cubic-bezier(.16,1,.3,1); }
        .fade-up.visible { opacity: 1; transform: translateY(0); }
        .stagger-1 { transition-delay: 0.1s; }
        .stagger-2 { transition-delay: 0.2s; }
        .stagger-3 { transition-delay: 0.3s; }
        .stagger-4 { transition-delay: 0.4s; }

        @keyframes slide-in-left { from { opacity:0; transform:translateX(-40px); } to { opacity:1; transform:translateX(0); } }
        @keyframes slide-in-right { from { opacity:0; transform:translateX(40px); } to { opacity:1; transform:translateX(0); } }
        @keyframes row-cascade { from { opacity:0; transform:translateX(-16px); } to { opacity:1; transform:translateX(0); } }

        /* ═══════ Responsive ═══════ */
        @media (max-width: 900px) {
            .stats-row { grid-template-columns: repeat(3, 1fr); }
            .radar-grid { grid-template-columns: 1fr; }
        }
        @media (max-width: 768px) {
            .summary-grid { grid-template-columns: 1fr; gap: 40px; }
            .stats-row { grid-template-columns: repeat(2, 1fr); }
            .nav-links { display: none; }
            .hero-buttons { flex-direction: column; align-items: center; }
            .tech-logos { gap: 20px; }
            .chart-bars { height: 180px; }
        }
    </style>
</head>
<body>
    <div class="scroll-progress" id="scrollProgress"></div>

    <nav class="navbar" id="navbar">
        <div class="container">
            <a href="#" class="nav-logo">DATA-DRAIN <span>monitor</span></a>
            <ul class="nav-links">
                <li><a href="#live-stats" data-section="live-stats">Overview</a></li>
                <li><a href="#chart" data-section="chart">Usage Chart</a></li>
                <li><a href="#flagging" data-section="flagging">Radar</a></li>
                <li><a href="#merge-sort" data-section="merge-sort">Ranking</a></li>
                <li><a href="#linear-search" data-section="linear-search">Violators</a></li>
                <li><a href="#broadcasting" data-section="broadcasting">Broadcasting</a></li>
            </ul>
            <a href="#chart" class="nav-cta">View Results</a>
        </div>
    </nav>

    <!-- ═══════ HERO ═══════ -->
    <section class="hero">
        <canvas class="hero-canvas" id="heroCanvas"></canvas>
        <div class="hero-content">
            <div class="badge">ISP Usage Monitor</div>
            <h1>Identifying Power Users with Data Analytics</h1>
            <p>Empowering ISPs with merge sort ranking, linear search detection, NumPy broadcasting, and statistical &mu;+3&sigma; flagging to identify commercial operations on residential lines.</p>
            <div class="hero-buttons">
                <a href="#chart" class="btn btn-primary">View Analysis</a>
                <a href="#flagging" class="btn btn-outline">Radar Scanner</a>
            </div>
        </div>
        <div class="scroll-hint">
            <span>Scroll</span>
            <div class="mouse"></div>
        </div>
    </section>

    <!-- ═══════ 1  LIVE STATS TICKER (interactive) ═══════ -->
    <section class="live-stats" id="live-stats">
        <div class="container">
            <div class="stats-row">
                <div class="live-stat fade-up"><div class="stat-val"><span class="counter" data-target="{{ NUM_USERS }}">0</span></div><div class="stat-lbl">Users</div></div>
                <div class="live-stat fade-up stagger-1"><div class="stat-val"><span class="counter" data-target="{{ NUM_DAYS }}">0</span></div><div class="stat-lbl">Days</div></div>
                <div class="live-stat fade-up stagger-2"><div class="stat-val"><span class="counter" data-target="{{ DAILY_CAP }}">0</span><span style="font-size:16px;color:var(--text-muted)">GB</span></div><div class="stat-lbl">Daily Cap</div></div>
                <div class="live-stat fade-up stagger-3"><div class="stat-val"><span class="counter" data-target="{{ network_total }}" data-dec="0">0</span></div><div class="stat-lbl">Total GB</div></div>
                <div class="live-stat fade-up stagger-4" style="border-color:rgba(239,68,68,0.2)"><div class="stat-val" style="color:var(--danger)"><span class="counter" data-target="{{ violators|length }}">0</span></div><div class="stat-lbl">Violators</div></div>
                <div class="live-stat fade-up stagger-4" style="border-color:rgba(245,158,11,0.2)"><div class="stat-val" style="color:var(--warning)"><span class="counter" data-target="{{ power|length }}">0</span></div><div class="stat-lbl">Power Users</div></div>
            </div>
        </div>
    </section>

    <!-- ═══════ 2  interactive BAR CHART (most visual) ═══════ -->
    <section class="chart-section" id="chart">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Live Data</div>
                <h2>Monthly Usage Per User</h2>
                <p>Hover over each bar to inspect individual consumption. Red bars exceed the &mu;+3&sigma; threshold.</p>
            </div>
            <div class="chart-wrap">
                <div class="chart-title">Network Consumption (GB)</div>
                <div class="chart-subtitle">{{ NUM_USERS }} users &bull; {{ NUM_DAYS }}-day period &bull; threshold at {{ threshold }} GB</div>
                <div class="chart-canvas-wrap">
                    <canvas id="chartCanvas" height="380"></canvas>
                    <div class="chart-tooltip" id="chartTooltip">
                        <div class="tt-uid"></div>
                        <div class="tt-val"></div>
                        <div class="tt-flag"></div>
                    </div>
                </div>
                <div class="chart-legend">
                    <div class="chart-legend-item"><div class="chart-legend-dot normal"></div> Normal user</div>
                    <div class="chart-legend-item"><div class="chart-legend-dot flagged"></div> Flagged user</div>
                    <div class="chart-legend-item"><div class="chart-legend-dot threshold"></div> &mu;+3&sigma; threshold</div>
                </div>
            </div>
        </div>
    </section>

    <!-- ═══════ 3  RADAR FLAGGING (most dramatic) ═══════ -->
    <section class="flagging-section" id="flagging">
        <div class="container">
            <div class="section-header fade-up" style="text-align:center;margin-bottom:56px">
                <div class="badge">Step 5 &mdash; Data Analysis</div>
                <h2>Statistical &mu; + 3&sigma; Flagging</h2>
                <p style="margin:0 auto">In a normal distribution, 99.7% of data falls within &mu; &pm; 3&sigma;. Users above this threshold are extreme outliers.</p>
            </div>
            <div class="radar-grid fade-up">
                <div class="radar-box">
                    <div class="radar-wrap">
                        <div class="radar-ring"></div>
                        <div class="radar-ring"></div>
                        <div class="radar-ring"></div>
                        <div class="radar-ring"></div>
                        <div class="radar-trail"></div>
                        <div class="radar-sweep"></div>
                        <div class="radar-center"></div>
                        {% for user in power %}
                        <div class="radar-blip" style="top:{{ range(20,60)|random }}%;left:{{ range(20,75)|random }}%;animation-delay:{{ loop.index * 0.4 }}s"></div>
                        {% endfor %}
                    </div>
                    <div class="radar-status">Flagged Users</div>
                    <div class="radar-count"><span class="counter" data-target="{{ power|length }}">0</span></div>
                </div>
                <div>
                    <div class="metric-row" style="margin-top:0">
                        <div class="metric"><div class="metric-label">&mu; (Mean)</div><div class="metric-value"><span class="counter" data-target="{{ mu }}" data-dec="2">0</span> <span style="font-size:14px;color:var(--text-muted)">GB</span></div></div>
                        <div class="metric"><div class="metric-label">&sigma; (Std Dev)</div><div class="metric-value"><span class="counter" data-target="{{ sigma }}" data-dec="2">0</span> <span style="font-size:14px;color:var(--text-muted)">GB</span></div></div>
                    </div>
                    <div class="metric-row">
                        <div class="metric"><div class="metric-label">Threshold (&mu;+3&sigma;)</div><div class="metric-value" style="color:var(--danger)"><span class="counter" data-target="{{ threshold }}" data-dec="2">0</span> <span style="font-size:14px">GB</span></div></div>
                        <div class="metric"><div class="metric-label">Total Flagged</div><div class="metric-value" style="color:var(--warning)"><span class="counter" data-target="{{ power|length }}">0</span></div></div>
                    </div>
                    {% if power %}
                    <h3 style="font-size:15px;margin:24px 0 12px">Flagged Power Users</h3>
                    {% for user in power %}
                    <div class="alert alert-danger"><strong>ALERT: {{ user.uid }}</strong><span style="color:var(--text-sec);margin-left:8px">&mdash; {{ user.total }} GB total (above {{ threshold }} GB threshold)</span></div>
                    {% endfor %}
                    {% else %}
                    <div class="alert alert-success" style="margin-top:24px"><strong>No power users</strong><span style="color:var(--text-sec);margin-left:8px">&mdash; No users exceed the &mu;+3&sigma; threshold.</span></div>
                    {% endif %}
                </div>
            </div>
        </div>
    </section>

    <!-- ═══════ 4  MERGE SORT RANKING ═══════ -->
    <section class="section" id="merge-sort">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Step 2 &mdash; Sorting</div>
                <h2>Merge Sort Ranking</h2>
                <p>Users ranked by total monthly consumption using our custom Merge Sort &mdash; O(n log n) time complexity.</p>
            </div>
            <div class="card" style="overflow-x:auto">
                <table>
                    <thead><tr><th>Rank</th><th>User ID</th><th>Total Usage (GB)</th><th>Status</th></tr></thead>
                    <tbody id="sortTable">
                        {% for uid, total in sorted_users %}
                        <tr>
                            <td class="rank-cell">#{{ loop.index }}</td>
                            <td style="font-weight:600">{{ uid }}</td>
                            <td>{{ total }}</td>
                            <td>{% if total > threshold %}<span class="tag tag-danger"><span class="tag-dot"></span>Power User</span>{% elif total > 1000 %}<span class="tag tag-warning"><span class="tag-dot"></span>High Usage</span>{% else %}<span class="tag tag-success"><span class="tag-dot"></span>Normal</span>{% endif %}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <!-- ═══════ 5  LINEAR SEARCH ALERTS ═══════ -->
    <section class="section" id="linear-search">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Step 3 &mdash; Searching</div>
                <h2>Linear Search &mdash; Cap Violators</h2>
                <p>Sequential scan finds users who exceeded the {{ DAILY_CAP }} GB daily cap more than 5 times.</p>
            </div>
            {% if violators %}
                {% for uid, count in violators %}
                <div class="alert alert-danger"><strong>WARNING: {{ uid }}</strong><span style="color:var(--text-sec);margin-left:8px">&mdash; exceeded cap <strong style="color:var(--danger)">{{ count }} times</strong> out of {{ NUM_DAYS }} days</span></div>
                {% endfor %}
            {% else %}
                <div class="alert alert-success"><strong>All Clear</strong><span style="color:var(--text-sec);margin-left:8px">&mdash; No users exceeded their cap more than 5 times.</span></div>
            {% endif %}
            <div class="card-dark" style="margin-top:24px">
                <h4 style="font-size:13px;color:var(--text-muted);margin-bottom:12px">How Linear Search Works</h4>
                <div class="code-block"><span class="line-num">1</span>flagged = []
<span class="line-num">2</span>for user_id in users:            <span style="color:#3f3f46"># scan every user</span>
<span class="line-num">3</span>    count = 0
<span class="line-num">4</span>    for day_usage in users[user_id]:  <span style="color:#3f3f46"># check every day</span>
<span class="line-num">5</span>        if day_usage > daily_cap:
<span class="line-num">6</span>            count += 1
<span class="line-num">7</span>    if count > 5:
<span class="line-num">8</span>        flagged.append(user_id)   <span style="color:#3f3f46"># found a violator</span></div>
            </div>
        </div>
    </section>

    <!-- ═══════ 6  ALL USERS TABLE ═══════ -->
    <section class="section" id="all-users">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Full Report</div>
                <h2>All Users &mdash; Monthly Totals</h2>
                <p>Every user compared against the &mu;+3&sigma; threshold.</p>
            </div>
            <div class="card" style="overflow-x:auto">
                <table>
                    <thead><tr><th>User ID</th><th>Total Monthly (GB)</th><th>vs Threshold</th><th>Status</th></tr></thead>
                    <tbody>
                        {% for user in all_totals %}
                        <tr>
                            <td style="font-weight:600">{{ user.uid }}</td>
                            <td>{{ user.total }}</td>
                            <td style="color:{% if user.flagged %}var(--danger){% else %}var(--text-muted){% endif %}">{% if user.flagged %}+{{ (user.total - threshold)|round(2) }} GB over{% else %}{{ (threshold - user.total)|round(2) }} GB under{% endif %}</td>
                            <td>{% if user.flagged %}<span class="tag tag-danger"><span class="tag-dot"></span>FLAGGED</span>{% else %}<span class="tag tag-success"><span class="tag-dot"></span>Normal</span>{% endif %}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <!-- ═══════ 7  BROADCASTING (less exciting) ═══════ -->
    <section class="section" id="broadcasting">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Step 4 &mdash; NumPy</div>
                <h2>NumPy Broadcasting &mdash; Percent of Cap</h2>
                <p>Broadcasting lets NumPy divide a (Users &times; Days) matrix by a scalar cap value across all cells at once.</p>
            </div>
            <div class="card-dark" style="margin-bottom:24px">
                <div class="code-block"><span class="line-num">1</span>usage_array.shape    = {{ shape }}    <span style="color:#3f3f46"># (Users, Days)</span>
<span class="line-num">2</span>percent_of_cap       = (usage_array / DAILY_CAP) * 100
<span class="line-num">3</span>result.shape         = {{ shape }}    <span style="color:#3f3f46"># same shape - broadcast!</span></div>
            </div>
            <div class="card" style="overflow-x:auto">
                <table>
                    <thead><tr><th>User ID</th><th>Avg % of Cap</th><th>Max % of Cap</th><th>Status</th></tr></thead>
                    <tbody>
                        {% for item in broadcast %}
                        <tr>
                            <td style="font-weight:600">{{ item.uid }}</td>
                            <td>{{ item.avg }}%</td>
                            <td>{{ item.max }}%</td>
                            <td>{% if item.avg > 100 %}<span class="tag tag-danger"><span class="tag-dot"></span>Over Cap</span>{% elif item.avg > 70 %}<span class="tag tag-warning"><span class="tag-dot"></span>Near Cap</span>{% else %}<span class="tag tag-success"><span class="tag-dot"></span>Within Cap</span>{% endif %}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <!-- ═══════ 8  DICTIONARY (most static → bottom) ═══════ -->
    <section class="section" id="dictionary">
        <div class="container fade-up">
            <div class="section-header">
                <div class="badge">Step 1 &mdash; Python Fundamental</div>
                <h2>Dictionary Data Structure</h2>
                <p>All user data is stored in a Python dictionary: <code>{User_ID: [list of daily usage in GB]}</code></p>
            </div>
            <div class="card">
                <h3 style="font-size:14px;color:var(--text-muted);margin-bottom:12px">Sample Dictionary Entry</h3>
                <div class="code-block"><span class="line-num">1</span>users["{{ sample_uid }}"] = {{ sample }}...  <span style="color:#3f3f46"># (first 5 of {{ NUM_DAYS }} days)</span></div>
                <p style="margin-top:16px;font-size:13px;color:var(--text-muted)">Each user ID maps to a list of {{ NUM_DAYS }} daily usage values (in GB). This gives us O(1) lookup for any user's data.</p>
            </div>
        </div>
    </section>

    <!-- ═══════ 9  FEATURE CARDS ═══════ -->
    <section class="features" id="features">
        <div class="container">
            <div class="section-header fade-up" style="text-align:center;margin-bottom:48px">
                <div class="badge">Algorithms Used</div>
                <h2>How It Works</h2>
            </div>
            <div class="grid-3">
                <div class="feature-card fade-up" id="fc1">
                    <div class="feature-icon"><svg viewBox="0 0 24 24" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18M3 12h12M3 18h6"/></svg></div>
                    <h3>Merge Sort Ranking</h3>
                    <p>O(n log n) divide-and-conquer algorithm ranks all users by total monthly data consumption efficiently.</p>
                </div>
                <div class="feature-card fade-up stagger-1" id="fc2">
                    <div class="feature-icon"><svg viewBox="0 0 24 24" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg></div>
                    <h3>Linear Search Detection</h3>
                    <p>Sequential scan through every user and every day to identify those who exceeded their daily data cap more than 5 times.</p>
                </div>
                <div class="feature-card fade-up stagger-2" id="fc3">
                    <div class="feature-icon"><svg viewBox="0 0 24 24" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M18 20V10M12 20V4M6 20v-6"/></svg></div>
                    <h3>Statistical &mu;+3&sigma; Flagging</h3>
                    <p>Threshold analysis detects extreme outliers using the three-sigma rule for anomaly detection.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- ═══════ TECH STRIP ═══════ -->
    <section class="tech-strip">
        <div class="container">
            <p>Powered by</p>
            <div class="tech-logos">
                <div class="tech-item"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2a10 10 0 0 1 0 20 10 10 0 0 1 0-20z" fill="none" stroke="currentColor" stroke-width="1.5"/></svg> Python</div>
                <div class="tech-item"><svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16" fill="none" stroke="currentColor" stroke-width="1.5"/></svg> NumPy</div>
                <div class="tech-item"><svg viewBox="0 0 24 24"><path d="M12 3v18M3 12h18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg> Dictionary</div>
                <div class="tech-item"><svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h12M3 18h6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg> Merge Sort</div>
                <div class="tech-item"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M16 16l4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg> Linear Search</div>
            </div>
        </div>
    </section>

    <!-- ═══════ SUMMARY ═══════ -->
    <section class="summary-section">
        <div class="container">
            <div class="summary-grid fade-up">
                <div>
                    <div class="badge">Analysis Complete</div>
                    <h2>Revolutionizing network traffic management.</h2>
                    <p style="color:var(--text-sec);font-size:15px;line-height:1.7;margin-bottom:28px">This system demonstrates how ISPs can use data structures, sorting algorithms, and statistical analysis to enforce Fair Usage Policies and detect commercial operations running on residential lines.</p>
                    <a href="#chart" class="btn btn-primary" style="margin-right:12px">View Chart</a>
                    <a href="#flagging" class="btn btn-outline">Radar</a>
                </div>
                <div>
                    <div class="card" style="margin-bottom:16px"><h4 style="font-size:14px;margin-bottom:4px">Network Traffic Analysis</h4><p style="font-size:13px;color:var(--text-muted)">Sorting and ranking identifies the Top-N bandwidth consumers in real-time.</p></div>
                    <div class="card" style="margin-bottom:16px"><h4 style="font-size:14px;margin-bottom:4px">Fair Usage Policy Enforcement</h4><p style="font-size:13px;color:var(--text-muted)">Linear search detects users repeatedly violating their daily data cap.</p></div>
                    <div class="card"><h4 style="font-size:14px;margin-bottom:4px">Statistical Outlier Detection</h4><p style="font-size:13px;color:var(--text-muted)">The &mu;+3&sigma; method flags extreme usage without manual thresholds.</p></div>
                </div>
            </div>
        </div>
    </section>

    <!-- ═══════ FOOTER ═══════ -->
    <footer>
        <div class="container">
            <div class="footer-grid">
                <div class="footer-brand"><h4>DATA-DRAIN</h4><p>ISP Power User Detection System. Built with Python, NumPy, and custom sorting &amp; searching algorithms for network traffic management.</p></div>
                <div class="footer-links"><h5>Algorithms</h5><ul><li><a href="#merge-sort">Merge Sort</a></li><li><a href="#linear-search">Linear Search</a></li><li><a href="#broadcasting">Broadcasting</a></li><li><a href="#flagging">&mu;+3&sigma; Flagging</a></li></ul></div>
                <div class="footer-links"><h5>Concepts</h5><ul><li><a href="#dictionary">Dictionary</a></li><li><a href="#features">Algorithms</a></li><li><a href="#chart">Usage Chart</a></li><li><a href="#">FUP</a></li></ul></div>
            </div>
            <div class="footer-bottom">Data-Drain ISP Usage Monitor &bull; PLDP Mini Project &bull; 2026</div>
        </div>
    </footer>

    <script>
    // ─── Chart Data ───
    const CHART_DATA = {{ chart_data|safe }};
    const THRESHOLD = {{ threshold }};

    // ─── Scroll Progress & Navbar ───
    window.addEventListener('scroll', () => {
        const h = document.documentElement;
        const pct = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
        document.getElementById('scrollProgress').style.width = pct + '%';
        document.getElementById('navbar').classList.toggle('scrolled', window.scrollY > 60);
    });

    // ─── Intersection Observer (fade-ups) ───
    const fadeObs = new IntersectionObserver(entries => {
        entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
    }, { threshold: 0.08 });
    document.querySelectorAll('.fade-up').forEach(el => fadeObs.observe(el));

    // ─── Active Nav Link ───
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-links a');
    window.addEventListener('scroll', () => {
        let cur = '';
        sections.forEach(s => { if (window.scrollY >= s.offsetTop - 200) cur = s.id; });
        navLinks.forEach(a => a.classList.toggle('active', a.dataset.section === cur));
    });

    // ─── Animated Counters ───
    const ctrObs = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (!entry.isIntersecting || entry.target.dataset.done) return;
            entry.target.dataset.done = '1';
            const el = entry.target;
            const target = parseFloat(el.dataset.target);
            const dec = parseInt(el.dataset.dec || '0');
            const dur = 1600, start = performance.now();
            (function tick(now) {
                const p = Math.min((now - start) / dur, 1);
                const ease = 1 - Math.pow(1 - p, 4);
                el.textContent = (target * ease).toFixed(dec);
                if (p < 1) requestAnimationFrame(tick);
                else el.textContent = target.toFixed(dec);
            })(start);
        });
    }, { threshold: 0.3 });
    document.querySelectorAll('.counter').forEach(el => ctrObs.observe(el));

    // ─── Interactive Canvas Bar Chart ───
    (function buildChart() {
        const canvas = document.getElementById('chartCanvas');
        const ctx = canvas.getContext('2d');
        const tooltip = document.getElementById('chartTooltip');
        const wrap = canvas.parentElement;
        const dpr = window.devicePixelRatio || 1;

        function resizeCanvas() {
            const rect = wrap.getBoundingClientRect();
            canvas.width = rect.width * dpr;
            canvas.height = 380 * dpr;
            canvas.style.height = '380px';
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }
        resizeCanvas();
        window.addEventListener('resize', () => { resizeCanvas(); drawChart(animProgress); });

        const W = () => canvas.width / dpr;
        const H = () => 380;
        const PAD = { top: 30, right: 20, bottom: 50, left: 60 };
        const maxVal = Math.max(...CHART_DATA.map(d => d.total)) * 1.12;
        let hoverIdx = -1;
        let animProgress = 0;
        let animDone = false;

        function drawChart(progress) {
            const w = W(), h = H();
            ctx.clearRect(0, 0, w, h);
            const plotW = w - PAD.left - PAD.right;
            const plotH = h - PAD.top - PAD.bottom;
            const barW = (plotW / CHART_DATA.length) * 0.65;
            const gap = plotW / CHART_DATA.length;

            // Y-axis grid lines
            ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
            ctx.font = '11px Inter, sans-serif';
            const steps = 5;
            for (let i = 0; i <= steps; i++) {
                const val = (maxVal / steps) * i;
                const y = PAD.top + plotH - (plotH * (val / maxVal));
                ctx.strokeStyle = 'rgba(255,255,255,0.04)';
                ctx.lineWidth = 1;
                ctx.beginPath(); ctx.moveTo(PAD.left, y); ctx.lineTo(w - PAD.right, y); ctx.stroke();
                ctx.fillStyle = '#71717a'; ctx.fillText(Math.round(val) + '', PAD.left - 10, y);
            }

            // Threshold line
            const threshY = PAD.top + plotH - (plotH * (THRESHOLD / maxVal));
            ctx.setLineDash([6, 4]);
            ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(PAD.left, threshY); ctx.lineTo(w - PAD.right, threshY); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = '#ef4444'; ctx.font = 'bold 10px Inter, sans-serif';
            ctx.textAlign = 'left';
            ctx.fillText('\u03BC+3\u03C3 = ' + THRESHOLD.toFixed(0) + ' GB', w - PAD.right - 130, threshY - 8);

            // Bars
            CHART_DATA.forEach((d, i) => {
                const x = PAD.left + (i * gap) + (gap - barW) / 2;
                const barH = (d.total / maxVal) * plotH * Math.min(progress, 1);
                const y = PAD.top + plotH - barH;
                const isFlagged = d.total > THRESHOLD;
                const isHover = (i === hoverIdx);

                // Bar shadow on hover
                if (isHover) {
                    ctx.shadowColor = isFlagged ? 'rgba(239,68,68,0.4)' : 'rgba(255,255,255,0.15)';
                    ctx.shadowBlur = 20; ctx.shadowOffsetY = 4;
                }

                // Bar gradient
                const grad = ctx.createLinearGradient(x, y, x, PAD.top + plotH);
                if (isFlagged) {
                    grad.addColorStop(0, isHover ? '#f87171' : '#ef4444');
                    grad.addColorStop(1, isHover ? '#b91c1c' : '#7f1d1d');
                } else {
                    grad.addColorStop(0, isHover ? '#52525b' : '#3f3f46');
                    grad.addColorStop(1, isHover ? '#3f3f46' : '#27272a');
                }
                ctx.fillStyle = grad;

                // Rounded rect
                const r = 4;
                ctx.beginPath();
                ctx.moveTo(x + r, y); ctx.lineTo(x + barW - r, y);
                ctx.quadraticCurveTo(x + barW, y, x + barW, y + r);
                ctx.lineTo(x + barW, PAD.top + plotH); ctx.lineTo(x, PAD.top + plotH);
                ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y);
                ctx.fill();
                ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;

                // Hover glow line at top
                if (isHover && progress >= 1) {
                    ctx.fillStyle = isFlagged ? 'rgba(239,68,68,0.7)' : 'rgba(255,255,255,0.3)';
                    ctx.fillRect(x, y, barW, 2);
                }

                // X labels
                ctx.fillStyle = isHover ? '#fafafa' : '#71717a';
                ctx.font = (isHover ? 'bold ' : '') + '10px Inter, sans-serif';
                ctx.textAlign = 'center'; ctx.textBaseline = 'top';
                ctx.fillText(d.uid.replace('USR-', ''), x + barW / 2, PAD.top + plotH + 8);

                // Value on top when hovered
                if (isHover && progress >= 1) {
                    ctx.fillStyle = '#fafafa'; ctx.font = 'bold 12px Inter, sans-serif';
                    ctx.textBaseline = 'bottom';
                    ctx.fillText(d.total.toFixed(0) + ' GB', x + barW / 2, y - 6);
                }
            });
        }

        // Hover detection
        canvas.addEventListener('mousemove', function(e) {
            const rect = canvas.getBoundingClientRect();
            const mx = e.clientX - rect.left;
            const my = e.clientY - rect.top;
            const w = W();
            const plotW = w - PAD.left - PAD.right;
            const gap = plotW / CHART_DATA.length;
            const barW = gap * 0.65;
            let found = -1;

            CHART_DATA.forEach((d, i) => {
                const x = PAD.left + (i * gap) + (gap - barW) / 2;
                const barH = (d.total / maxVal) * (H() - PAD.top - PAD.bottom);
                const y = PAD.top + (H() - PAD.top - PAD.bottom) - barH;
                if (mx >= x && mx <= x + barW && my >= y && my <= PAD.top + H() - PAD.top - PAD.bottom) {
                    found = i;
                }
            });
            hoverIdx = found;
            canvas.style.cursor = found >= 0 ? 'pointer' : 'crosshair';
            drawChart(animProgress);

            // Tooltip
            if (found >= 0) {
                const d = CHART_DATA[found];
                tooltip.querySelector('.tt-uid').textContent = d.uid;
                tooltip.querySelector('.tt-val').textContent = d.total.toFixed(2) + ' GB consumed';
                tooltip.querySelector('.tt-flag').textContent = d.total > THRESHOLD ? '⚠ POWER USER — FLAGGED' : '✓ Within normal range';
                tooltip.querySelector('.tt-flag').style.color = d.total > THRESHOLD ? '#ef4444' : '#22c55e';
                tooltip.classList.add('show');
                const gap2 = plotW / CHART_DATA.length;
                const bw2 = gap2 * 0.65;
                let tx = PAD.left + (found * gap2) + (gap2 - bw2) / 2 + bw2 / 2 - 70;
                tx = Math.max(5, Math.min(tx, rect.width - 170));
                const barH2 = (d.total / maxVal) * (H() - PAD.top - PAD.bottom);
                const ty = PAD.top + (H() - PAD.top - PAD.bottom) - barH2 - 75;
                tooltip.style.left = tx + 'px'; tooltip.style.top = Math.max(5, ty) + 'px';
            } else {
                tooltip.classList.remove('show');
            }
        });
        canvas.addEventListener('mouseleave', () => {
            hoverIdx = -1; tooltip.classList.remove('show'); drawChart(animProgress);
        });

        // Animate on scroll
        const chartObs = new IntersectionObserver(entries => {
            entries.forEach(e => {
                if (!e.isIntersecting || animDone) return;
                animDone = true;
                const dur = 1200, start = performance.now();
                (function tick(now) {
                    animProgress = Math.min((now - start) / dur, 1);
                    animProgress = 1 - Math.pow(1 - animProgress, 3); // ease-out cubic
                    drawChart(animProgress);
                    if (animProgress < 1) requestAnimationFrame(tick);
                    else { animProgress = 1; drawChart(1); }
                })(start);
                chartObs.unobserve(e.target);
            });
        }, { threshold: 0.05 });
        chartObs.observe(canvas);
        drawChart(0);
    })();

    // ─── Table Row Cascade on Scroll ───
    const tableObs = new IntersectionObserver(entries => {
        entries.forEach(e => {
            if (!e.isIntersecting) return;
            const rows = e.target.querySelectorAll('tbody tr');
            rows.forEach((row, i) => {
                row.style.animation = `row-cascade 0.4s ${i * 0.03}s cubic-bezier(.16,1,.3,1) both`;
            });
            tableObs.unobserve(e.target);
        });
    }, { threshold: 0.1 });
    document.querySelectorAll('table').forEach(t => tableObs.observe(t));

    // ─── Hero Canvas Particles ───
    (function() {
        const canvas = document.getElementById('heroCanvas');
        const ctx = canvas.getContext('2d');
        let W, H, particles = [], mouse = { x: -1000, y: -1000 };
        function resize() { W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; }
        resize(); window.addEventListener('resize', resize);

        for (let i = 0; i < 60; i++) {
            particles.push({
                x: Math.random() * W, y: Math.random() * H,
                vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4,
                r: Math.random() * 1.5 + 0.5
            });
        }
        document.querySelector('.hero').addEventListener('mousemove', e => { mouse.x = e.clientX; mouse.y = e.clientY; });
        document.querySelector('.hero').addEventListener('mouseleave', () => { mouse.x = -1000; mouse.y = -1000; });

        function draw() {
            ctx.clearRect(0, 0, W, H);
            particles.forEach(p => {
                p.x += p.vx; p.y += p.vy;
                if (p.x < 0) p.x = W; if (p.x > W) p.x = 0;
                if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
                // mouse repel
                const dx = p.x - mouse.x, dy = p.y - mouse.y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < 120) { p.x += dx * 0.02; p.y += dy * 0.02; }
                ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
                ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fill();
            });
            // draw connections
            for (let i = 0; i < particles.length; i++) {
                for (let j = i + 1; j < particles.length; j++) {
                    const dx = particles[i].x - particles[j].x;
                    const dy = particles[i].y - particles[j].y;
                    const d = Math.sqrt(dx * dx + dy * dy);
                    if (d < 100) {
                        ctx.beginPath();
                        ctx.moveTo(particles[i].x, particles[i].y);
                        ctx.lineTo(particles[j].x, particles[j].y);
                        ctx.strokeStyle = `rgba(255,255,255,${0.04 * (1 - d / 100)})`;
                        ctx.stroke();
                    }
                }
            }
            requestAnimationFrame(draw);
        }
        draw();
    })();

    // ─── Feature Card Mouse Glow ───
    document.querySelectorAll('.feature-card, .live-stat').forEach(card => {
        card.addEventListener('mousemove', e => {
            const r = card.getBoundingClientRect();
            card.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100) + '%');
            card.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100) + '%');
        });
    });

    // ─── Metric Card Tilt ───
    document.querySelectorAll('.metric').forEach(m => {
        m.addEventListener('mousemove', e => {
            const r = m.getBoundingClientRect();
            const x = (e.clientX - r.left) / r.width - 0.5;
            const y = (e.clientY - r.top) / r.height - 0.5;
            m.style.transform = `translateY(-4px) perspective(600px) rotateX(${-y*8}deg) rotateY(${x*8}deg)`;
        });
        m.addEventListener('mouseleave', () => { m.style.transform = ''; });
    });
    </script>
</body>
</html>"""

if __name__ == '__main__':
    app.run(debug=True, port=5000)
