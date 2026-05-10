#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
事件驱动投资分析 — 数据构建脚本模板
用法：复制此模板 → 填入实际数据 → 运行生成 JSON
"""

import json, os, copy

# ============================================================
# 配置区：替换为实际数据
# ============================================================

# 最新价格（从 financial-data-query API 获取）
NEW_PRICES = {
    # 格式: "完整代码": 收盘价
    # 美股 "SYMBOL.O"/"SYMBOL.N": 价格
    # 港股 "XXXXX.HK" (5位): 价格
    # A股深市 "XXXXXX.SZ": 价格
    # A股沪市 "XXXXXX.SH": 价格
    # A股北交所 "XXXXXX.BJ": 价格
}

# 涨跌幅（%）
NEW_CHG = {
    # "完整代码": 涨跌幅百分比
}

# 首次入选价格（用于入选以来表现追踪）
ENTRY_PRICES = {
    # "完整代码": 首次入选时的收盘价
}

# 首次入选日期
ENTRY_DATES = {
    # "完整代码": "YYYY年MM月"
}

# 数据输出路径
OUTPUT_JSON = "event_analysis_data.json"


# ============================================================
# 目标价构建函数
# ============================================================

def make_targets(q1_price, targets_data):
    """
    构建 6 期目标价结构

    targets_data: [("期数名称", 目标价, "测算逻辑"), ...]
    标准 6 期: Q1实际价, Q2目标, Q3目标, Q4目标, H1下一年目标, H2下一年目标
    """
    return [
        {"period": period, "price": target, "methodology": method}
        for period, target, method in targets_data
    ]


# ============================================================
# 标的数据更新函数
# ============================================================

def update_stock(stock, new_price, targets, new_chg_pct=None):
    """
    更新单只标的的价格和目标价

    参数:
        stock: 标的字典（会被原地修改）
        new_price: 最新收盘价
        targets: make_targets() 返回的列表
        new_chg_pct: 涨跌幅（可选）
    """
    stock["current_price"] = new_price
    stock["price_date"] = "YYYY-MM-DD"  # 替换为实际日期
    if new_chg_pct is not None:
        stock["price_change_pct"] = new_chg_pct
    stock["quarterly_targets"] = targets

    # 计算入选以来涨跌幅
    sym_full = stock.get("full_symbol", stock.get("symbol", ""))
    entry_price = ENTRY_PRICES.get(sym_full)
    if entry_price and entry_price > 0:
        stock["entry_price"] = entry_price
        stock["entry_return_pct"] = round((new_price / entry_price - 1) * 100, 1)


# ============================================================
# 数据加载与主流程
# ============================================================

def main():
    """
    主流程：
    1. 加载基础数据 JSON（含标的列表和元数据）
    2. 遍历更新每只标的的价格和目标价
    3. 后处理：确保所有标的都有最新价格（捕捉硬编码标的）
    4. 写入 JSON → 验证 → 完成
    """

    # --- 步骤1: 加载数据 ---
    # 如果已有基础 JSON，从文件加载；否则构建 D 字典
    # with open("base_data.json", "r") as f:
    #     D = json.load(f)

    D = {
        "meta": {
            "title": "事件名称 | 投资分析报告",
            "version": "v1.0",
            "price_date": "YYYY-MM-DD",
            "event": "事件描述",
            "framework": "估值框架说明",
        },
        "markets": {
            "US": {"preferred": [], "secondary": []},
            "HK": {"preferred": [], "secondary": []},
            "CN": {"preferred": [], "secondary": []},
        }
    }

    # --- 步骤2: 逐只更新 ---
    # 遍历所有市场和层级
    for mkt, tiers in D["markets"].items():
        for tier_key, stocks in tiers.items():
            if isinstance(stocks, list):
                for stock in stocks:
                    full_sym = stock.get("full_symbol", "")
                    new_price = NEW_PRICES.get(full_sym)
                    new_chg = NEW_CHG.get(full_sym)

                    if new_price:
                        targets = stock.get("quarterly_targets", [])

                        # 如果已有目标价，只更新 Q1 实际价
                        if targets:
                            targets[0]["price"] = new_price

                        update_stock(stock, new_price, targets, new_chg)

    # --- 步骤3: 后处理 — 统一兜底 ---
    # ！！！CRITICAL：必须在 json.dump 之前执行 ！！！
    for mkt, tiers in D["markets"].items():
        for tier_key, stocks in tiers.items():
            if isinstance(stocks, list):
                for stock in stocks:
                    full_sym = stock.get("full_symbol", "")
                    if full_sym in NEW_PRICES:
                        stock["current_price"] = NEW_PRICES[full_sym]
                    if full_sym in NEW_CHG:
                        stock["price_change_pct"] = NEW_CHG[full_sym]
                    if full_sym in ENTRY_PRICES and ENTRY_PRICES[full_sym] > 0:
                        stock["entry_price"] = ENTRY_PRICES[full_sym]
                        stock["entry_return_pct"] = round(
                            (stock["current_price"] / ENTRY_PRICES[full_sym] - 1) * 100, 1
                        )

    # --- 步骤4: 写入 JSON ---
    os.makedirs(os.path.dirname(OUTPUT_JSON) if os.path.dirname(OUTPUT_JSON) else ".", exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=2)

    # --- 步骤5: 验证 ---
    with open(OUTPUT_JSON, "r", encoding="utf-8") as f:
        verify = json.load(f)

    stock_count = 0
    entry_count = 0
    for mkt, tiers in verify["markets"].items():
        for tier_key, stocks in tiers.items():
            if isinstance(stocks, list):
                for s in stocks:
                    stock_count += 1
                    price = s.get("current_price", 0)
                    entry = s.get("entry_return_pct")
                    if entry is not None:
                        entry_count += 1
                    if price == 0:
                        print(f"⚠️  {s.get('full_symbol','?')}: current_price=0")

    print(f"✅ JSON 写入验证通过: {stock_count} 只标的, {entry_count} 只有入选以来数据")
    print(f"📁 输出: {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
