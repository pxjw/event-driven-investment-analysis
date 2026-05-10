#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
事件驱动投资分析 — HTML 报告生成模板
用法：复制此模板 → 适配 D 数据结构 → 运行生成 HTML
"""

import json, os

# ============================================================
# 配置
# ============================================================
DATA_JSON = "event_analysis_data.json"
OUTPUT_HTML = "event_analysis_report.html"


# ============================================================
# 辅助函数
# ============================================================

def entry_return_badge(stock):
    """入选以来涨跌幅徽章"""
    er = stock.get("entry_return_pct")
    ep = stock.get("entry_price")
    if er is None or ep is None:
        return ""
    color = "#22c55e" if er >= 0 else "#ef4444"
    arrow = "▲" if er >= 0 else "▼"
    sign = "+" if er >= 0 else ""
    return (
        f'<span class="entry-badge" '
        f'style="background:{color}15;color:{color};border:1px solid {color}40">'
        f'{arrow} {sign}{er:.1f}% 入选以来</span>'
    )


def price_color(change_pct):
    """根据涨跌返回颜色"""
    if change_pct is None:
        return "#e5e7eb"
    return "#22c55e" if change_pct >= 0 else "#ef4444"


def build_entry_tracker(D):
    """构建入选以来表现追踪面板"""
    all_stocks = []
    for mkt, tiers in D["markets"].items():
        for tier_key, stocks in tiers.items():
            if isinstance(stocks, list):
                for s in stocks:
                    if s.get("entry_return_pct") is not None and s.get("entry_price") is not None:
                        all_stocks.append((mkt, s))

    if not all_stocks:
        return ""

    returns = [s["entry_return_pct"] for _, s in all_stocks]
    avg_ret = sum(returns) / len(returns)
    winners = sum(1 for r in returns if r >= 0)
    win_rate = winners / len(returns) * 100

    sorted_stocks = sorted(all_stocks, key=lambda x: x[1]["entry_return_pct"], reverse=True)
    top5 = sorted_stocks[:5]
    bottom5 = sorted_stocks[-5:]

    # 按市场统计
    market_stats = {}
    for mkt, s in all_stocks:
        if mkt not in market_stats:
            market_stats[mkt] = []
        market_stats[mkt].append(s["entry_return_pct"])

    html = """
    <div class="entry-tracker">
        <div class="entry-tracker-title">📊 入选以来表现追踪</div>
        <div class="entry-stats-bar">
            <div class="entry-stat">
                <div class="entry-stat-value" style="color:{avg_color}">{avg_sign}{avg_ret:.1f}%</div>
                <div class="entry-stat-label">平均回报</div>
            </div>
            <div class="entry-stat">
                <div class="entry-stat-value">{winners}/{len(returns)}</div>
                <div class="entry-stat-label">胜率 ({win_rate:.1f}%)</div>
            </div>
        </div>
    """.format(
        avg_sign="+" if avg_ret >= 0 else "",
        avg_ret=avg_ret,
        avg_color="#22c55e" if avg_ret >= 0 else "#ef4444",
        winners=winners,
        win_rate=win_rate,
    )

    # 最佳/最差
    html += '<div class="et-columns">'
    html += '<div><b>🏆 涨幅前五</b>'
    for mkt, s in top5:
        html += f'<div class="et-row"><span>{s.get("name_cn","?")}</span><span style="color:#22c55e">+{s["entry_return_pct"]:.1f}%</span></div>'
    html += '</div><div><b>📉 跌幅前五</b>'
    for mkt, s in bottom5:
        html += f'<div class="et-row"><span>{s.get("name_cn","?")}</span><span style="color:#ef4444">{s["entry_return_pct"]:.1f}%</span></div>'
    html += '</div></div>'

    # 按市场
    html += '<div><b>🌍 按市场分层</b>'
    mkt_names = {"US": "美股", "HK": "港股", "CN": "A股"}
    for mkt_code in ["US", "HK", "CN"]:
        if mkt_code in market_stats:
            vals = market_stats[mkt_code]
            mkt_avg = sum(vals) / len(vals)
            mkt_win = sum(1 for v in vals if v >= 0) / len(vals) * 100
            html += f'<div class="et-mkt-row"><span>{mkt_names.get(mkt_code, mkt_code)}</span><span>{len(vals)}只</span><span>{mkt_avg:+.1f}%</span><span>胜率{mkt_win:.0f}%</span></div>'
    html += '</div></div>'

    return html


def stock_card(stock, market, tier):
    """单只标的卡片"""
    price = stock.get("current_price", "-")
    chg = stock.get("price_change_pct")
    name_cn = stock.get("name_cn", stock.get("name", "?"))
    full_sym = stock.get("full_symbol", stock.get("symbol", "?"))
    sector = stock.get("sector", "-")
    chain = stock.get("chain_position", "-")
    mcap = stock.get("market_cap", "-")
    relevance = stock.get("relevance_score", "-")
    gap = stock.get("expectation_gap", "-")
    elasticity = stock.get("elasticity", "-")
    driver = stock.get("driver_type", "")

    chg_str = f"{chg:+.2f}%" if chg is not None else "-"
    chg_color = price_color(chg)

    html = f"""
    <div class="stock-card">
        <div class="card-header">
            <span class="stock-name">{name_cn}</span>
            <span class="stock-symbol">{full_sym}</span>
            <span class="stock-tier tier-{tier}">{tier}</span>
            {entry_return_badge(stock)}
        </div>
        <div class="card-price-row">
            <span class="current-price">{price}</span>
            <span class="price-change" style="color:{chg_color}">{chg_str}</span>
        </div>
        <div class="card-meta">
            <div class="meta-item"><span class="meta-label">赛道</span><span class="meta-value">{sector}</span></div>
            <div class="meta-item"><span class="meta-label">产业链</span><span class="meta-value">{chain}</span></div>
            <div class="meta-item"><span class="meta-label">市值</span><span class="meta-value">{mcap}</span></div>
            <div class="meta-item"><span class="meta-label">关联度</span><span class="meta-value">{relevance}/10</span></div>
            <div class="meta-item"><span class="meta-label">预期差</span><span class="meta-value">{gap}</span></div>
            <div class="meta-item"><span class="meta-label">弹性</span><span class="meta-value">{elasticity}</span></div>
        </div>
        <div class="card-targets">
    """

    # 目标价
    targets = stock.get("quarterly_targets", [])
    for t in targets:
        period = t.get("period", "?")
        tprice = t.get("price", "-")
        method = t.get("methodology", "")
        html += f'<div class="target-row"><span class="target-period">{period}</span><span class="target-price">{tprice}</span><span class="target-method">{method}</span></div>'

    html += """
        </div>
    </div>
    """
    return html


def build_tiered_section(market_data, market_key):
    """构建某个市场的分层展示"""
    market_names = {"US": "🇺🇸 美股", "HK": "🇭🇰 港股", "CN": "🇨🇳 A股"}
    title = market_names.get(market_key, market_key)

    html = f'<div class="market-section"><h2 class="market-title">{title}</h2>'

    for tier_key in ["preferred", "secondary"]:
        stocks = market_data.get(tier_key, [])
        if not isinstance(stocks, list) or len(stocks) == 0:
            continue
        tier_label = "⭐ 首选" if tier_key == "preferred" else "🔹 次选"
        html += f'<h3 class="tier-title">{tier_label}</h3><div class="cards-grid">'
        for s in stocks:
            html += stock_card(s, market_key, tier_key)
        html += '</div>'

    html += '</div>'
    return html


# ============================================================
# CSS 样式
# ============================================================

CSS = """
:root {
    --bg: #0d1117;
    --card-bg: #161b22;
    --border: #30363d;
    --text: #c9d1d9;
    --text-secondary: #8b949e;
    --green: #22c55e;
    --red: #ef4444;
    --accent: #58a6ff;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6; padding: 24px;
}
.report-header {
    text-align: center; padding: 48px 0 32px;
    border-bottom: 1px solid var(--border); margin-bottom: 32px;
}
.report-header h1 { font-size: 28px; margin-bottom: 8px; }
.report-header .meta { color: var(--text-secondary); font-size: 14px; }

/* Entry Tracker */
.entry-tracker {
    background: var(--card-bg); border: 1px solid var(--border);
    border-radius: 12px; padding: 24px; margin-bottom: 32px;
}
.entry-tracker-title { font-size: 18px; font-weight: 700; margin-bottom: 16px; }
.entry-stats-bar { display: flex; gap: 32px; margin-bottom: 20px; }
.entry-stat-value { font-size: 28px; font-weight: 700; }
.entry-stat-label { font-size: 12px; color: var(--text-secondary); margin-top: 4px; }
.et-columns { display: flex; gap: 48px; margin-bottom: 20px; }
.et-columns > div { flex: 1; }
.et-columns b { display: block; margin-bottom: 8px; }
.et-row, .et-mkt-row {
    display: flex; justify-content: space-between;
    padding: 4px 0; font-size: 14px;
}
.et-mkt-row { border-top: 1px solid var(--border); padding: 8px 0; }

/* Stock Cards */
.market-section { margin-bottom: 40px; }
.market-title { font-size: 22px; margin-bottom: 16px; padding-bottom: 8px; border-bottom: 1px solid var(--border); }
.tier-title { font-size: 16px; color: var(--text-secondary); margin: 16px 0 12px; }
.cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }
.stock-card {
    background: var(--card-bg); border: 1px solid var(--border);
    border-radius: 8px; padding: 16px;
}
.card-header { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }
.stock-name { font-size: 16px; font-weight: 600; }
.stock-symbol { font-size: 12px; color: var(--text-secondary); font-family: monospace; }
.stock-tier { font-size: 11px; padding: 2px 8px; border-radius: 4px; }
.tier-preferred { background: #58a6ff20; color: #58a6ff; }
.tier-secondary { background: #8b949e20; color: #8b949e; }
.card-price-row { display: flex; align-items: baseline; gap: 12px; margin-bottom: 12px; }
.current-price { font-size: 24px; font-weight: 700; }
.price-change { font-size: 14px; }
.card-meta { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-bottom: 12px; font-size: 13px; }
.meta-item { display: flex; flex-direction: column; }
.meta-label { color: var(--text-secondary); font-size: 11px; }
.card-targets { border-top: 1px solid var(--border); padding-top: 12px; }
.target-row {
    display: flex; align-items: baseline; gap: 8px;
    padding: 4px 0; font-size: 13px;
}
.target-period { color: var(--accent); min-width: 60px; font-weight: 600; }
.target-price { font-family: monospace; min-width: 60px; }
.target-method { color: var(--text-secondary); flex: 1; font-size: 12px; }

.entry-badge {
    font-size: 11px; padding: 2px 8px; border-radius: 12px;
    font-weight: 600; white-space: nowrap;
}
"""


# ============================================================
# 主流程
# ============================================================

def main():
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        D = json.load(f)

    meta = D.get("meta", {})
    title = meta.get("title", "事件驱动投资分析报告")
    version = meta.get("version", "v1.0")
    price_date = meta.get("price_date", "YYYY-MM-DD")
    framework = meta.get("framework", "")

    # 构建 HTML
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
<div class="report-header">
    <h1>{title}</h1>
    <div class="meta">版本 {version} | 数据日期 {price_date} | {framework}</div>
</div>
{build_entry_tracker(D)}
"""

    # 各市场
    markets = D.get("markets", {})
    for mkt_key in ["US", "HK", "CN"]:
        if mkt_key in markets:
            html += build_tiered_section(markets[mkt_key], mkt_key)

    html += """
</body>
</html>
"""

    os.makedirs(os.path.dirname(OUTPUT_HTML) if os.path.dirname(OUTPUT_HTML) else ".", exist_ok=True)
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    # 验证
    size_kb = os.path.getsize(OUTPUT_HTML) / 1024
    print(f"✅ HTML 生成完成: {OUTPUT_HTML} ({size_kb:.1f} KB)")
    print(f"   标题: {title}")
    print(f"   版本: {version}")
    print(f"   含入选以来追踪: {'entry-tracker' in html}")


if __name__ == "__main__":
    main()
