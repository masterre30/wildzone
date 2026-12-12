import base64
import io
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="WildZon(e) — Аналитика маркетплейсов",
    layout="wide",
    initial_sidebar_state="expanded",
)

EMBEDDED_LOGO_URI = ""


def get_logo_uri() -> str:
    base_dir = Path(__file__).resolve().parent
    for rel in ("logo.jpg", "assets/logo.jpg", "assets/logo.png", "logo.png"):
        p = base_dir / rel
        if p.is_file():
            mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"
    return EMBEDDED_LOGO_URI


def inject_styles(dark_mode: bool) -> None:
    if dark_mode:
        palette = {
            "bg": "#0D1117",
            "sidebar": "#131822",
            "card": "#181F2C",
            "border": "#283244",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "wb": "#9333EA",
            "ozon": "#2563EB",
            "ok": "#10B981",
            "warn": "#F59E0B",
            "bad": "#EF4444",
            "pill_bg": "#112820",
            "pill_text": "#34D399",
            "pill_border": "#1B4D3E",
            "tag_bg": "#281D3B",
            "tag_text": "#E9D5FF",
            "primary_bg": "#7E22CE",
            "primary_hover": "#6B21A8",
        }
    else:
        palette = {
            "bg": "#F4F6F9",
            "sidebar": "#FFFFFF",
            "card": "#FFFFFF",
            "border": "#E2E8F0",
            "text": "#0F172A",
            "muted": "#64748B",
            "wb": "#7E22CE",
            "ozon": "#005BFF",
            "ok": "#059669",
            "warn": "#D97706",
            "bad": "#DC2626",
            "pill_bg": "#ECFDF5",
            "pill_text": "#065F46",
            "pill_border": "#A7F3D0",
            "tag_bg": "#F3E8FF",
            "tag_text": "#581C87",
            "primary_bg": "#7E22CE",
            "primary_hover": "#6B21A8",
        }

    css = """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

      html, body, .stApp {
        background-color: __BG__ !important;
        color: __TEXT__ !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
      }

      /* Убираем верхнюю полосу Streamlit и лишний служебный хром */
      header[data-testid="stHeader"],
      [data-testid="stToolbar"],
      [data-testid="stDecoration"],
      [data-testid="stStatusWidget"],
      .stDeployButton,
      #MainMenu,
      footer {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
      }

      .block-container {
        padding-top: 1.15rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 1.8rem !important;
        padding-right: 1.8rem !important;
        max-width: 1440px !important;
      }

      /* Сайдбар */
      section[data-testid="stSidebar"] {
        background-color: __SIDEBAR__ !important;
        border-right: 1px solid __BORDER__ !important;
        min-width: 265px !important;
        max-width: 295px !important;
      }
      section[data-testid="stSidebar"] .block-container {
        padding-top: 1.15rem !important;
        padding-left: 1.05rem !important;
        padding-right: 1.05rem !important;
      }
      section[data-testid="stSidebar"] label p,
      section[data-testid="stSidebar"] .stMarkdown p {
        color: __TEXT__ !important;
        font-size: 12.5px !important;
      }
      section[data-testid="stSidebar"] h4 {
        font-size: 11px !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
        color: __MUTED__ !important;
        margin: 0.35rem 0 0.45rem 0 !important;
      }

      span[data-baseweb="tag"] {
        background-color: __TAG_BG__ !important;
        color: __TAG_TEXT__ !important;
        border: 1px solid rgba(126, 34, 206, 0.2) !important;
        border-radius: 6px !important;
        font-size: 11.5px !important;
        font-weight: 600 !important;
        transition: transform 0.14s ease, background-color 0.14s ease !important;
      }
      span[data-baseweb="tag"]:hover {
        transform: translateY(-1px) !important;
      }
      span[data-baseweb="tag"] span {
        color: __TAG_TEXT__ !important;
      }

      /* Шапка в стиле макета */
      .wz-header {
        background: __CARD__;
        border: 1px solid __BORDER__;
        border-radius: 10px;
        padding: 14px 20px;
        margin-bottom: 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
      }
      .wz-header-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
      }
      .wz-header-brand {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
      }
      .wz-logo-frame {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 4px 12px;
        display: inline-flex;
        align-items: center;
      }
      .wz-logo-frame img {
        height: 46px;
        width: auto;
        display: block;
        object-fit: contain;
      }
      .wz-logo-text-fallback {
        font-size: 22px;
        font-weight: 700;
        color: __WB__;
      }
      .wz-logo-text-fallback span {
        color: __OZON__;
      }
      .wz-vdiv {
        width: 1px;
        height: 36px;
        background: __BORDER__;
      }
      .wz-main-title {
        font-size: 18px;
        font-weight: 700;
        color: __TEXT__;
        margin: 0;
        letter-spacing: -0.015em;
      }
      .wz-seller-box {
        text-align: right;
      }
      .wz-seller-name {
        font-size: 13.5px;
        font-weight: 700;
        color: __TEXT__;
      }
      .wz-seller-mp {
        font-size: 11.5px;
        color: __MUTED__;
        margin-top: 1px;
      }

      .wz-header-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin-top: 12px;
        padding-top: 11px;
        border-top: 1px solid __BORDER__;
      }
      .wz-period-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        font-weight: 600;
        color: __TEXT__;
        background: __BG__;
        border: 1px solid __BORDER__;
        border-radius: 7px;
        padding: 5px 11px;
      }
      .wz-etl-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        font-weight: 600;
        background: __PILL_BG__;
        color: __PILL_TEXT__;
        border: 1px solid __PILL_BORDER__;
        border-radius: 7px;
        padding: 5px 12px;
      }

      /* Карточки метрик с лёгкой анимацией при наведении */
      .wz-card {
        background: __CARD__;
        border: 1px solid __BORDER__;
        border-radius: 10px;
        padding: 15px 16px;
        height: 100%;
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
      }
      .wz-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.06);
      }
      .wz-card-wb { border-top: 3px solid __WB__; }
      .wz-card-ozon { border-top: 3px solid __OZON__; }
      .wz-card-ok { border-top: 3px solid __OK__; }
      .wz-card-warn { border-top: 3px solid __WARN__; }
      .wz-card-bad { border-top: 3px solid __BAD__; }

      .wz-card-title {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: __MUTED__;
        margin-bottom: 6px;
      }
      .wz-card-num {
        font-size: 22px;
        font-weight: 700;
        color: __TEXT__;
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
      }
      .wz-card-desc {
        font-size: 12px;
        color: __MUTED__;
        margin-top: 6px;
      }

      .wz-sec {
        font-size: 15px;
        font-weight: 700;
        color: __TEXT__;
        margin: 22px 0 8px 0;
      }

      /* Вкладки и плавная анимация кнопок */
      .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 1px solid __BORDER__;
        margin-bottom: 8px;
      }
      .stTabs [data-baseweb="tab"] {
        font-size: 12.5px !important;
        font-weight: 600 !important;
        color: __MUTED__ !important;
        padding: 8px 14px !important;
        border-radius: 7px 7px 0 0 !important;
        transition: background-color 0.16s ease, color 0.16s ease, transform 0.14s ease !important;
      }
      .stTabs [data-baseweb="tab"]:hover {
        color: __TEXT__ !important;
        background-color: rgba(126, 34, 206, 0.06) !important;
      }
      .stTabs [aria-selected="true"] {
        color: __TEXT__ !important;
      }

      .stButton > button,
      .stDownloadButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        border: 1px solid __BORDER__ !important;
        background: __CARD__ !important;
        color: __TEXT__ !important;
        transition: transform 0.16s cubic-bezier(0.22, 1, 0.36, 1),
                    box-shadow 0.18s ease,
                    background-color 0.18s ease,
                    border-color 0.18s ease !important;
      }
      .stButton > button:hover,
      .stDownloadButton > button:hover {
        transform: translateY(-1.5px) !important;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08) !important;
        border-color: __PRIMARY_BG__ !important;
      }
      .stButton > button:active,
      .stDownloadButton > button:active {
        transform: translateY(0px) scale(0.985) !important;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06) !important;
      }

      .stDownloadButton > button[kind="primary"],
      .stButton > button[kind="primary"] {
        background: __PRIMARY_BG__ !important;
        color: #FFFFFF !important;
        border: none !important;
      }
      .stDownloadButton > button[kind="primary"]:hover,
      .stButton > button[kind="primary"]:hover {
        background: __PRIMARY_HOVER__ !important;
        box-shadow: 0 6px 16px rgba(126, 34, 206, 0.28) !important;
      }
      .stDownloadButton > button[kind="primary"]:active,
      .stButton > button[kind="primary"]:active {
        transform: translateY(0px) scale(0.985) !important;
      }

      div[data-testid="stDataFrame"] {
        background: __CARD__ !important;
        border: 1px solid __BORDER__ !important;
        border-radius: 10px !important;
        overflow: hidden !important;
      }
    </style>
    """

    for key, val in palette.items():
        css = css.replace("__" + key.upper() + "__", val)
    st.markdown(css, unsafe_allow_html=True)


def find_file(keyword: str, suffix: str) -> Optional[Path]:
    base_dir = Path(__file__).resolve().parent
    search_dirs = [
        base_dir,
        base_dir / "data",
        base_dir / "task",
        base_dir / "wildzone-streamlit-repo" / "data",
        base_dir / "frontend" / "src" / "data",
    ]
    for folder in search_dirs:
        if not folder.exists():
            continue
        for file_path in folder.iterdir():
            if file_path.is_file() and file_path.suffix.lower() == suffix and keyword.lower() in file_path.name.lower():
                return file_path
    return None


def run_etl(wb_df_raw: pd.DataFrame, oz_df_raw: pd.DataFrame, catalog: Dict) -> Tuple[pd.DataFrame, Dict]:
    products = catalog.get("products", [])
    prod_df = pd.DataFrame(products)
    wb_map = prod_df.set_index("wb_id")[["sku", "title", "category", "cost_price", "base_price"]].to_dict("index")
    oz_map = prod_df.set_index("ozon_id")[["sku", "title", "category", "cost_price", "base_price"]].to_dict("index")

    wb = wb_df_raw.copy()
    wb.columns = [c.strip().lstrip("\ufeff") for c in wb.columns]
    raw_wb_art = wb["Артикул_WB"].astype(str)
    clean_wb_art = raw_wb_art.str.strip()
    trimmed_spaces = int((raw_wb_art != clean_wb_art).sum())

    wb["article"] = clean_wb_art
    wb["sku"] = wb["article"].map(lambda x: wb_map[x]["sku"] if x in wb_map else None)
    wb["title"] = wb["article"].map(lambda x: wb_map[x]["title"] if x in wb_map else None).fillna(wb["Наименование"])
    wb["category"] = wb["article"].map(lambda x: wb_map[x]["category"] if x in wb_map else "Без категории")
    wb["cost_price"] = wb["article"].map(lambda x: float(wb_map[x]["cost_price"]) if x in wb_map else 0.0)
    wb["date"] = pd.to_datetime(wb["Дата"].astype(str).str.strip(), format="%d.%m.%Y")
    wb["marketplace"] = "Wildberries"

    wb["seller_price"] = pd.to_numeric(wb["Цена_со_скидкой_руб"], errors="coerce").fillna(0.0)
    wb["competitor_price"] = pd.to_numeric(wb["Цена_конкурента_руб"], errors="coerce").fillna(0.0)
    wb["orders"] = pd.to_numeric(wb["Заказано_шт"], errors="coerce").fillna(0).astype(int)
    wb["buyouts"] = pd.to_numeric(wb["Выкуплено_шт"], errors="coerce").fillna(0).astype(int)
    wb["returns"] = pd.to_numeric(wb["Возвраты_шт"], errors="coerce").fillna(0).astype(int)
    wb["stock"] = pd.to_numeric(wb["Остаток_склад_шт"], errors="coerce").fillna(0).astype(int)
    wb["commission_pct"] = pd.to_numeric(wb["Комиссия_МП_проц"], errors="coerce").fillna(0.0)
    wb["logistics_rub"] = pd.to_numeric(wb["Логистика_итого_руб"], errors="coerce").fillna(0.0)
    wb["revenue"] = wb["buyouts"] * wb["seller_price"]
    wb["commission_rub"] = (wb["revenue"] * wb["commission_pct"] / 100.0).round(2)

    oz = oz_df_raw.copy()
    oz.columns = [c.strip().lstrip("\ufeff") for c in oz.columns]
    raw_oz_art = oz["ozon_sku"].astype(str)
    clean_oz_art = raw_oz_art.str.strip()
    trimmed_spaces += int((raw_oz_art != clean_oz_art).sum())

    oz["article"] = clean_oz_art
    oz["sku"] = oz["article"].map(lambda x: oz_map[x]["sku"] if x in oz_map else None)
    oz["title"] = oz["article"].map(lambda x: oz_map[x]["title"] if x in oz_map else None).fillna(oz["product_name"])
    oz["category"] = oz["article"].map(lambda x: oz_map[x]["category"] if x in oz_map else "Без категории")
    oz["cost_price"] = oz["article"].map(lambda x: float(oz_map[x]["cost_price"]) if x in oz_map else 0.0)
    oz["date"] = pd.to_datetime(oz["report_date"].astype(str).str.strip(), format="%Y-%m-%d")
    oz["marketplace"] = "Ozon"

    oz["seller_price"] = pd.to_numeric(oz["seller_price"], errors="coerce").fillna(0.0)
    oz["competitor_price"] = pd.to_numeric(oz["market_benchmark_price"], errors="coerce").fillna(0.0)
    oz["orders"] = pd.to_numeric(oz["orders_cnt"], errors="coerce").fillna(0).astype(int)
    oz["buyouts"] = pd.to_numeric(oz["delivered_cnt"], errors="coerce").fillna(0).astype(int)
    oz["returns"] = pd.to_numeric(oz["returned_cnt"], errors="coerce").fillna(0).astype(int)
    oz["stock"] = pd.to_numeric(oz["stock_balance"], errors="coerce").fillna(0).astype(int)
    oz["commission_rub"] = pd.to_numeric(oz["commission_rub"], errors="coerce").fillna(0.0)
    oz["logistics_rub"] = pd.to_numeric(oz["logistics_rub"], errors="coerce").fillna(0.0)
    oz["revenue"] = oz["buyouts"] * oz["seller_price"]

    cols = [
        "date", "marketplace", "sku", "article", "title", "category",
        "cost_price", "seller_price", "competitor_price",
        "orders", "buyouts", "returns", "stock",
        "revenue", "commission_rub", "logistics_rub",
    ]

    unmatched = wb[wb["sku"].isna()]["article"].unique().tolist() + oz[oz["sku"].isna()]["article"].unique().tolist()
    unified = pd.concat([wb[cols], oz[cols]], ignore_index=True)
    unified = unified.dropna(subset=["sku"]).sort_values(["marketplace", "sku", "date"]).reset_index(drop=True)

    unified["total_profit"] = np.where(
        unified["buyouts"] > 0,
        unified["revenue"] - unified["commission_rub"] - unified["logistics_rub"] - unified["buyouts"] * unified["cost_price"],
        0.0,
    )
    unified["unit_profit"] = np.where(unified["buyouts"] > 0, unified["total_profit"] / unified["buyouts"], 0.0)
    unified["buyout_rate"] = np.where(unified["orders"] > 0, (unified["buyouts"] / unified["orders"]) * 100.0, 0.0)
    unified["return_rate"] = np.where(unified["orders"] > 0, (unified["returns"] / unified["orders"]) * 100.0, 0.0)
    unified["price_index"] = np.where(unified["competitor_price"] > 0, unified["seller_price"] / unified["competitor_price"], 1.0)

    unified["avg_buyouts_7d"] = unified.groupby(["marketplace", "sku"])["buyouts"].transform(
        lambda s: s.rolling(7, min_periods=1).mean()
    )
    unified["stock_days"] = np.where(
        unified["stock"] <= 0,
        0.0,
        np.where(unified["avg_buyouts_7d"] > 0, unified["stock"] / unified["avg_buyouts_7d"], 99.0),
    )

    unified["prev_orders_7d"] = unified.groupby(["marketplace", "sku"])["orders"].transform(
        lambda s: s.shift(1).rolling(7, min_periods=3).mean()
    )
    unified["sales_drop_pct"] = np.where(
        unified["prev_orders_7d"].notna() & (unified["prev_orders_7d"] > 0),
        (1.0 - unified["orders"] / unified["prev_orders_7d"]) * 100.0,
        0.0,
    )

    total_in = len(wb_df_raw) + len(oz_df_raw)
    total_out = len(unified)
    etl_report = {
        "total_in": total_in,
        "total_out": total_out,
        "lost_rows": total_in - total_out,
        "trimmed_spaces": trimmed_spaces,
        "unmatched": unmatched,
        "ok": (total_in == total_out) and (len(unmatched) == 0),
    }
    return unified, etl_report


def detect_anomalies(df: pd.DataFrame, th: Dict[str, float]) -> pd.DataFrame:
    records: List[Dict] = []
    for r in df.itertuples(index=False):
        date_str = r.date.strftime("%Y-%m-%d")

        if r.price_index > th["price_index_max"]:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Критическая" if r.price_index >= th["price_index_max"] + 0.1 else "Предупреждение",
                "Тип": "Индекс цен",
                "Причина срабатывания": "Цена выше рыночного коридора",
                "Значение": f"{r.price_index:.2f}",
                "Порог": f"<= {th['price_index_max']:.2f}",
                "Детали": f"Наша цена {r.seller_price:,.0f} ₽ vs рынок {r.competitor_price:,.0f} ₽",
            })
        elif r.price_index < th["price_index_min"]:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Предупреждение",
                "Тип": "Индекс цен",
                "Причина срабатывания": "Цена ниже рыночного коридора",
                "Значение": f"{r.price_index:.2f}",
                "Порог": f">= {th['price_index_min']:.2f}",
                "Детали": f"Наша цена {r.seller_price:,.0f} ₽ vs рынок {r.competitor_price:,.0f} ₽",
            })

        if pd.notna(r.prev_orders_7d) and r.prev_orders_7d >= 6 and r.sales_drop_pct >= th["sales_drop_pct"]:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Критическая" if r.sales_drop_pct >= 60 else "Предупреждение",
                "Тип": "Падение заказов",
                "Причина срабатывания": "Резкое падение заказов к 7-дн. базе",
                "Значение": f"-{r.sales_drop_pct:.1f}%",
                "Порог": f"-{th['sales_drop_pct']:.0f}%",
                "Детали": f"Заказов: {r.orders} шт (среднее 7 дн: {r.prev_orders_7d:.1f} шт)",
            })

        if r.orders >= 5 and r.return_rate >= th["max_return_rate_pct"]:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Критическая" if r.return_rate >= 25 else "Предупреждение",
                "Тип": "Возвраты",
                "Причина срабатывания": "Превышен порог доли возвратов",
                "Значение": f"{r.return_rate:.1f}%",
                "Порог": f"<= {th['max_return_rate_pct']:.0f}%",
                "Детали": f"Возвратов: {r.returns} из {r.orders} заказов (выкуп {r.buyout_rate:.1f}%)",
            })

        if r.stock <= 0:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Критическая",
                "Тип": "Остатки",
                "Причина срабатывания": "Обнуление остатков (Out-of-Stock)",
                "Значение": "0 шт (0 дн)",
                "Порог": f">= {th['min_stock_days']} дн",
                "Детали": "Товар закончился на складе, продажи остановлены",
            })
        elif r.stock_days < th["min_stock_days"]:
            records.append({
                "Дата": date_str, "Площадка": r.marketplace, "SKU": r.sku, "Товар": r.title,
                "Критичность": "Критическая" if r.stock_days <= 2 else "Предупреждение",
                "Тип": "Остатки",
                "Причина срабатывания": "Низкий запас на складе",
                "Значение": f"{r.stock_days:.1f} дн",
                "Порог": f">= {th['min_stock_days']} дн",
                "Детали": f"Остаток: {r.stock} шт (выкупы 7д: {r.avg_buyouts_7d:.1f} шт/дн)",
            })

    if not records:
        return pd.DataFrame(
            columns=["Дата", "Площадка", "SKU", "Товар", "Критичность", "Тип", "Причина срабатывания", "Значение", "Порог", "Детали"]
        )

    res = pd.DataFrame(records)
    res["_sev"] = res["Критичность"].map({"Критическая": 0, "Предупреждение": 1})
    return res.sort_values(["Дата", "_sev", "SKU"], ascending=[False, True, True]).drop(columns=["_sev"]).reset_index(drop=True)


def build_sku_summary(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    latest = df.sort_values("date").groupby(["sku", "marketplace"], as_index=False).last()
    latest_map = latest.set_index(["sku", "marketplace"])[["stock", "stock_days"]]

    agg = df.groupby(["sku", "marketplace", "title", "category"], as_index=False).agg(
        Заказано=("orders", "sum"),
        Выкуплено=("buyouts", "sum"),
        Возвраты=("returns", "sum"),
        Выручка=("revenue", "sum"),
        Прибыль_итого=("total_profit", "sum"),
        Индекс_цен=("price_index", "mean"),
    )
    agg["Прибыль на выкуп, ₽"] = np.where(agg["Выкуплено"] > 0, agg["Прибыль_итого"] / agg["Выкуплено"], 0.0).round(0)
    agg["Доля выкупа, %"] = np.where(agg["Заказано"] > 0, agg["Выкуплено"] / agg["Заказано"] * 100.0, 0.0).round(1)
    agg["Возвраты, %"] = np.where(agg["Заказано"] > 0, agg["Возвраты"] / agg["Заказано"] * 100.0, 0.0).round(1)
    agg["Выручка, ₽"] = agg["Выручка"].round(0)
    agg["Индекс цен"] = agg["Индекс_цен"].round(2)

    agg = agg.set_index(["sku", "marketplace"]).join(latest_map).reset_index()
    agg["Остаток, шт"] = agg["stock"].astype(int)
    agg["Запас, дн"] = agg["stock_days"].round(1)

    return agg[[
        "sku", "marketplace", "title", "Выручка, ₽", "Прибыль на выкуп, ₽",
        "Доля выкупа, %", "Возвраты, %", "Остаток, шт", "Запас, дн", "Индекс цен"
    ]].rename(columns={"sku": "SKU", "marketplace": "Площадка", "title": "Товар"}).sort_values("Выручка, ₽", ascending=False)


def build_excel_bytes(sku_summary: pd.DataFrame, anomalies_df: pd.DataFrame, filtered_df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    daily_export = filtered_df[[
        "date", "marketplace", "sku", "article", "title",
        "seller_price", "competitor_price", "price_index",
        "orders", "buyouts", "returns", "revenue",
        "commission_rub", "logistics_rub", "cost_price",
        "unit_profit", "buyout_rate", "stock", "stock_days"
    ]].copy()
    daily_export["date"] = daily_export["date"].dt.strftime("%Y-%m-%d")
    daily_export.columns = [
        "Дата", "Площадка", "SKU", "Артикул", "Товар",
        "Цена продажи, ₽", "Цена конкурента, ₽", "Индекс цен",
        "Заказы, шт", "Выкупы, шт", "Возвраты, шт", "Выручка, ₽",
        "Комиссия, ₽", "Логистика, ₽", "Себестоимость, ₽",
        "Прибыль на выкуп, ₽", "Доля выкупа, %", "Остаток, шт", "Запас, дн"
    ]
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        sku_summary.to_excel(writer, sheet_name="Сводка по SKU", index=False)
        (anomalies_df if not anomalies_df.empty else pd.DataFrame([{"Статус": "Аномалий не обнаружено"}])).to_excel(
            writer, sheet_name="Аномалии", index=False
        )
        daily_export.to_excel(writer, sheet_name="Детализация по дням", index=False)
        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 42)
    return buffer.getvalue()


def fmt_rub(value: float) -> str:
    return f"{value:,.0f} ₽".replace(",", " ")


def render_kpi(col, label: str, value: str, sub: str, tone: str = "wb"):
    col.markdown(
        f"""
        <div class="wz-card wz-card-{tone}">
          <div class="wz-card-title">{label}</div>
          <div class="wz-card-num">{value}</div>
          <div class="wz-card-desc">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    with st.sidebar:
        dark_mode = st.toggle("Тёмная тема", value=False)
        st.markdown("---")

    inject_styles(dark_mode=dark_mode)
    logo_uri = get_logo_uri()

    wb_path = find_file("wb_sales_export", ".csv")
    oz_path = find_file("ozon_sales_export", ".csv")
    cat_path = find_file("catalog_and_thresholds", ".json")

    with st.sidebar:
        with st.expander("Загрузить свои CSV / JSON", expanded=False):
            up_wb = st.file_uploader("Wildberries CSV (;)", type=["csv"], key="up_wb")
            up_oz = st.file_uploader("Ozon CSV (,)", type=["csv"], key="up_oz")
            up_cat = st.file_uploader("Справочник SKU (JSON)", type=["json"], key="up_cat")

    if up_wb is not None:
        wb_raw = pd.read_csv(up_wb, sep=";", encoding="utf-8-sig")
    elif wb_path is not None:
        wb_raw = pd.read_csv(wb_path, sep=";", encoding="utf-8-sig")
    else:
        st.error("Не найден файл wb_sales_export.csv.")
        st.stop()

    if up_oz is not None:
        oz_raw = pd.read_csv(up_oz, sep=",", encoding="utf-8-sig")
    elif oz_path is not None:
        oz_raw = pd.read_csv(oz_path, sep=",", encoding="utf-8-sig")
    else:
        st.error("Не найден файл ozon_sales_export.csv.")
        st.stop()

    if up_cat is not None:
        catalog = json.load(up_cat)
    elif cat_path is not None:
        with open(cat_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    else:
        st.error("Не найден файл catalog_and_thresholds.json.")
        st.stop()

    df_all, etl_report = run_etl(wb_raw, oz_raw, catalog)
    default_th = catalog.get("default_thresholds", {
        "sales_drop_pct": 35.0,
        "max_return_rate_pct": 18.0,
        "price_index_min": 0.90,
        "price_index_max": 1.12,
        "min_stock_days": 7,
    })

    min_date = df_all["date"].min().date()
    max_date = df_all["date"].max().date()
    all_skus = sorted(df_all["sku"].unique().tolist())

    with st.sidebar:
        st.markdown("#### Фильтры")
        preset = st.selectbox(
            "Контрольный кейс",
            [
                "Весь каталог (общий обзор)",
                "WB SKU-105 — Ценовая война и обвал продаж",
                "WB SKU-106 — Всплеск возвратов (>30%)",
                "WB SKU-104 — Дефицит остатков (Out-of-Stock)",
                "Ozon SKU-102 — Завышенная цена (+18%)",
            ],
        )

        preset_mp, preset_skus, preset_dates = ["Wildberries", "Ozon"], all_skus, (min_date, max_date)
        if "SKU-105" in preset:
            preset_mp, preset_skus, preset_dates = ["Wildberries"], ["SKU-105"], (pd.Timestamp("2026-12-01").date(), max_date)
        elif "SKU-106" in preset:
            preset_mp, preset_skus, preset_dates = ["Wildberries"], ["SKU-106"], (pd.Timestamp("2026-11-28").date(), max_date)
        elif "SKU-104" in preset:
            preset_mp, preset_skus, preset_dates = ["Wildberries"], ["SKU-104"], (pd.Timestamp("2026-11-29").date(), max_date)
        elif "SKU-102" in preset:
            preset_mp, preset_skus, preset_dates = ["Ozon"], ["SKU-102"], (pd.Timestamp("2026-12-01").date(), max_date)

        date_range = st.date_input("Период анализа", value=preset_dates, min_value=min_date, max_value=max_date)
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_d, end_d = date_range
        else:
            start_d = end_d = date_range[0] if isinstance(date_range, tuple) else date_range

        selected_mp = st.multiselect("Площадки", options=["Wildberries", "Ozon"], default=preset_mp)
        selected_skus = st.multiselect("Товары (SKU)", options=all_skus, default=preset_skus)

        st.markdown("---")
        st.markdown("#### Пороги аномалий")
        th_sales_drop = st.slider("Падение заказов, %", 10, 80, int(default_th["sales_drop_pct"]), 5)
        th_return_rate = st.slider("Макс. доля возвратов, %", 5, 45, int(default_th["max_return_rate_pct"]), 1)
        c1, c2 = st.columns(2)
        th_pi_min = c1.number_input("Индекс мин.", 0.50, 1.00, float(default_th["price_index_min"]), 0.02)
        th_pi_max = c2.number_input("Индекс макс.", 1.00, 2.00, float(default_th["price_index_max"]), 0.02)
        th_stock_days = st.slider("Мин. запас, дней", 1, 21, int(default_th["min_stock_days"]), 1)

    thresholds = {
        "sales_drop_pct": float(th_sales_drop),
        "max_return_rate_pct": float(th_return_rate),
        "price_index_min": float(th_pi_min),
        "price_index_max": float(th_pi_max),
        "min_stock_days": int(th_stock_days),
    }

    mask = (
        (df_all["date"].dt.date >= start_d)
        & (df_all["date"].dt.date <= end_d)
        & (df_all["marketplace"].isin(selected_mp))
        & (df_all["sku"].isin(selected_skus))
    )
    df = df_all.loc[mask].copy()

    logo_html = (
        f'<div class="wz-logo-frame"><img src="{logo_uri}" alt="WildZon(e)" /></div>'
        if logo_uri
        else '<div class="wz-logo-text-fallback">Wild<span>Zon(e)</span></div>'
    )
    etl_text = (
        f"ETL: {etl_report['total_out']}/{etl_report['total_in']} строк • "
        f"пробелов: {etl_report['trimmed_spaces']} • потерь: {etl_report['lost_rows']}"
    )
    seller_name = catalog.get("seller_name", "Селлер")
    mp_label = ", ".join(selected_mp) if selected_mp else "Мультимаркетплейс"

    st.markdown(
        f"""
        <div class="wz-header">
          <div class="wz-header-top">
            <div class="wz-header-brand">
              {logo_html}
              <div class="wz-vdiv"></div>
              <h1 class="wz-main-title">Бизнес-аналитика и юнит-экономика маркетплейсов</h1>
            </div>
            <div class="wz-seller-box">
              <div class="wz-seller-name">{seller_name}</div>
              <div class="wz-seller-mp">({mp_label})</div>
            </div>
          </div>
          <div class="wz-header-meta">
            <div class="wz-period-badge">Период: {start_d.strftime("%d.%m.%Y")} — {end_d.strftime("%d.%m.%Y")}</div>
            <div class="wz-etl-badge">{etl_text}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if df.empty:
        st.warning("По выбранным фильтрам нет данных.")
        st.stop()

    sku_summary = build_sku_summary(df)
    anomalies_df = detect_anomalies(df, thresholds)
    excel_bytes = build_excel_bytes(sku_summary, anomalies_df, df)

    with st.sidebar:
        st.markdown("---")
        st.download_button(
            label="Скачать отчёт Excel (.xlsx)",
            data=excel_bytes,
            file_name=f"WildZone_report_{start_d}_{end_d}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            type="primary",
        )

    total_rev = float(df["revenue"].sum())
    total_orders = int(df["orders"].sum())
    total_buyouts = int(df["buyouts"].sum())
    total_returns = int(df["returns"].sum())
    avg_unit_profit = float(df["total_profit"].sum() / total_buyouts) if total_buyouts > 0 else 0.0
    buyout_rate = (total_buyouts / total_orders * 100.0) if total_orders > 0 else 0.0
    return_rate = (total_returns / total_orders * 100.0) if total_orders > 0 else 0.0
    avg_price_idx = float(df["price_index"].mean())
    latest_pairs = df.sort_values("date").groupby(["marketplace", "sku"], as_index=False).last()
    avg_stock_days = float(latest_pairs["stock_days"].mean()) if not latest_pairs.empty else 0.0
    oos_count = int((latest_pairs["stock"] <= 0).sum())

    k1, k2, k3, k4, k5 = st.columns(5)
    render_kpi(k1, "Выручка", fmt_rub(total_rev), f"Выкупов: {total_buyouts:,} из {total_orders:,}".replace(",", " "), "wb")
    render_kpi(k2, "Прибыль / 1 выкуп", fmt_rub(avg_unit_profit), "Чистая маржа на 1 ед.", "ok" if avg_unit_profit >= 250 else "warn")
    render_kpi(k3, "Доля выкупа", f"{buyout_rate:.1f}%", f"Возвраты: {return_rate:.1f}% ({total_returns} шт)", "bad" if return_rate >= thresholds["max_return_rate_pct"] else "wb")
    render_kpi(
        k4,
        "Запас на складе",
        f"{avg_stock_days:.1f} дн",
        f"Нулевой остаток: {oos_count} поз." if oos_count > 0 else f"Порог: >= {thresholds['min_stock_days']} дн",
        "bad" if oos_count > 0 else ("warn" if avg_stock_days < thresholds["min_stock_days"] else "ok"),
    )
    render_kpi(
        k5,
        "Индекс цен",
        f"{avg_price_idx:.2f}",
        f"Коридор: {thresholds['price_index_min']:.2f} — {thresholds['price_index_max']:.2f}",
        "bad" if (avg_price_idx > thresholds["price_index_max"] or avg_price_idx < thresholds["price_index_min"]) else "ozon",
    )

    st.markdown('<div class="wz-sec">Динамика показателей по площадкам (₽)</div>', unsafe_allow_html=True)
    daily = df.groupby("date", as_index=False).agg(
        orders=("orders", "sum"), buyouts=("buyouts", "sum"),
        returns=("returns", "sum"), stock=("stock", "sum"),
        price_index=("price_index", "mean"),
    )
    daily["buyout_rate"] = np.where(daily["orders"] > 0, daily["buyouts"] / daily["orders"] * 100.0, 0.0)
    daily["return_rate"] = np.where(daily["orders"] > 0, daily["returns"] / daily["orders"] * 100.0, 0.0)
    rev_mp = df.pivot_table(index="date", columns="marketplace", values="revenue", aggfunc="sum", fill_value=0.0).reset_index()

    chart_bg = "#181F2C" if dark_mode else "#FFFFFF"
    chart_grid = "#283244" if dark_mode else "#E2E8F0"
    chart_font = "#CBD5E1" if dark_mode else "#475569"
    wb_color = "#9333EA" if dark_mode else "#7E22CE"
    oz_color = "#2563EB" if dark_mode else "#005BFF"

    base_layout = dict(
        template="plotly_dark" if dark_mode else "plotly_white",
        height=330,
        margin=dict(l=14, r=14, t=28, b=14),
        paper_bgcolor=chart_bg,
        plot_bgcolor=chart_bg,
        font=dict(family="Inter, sans-serif", color=chart_font, size=12),
        xaxis=dict(gridcolor=chart_grid),
        yaxis=dict(gridcolor=chart_grid),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
    )

    tab_rev, tab_ord, tab_price, tab_ret, tab_stock = st.tabs([
        "Выручка", "Заказы", "Индекс цен", "Возвраты", "Остатки"
    ])

    with tab_rev:
        fig = go.Figure()
        if "Wildberries" in rev_mp.columns:
            fig.add_trace(go.Scatter(x=rev_mp["date"], y=rev_mp["Wildberries"], name="Wildberries", mode="lines+markers", line=dict(color=wb_color, width=2.2)))
        if "Ozon" in rev_mp.columns:
            fig.add_trace(go.Scatter(x=rev_mp["date"], y=rev_mp["Ozon"], name="Ozon", mode="lines+markers", line=dict(color=oz_color, width=2.2)))
        fig.update_layout(**base_layout, yaxis_title="Выручка, ₽")
        st.plotly_chart(fig, use_container_width=True)

    with tab_ord:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=daily["date"], y=daily["orders"], name="Заказано", marker_color=wb_color))
        fig.add_trace(go.Bar(x=daily["date"], y=daily["buyouts"], name="Выкуплено", marker_color=oz_color))
        fig.add_trace(go.Bar(x=daily["date"], y=daily["returns"], name="Возвраты", marker_color="#EF4444"))
        fig.update_layout(**base_layout, barmode="group", yaxis_title="Штук")
        st.plotly_chart(fig, use_container_width=True)

    with tab_price:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["price_index"], name="Индекс цен", mode="lines+markers", line=dict(color=oz_color, width=2.2)))
        fig.add_hline(y=thresholds["price_index_max"], line_dash="dash", line_color="#EF4444", annotation_text=f"Макс {thresholds['price_index_max']:.2f}")
        fig.add_hline(y=thresholds["price_index_min"], line_dash="dash", line_color="#F59E0B", annotation_text=f"Мин {thresholds['price_index_min']:.2f}")
        fig.update_layout(**base_layout, yaxis_title="Индекс цен")
        st.plotly_chart(fig, use_container_width=True)

    with tab_ret:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["buyout_rate"], name="Доля выкупа, %", mode="lines+markers", line=dict(color="#10B981", width=2.2)))
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["return_rate"], name="Доля возвратов, %", mode="lines+markers", line=dict(color="#EF4444", width=2.2)))
        fig.add_hline(y=thresholds["max_return_rate_pct"], line_dash="dash", line_color="#EF4444", annotation_text=f"Порог {thresholds['max_return_rate_pct']:.0f}%")
        fig.update_layout(**base_layout, yaxis_title="Проценты, %")
        st.plotly_chart(fig, use_container_width=True)

    with tab_stock:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["stock"], name="Остаток, шт", fill="tozeroy", line=dict(color=oz_color, width=2.2), fillcolor="rgba(37,99,235,0.12)"))
        fig.update_layout(**base_layout, yaxis_title="Остаток, шт")
        st.plotly_chart(fig, use_container_width=True)

    crit_cnt = int((anomalies_df["Критичность"] == "Критическая").sum()) if not anomalies_df.empty else 0
    st.markdown(
        f'<div class="wz-sec">Журнал аномалий — найдено {len(anomalies_df)} (критических: {crit_cnt})</div>',
        unsafe_allow_html=True,
    )
    f1, f2 = st.columns([2, 2])
    anom_type = f1.selectbox("Тип аномалии", ["Все типы", "Индекс цен", "Падение заказов", "Возвраты", "Остатки"])
    anom_sev = f2.radio("Критичность", ["Все", "Критическая", "Предупреждение"], horizontal=True)

    view_anom = anomalies_df.copy()
    if anom_type != "Все типы":
        view_anom = view_anom[view_anom["Тип"] == anom_type]
    if anom_sev != "Все":
        view_anom = view_anom[view_anom["Критичность"] == anom_sev]

    if view_anom.empty:
        st.info("По заданным условиям и порогам аномалий не обнаружено.")
    else:
        st.dataframe(
            view_anom[["Дата", "Площадка", "SKU", "Критичность", "Причина срабатывания", "Значение", "Порог", "Детали"]],
            use_container_width=True,
            hide_index=True,
            height=300,
        )

    st.markdown('<div class="wz-sec">Сводка юнит-экономики по SKU</div>', unsafe_allow_html=True)
    st.dataframe(
        sku_summary,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Выручка, ₽": st.column_config.NumberColumn(format="%.0f ₽"),
            "Прибыль на выкуп, ₽": st.column_config.NumberColumn(format="%.0f ₽"),
            "Доля выкупа, %": st.column_config.NumberColumn(format="%.1f %%"),
            "Возвраты, %": st.column_config.NumberColumn(format="%.1f %%"),
            "Запас, дн": st.column_config.NumberColumn(format="%.1f дн"),
            "Индекс цен": st.column_config.NumberColumn(format="%.2f"),
        },
    )


if __name__ == "__main__":
    main()
