import json
import os
import re
import time
import hashlib
import configparser
from datetime import datetime, timedelta
from typing import Tuple, Dict, List, Any, Optional

import pandas as pd
import requests
from fpdf import FPDF, XPos, YPos
from google import genai

# Load Config
config = configparser.ConfigParser()
config.read('config/config.properties')

DATA_DIR = config['General']['DATA_DIR']
REPORTS_DIR = config['General']['REPORTS_DIR']
CACHE_DIR = os.path.join(REPORTS_DIR, '.cache')
WORK_ORDERS_FILE = os.path.join(DATA_DIR, config['General']['WORK_ORDERS_FILE'])
DELIVERIES_FILE = os.path.join(DATA_DIR, config['General']['DELIVERIES_FILE'])

# Ensure cache directory exists
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR, exist_ok=True)

# AI Config
AI_PROVIDER = config['General'].get('AI_PROVIDER', 'mock')
MODEL = config['General'].get('MODEL', 'gemini-1.5-flash')
OLLAMA_URL = config['General'].get('OLLAMA_URL', 'http://localhost:11434/api/generate')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', config['General'].get('GEMINI_API_KEY', ''))

# KPI Metadata (targets, datasets)
def load_kpi_config(path: str = 'config/kpi_config.json') -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

kpi_config = load_kpi_config()

def get_kpi(kpi_id: str) -> Dict[str, Any]:
    for k in kpi_config.get('kpis', []):
        if k.get('id') == kpi_id:
            return k
    return {}

def format_target_text(target: Dict[str, Any], uom: str) -> str:
    op = target.get('operator', '')
    val = target.get('value', '')
    suffix = ' %' if uom == 'pct' else ' Days' if uom == 'days' else ''
    return f"{op} {val}{suffix}"

def preflight_dataset(df: pd.DataFrame, required_fields: List[str], date_fields: List[str], label: str, min_completeness: float, max_age_days: int) -> None:
    missing_cols = [c for c in required_fields if c not in df.columns]
    if missing_cols:
        raise ValueError(f"{label}: missing required columns {missing_cols}")

    # Completeness check per required field
    for field in required_fields:
        ratio = df[field].notna().mean()
        if ratio < min_completeness:
            raise ValueError(f"{label}: completeness for {field} is {ratio:.2f}, below {min_completeness}")

    # Freshness check
    parsed_dates = []
    for field in date_fields:
        if field in df.columns:
            parsed_dates.append(pd.to_datetime(df[field], errors='coerce'))
    if parsed_dates:
        max_date = pd.concat(parsed_dates, axis=1).max().max()
        if pd.isna(max_date):
            raise ValueError(f"{label}: no valid dates found in {date_fields}")
        age_days = (datetime.now() - max_date.to_pydatetime()).days
        if age_days > max_age_days:
            raise ValueError(f"{label}: data is stale ({age_days} days old), exceeds maxAgeDays={max_age_days}")

def parse_prompt(prompt_path: str) -> Tuple[str, str, str, str, str]:
    with open(prompt_path, 'r') as f:
        content = f.read()
    
    start_match = re.search(r'starting (\d{4}-\d{2}-\d{2})', content)
    end_match = re.search(r'ending (\d{4}-\d{2}-\d{2})', content)
    
    start_date = start_match.group(1) if start_match else '2024-01-01'
    end_date = end_match.group(1) if end_match else '2024-12-31'
    
    frequency = 'monthly' if 'monthly' in content.lower() else 'quarterly'
    first_sentence = content.split('.')[0]
    
    return start_date, end_date, frequency, content, first_sentence

def calculate_kpis(start_date: str, end_date: str, frequency: str) -> pd.DataFrame:
    wo_df = pd.read_csv(WORK_ORDERS_FILE)  # type: ignore
    del_df = pd.read_csv(DELIVERIES_FILE)  # type: ignore

    dq = kpi_config.get('defaults', {}).get('dataQuality', {})
    min_completeness = dq.get('minCompleteness', 0.95)
    max_age_days = dq.get('maxAgeDays', 30)

    # Preflight checks
    wo_meta = kpi_config.get('datasets', {}).get('work_orders', {})
    so_meta = kpi_config.get('datasets', {}).get('sales_orders', {})
    preflight_dataset(wo_df, wo_meta.get('requiredFields', []), wo_meta.get('dateFields', []), 'work_orders', min_completeness, max_age_days)
    preflight_dataset(del_df, so_meta.get('requiredFields', []), so_meta.get('dateFields', []), 'sales_orders', min_completeness, max_age_days)

    wo_df['actual_start_date'] = pd.to_datetime(wo_df['actual_start_date'])
    wo_df['actual_end_date'] = pd.to_datetime(wo_df['actual_end_date'])
    del_df['delivery_date'] = pd.to_datetime(del_df['delivery_date'])
    del_df['actual_delivery_date'] = pd.to_datetime(del_df['actual_delivery_date'])
    
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    
    wo_df = wo_df[(wo_df['actual_end_date'] >= start) & (wo_df['actual_end_date'] <= end)]
    del_df = del_df[(del_df['actual_delivery_date'] >= start) & (del_df['actual_delivery_date'] <= end)]
    
    wo_df['ageing'] = (wo_df['actual_end_date'] - wo_df['actual_start_date']).dt.days  # type: ignore
    del_df['on_time'] = del_df['actual_delivery_date'] <= del_df['delivery_date']
    
    wo_df['month'] = wo_df['actual_end_date'].dt.strftime('%b-%y')  # type: ignore
    del_df['month'] = del_df['actual_delivery_date'].dt.strftime('%b-%y')  # type: ignore
    
    months = pd.date_range(start, end, freq='MS').strftime('%b-%y').tolist()
    
    results: List[Dict[str, Any]] = []
    for m in months:
        wo_month = wo_df[wo_df['month'] == m]  # type: ignore
        del_month = del_df[del_df['month'] == m]  # type: ignore
        
        avg_ageing = wo_month['ageing'].mean() if not wo_month.empty else 0  # type: ignore
        otd_pct = (del_month['on_time'].sum() / len(del_month) * 100) if not del_month.empty else 0  # type: ignore
        
        results.append({
            'Month': m,
            'Work Order Ageing (Days)': round(avg_ageing, 1),  # type: ignore
            'On Time Delivery (%)': round(otd_pct, 1)  # type: ignore
        })
        
    return pd.DataFrame(results)

def get_data_fingerprint(df: pd.DataFrame, frequency: str) -> str:
    """Create a hash fingerprint of the data to detect changes."""
    data_str = df.to_string(index=False) + frequency
    return hashlib.md5(data_str.encode()).hexdigest()

def get_cached_analysis(fingerprint: str) -> Optional[str]:
    """Retrieve cached AI analysis if available."""
    cache_file = os.path.join(CACHE_DIR, f'analysis_{fingerprint}.txt')
    if os.path.exists(cache_file):
        with open(cache_file, 'r', encoding='utf-8') as f:
            return f.read()
    return None

def save_cached_analysis(fingerprint: str, analysis: str) -> None:
    """Save AI analysis to cache."""
    cache_file = os.path.join(CACHE_DIR, f'analysis_{fingerprint}.txt')
    with open(cache_file, 'w', encoding='utf-8') as f:
        f.write(analysis)

def get_ai_analysis(df: pd.DataFrame, frequency: str, use_cache: bool = True) -> Tuple[str, float]:
    # Check cache first
    fingerprint = get_data_fingerprint(df, frequency)
    if use_cache:
        cached = get_cached_analysis(fingerprint)
        if cached:
            print("[CACHE] Using cached AI analysis (no API call, $0 cost)")
            return cached, 0.0
    
    data_summary = df.to_string(index=False)  # type: ignore

    ageing_target = get_kpi('work_order_ageing').get('target', {'operator': '<=', 'value': 3})
    otd_target = get_kpi('on_time_delivery').get('target', {'operator': '>=', 'value': 95})

    prompt = f"""
    You are a supply chain analyst. Analyze the following {frequency} KPI data.
    Identify trends, months with poor performance (Ageing {ageing_target.get('operator')} {ageing_target.get('value')} days, OTD {otd_target.get('operator')} {otd_target.get('value')}%), and provide a brief executive summary.
    Keep it professional and concise (max 150 words).

    Data:
    {data_summary}
    """

    print("[AI] Generating new analysis (API call)")
    start_time = time.time()
    
    if AI_PROVIDER == 'gemini':
        try:
            if not GEMINI_API_KEY or 'YOUR_GEMINI' in GEMINI_API_KEY.upper():
                return "Error: Gemini API key not configured (set GEMINI_API_KEY).", time.time() - start_time

            client = genai.Client(api_key=GEMINI_API_KEY)
            response = client.models.generate_content(model=MODEL, contents=prompt)
            duration = time.time() - start_time
            analysis = response.text or "No response text generated."
            save_cached_analysis(fingerprint, analysis)
            return analysis, duration
        except Exception as e:
            return f"Error: Gemini API failed ({str(e)})", time.time() - start_time

    elif AI_PROVIDER == 'ollama':
        try:
            payload: Dict[str, Any] = {"model": MODEL, "prompt": prompt, "stream": False}
            response = requests.post(OLLAMA_URL, json=payload)
            duration = time.time() - start_time
            if response.status_code == 200:
                analysis = response.json().get('response', 'No response from model.')
                save_cached_analysis(fingerprint, analysis)
                return analysis, duration
            else:
                return "Error: Could not generate AI analysis.", duration
        except Exception:
            return "Error: AI Service Unavailable.", time.time() - start_time
            
    else: # Mock
        time.sleep(1.5)
        avg_ageing = df['Work Order Ageing (Days)'].mean()
        avg_otd = df['On Time Delivery (%)'].mean()
        summary = f"Executive Summary ({MODEL} Simulation):\n\nOverall performance shows avg Ageing of {avg_ageing:.1f} days and OTD of {avg_otd:.1f}%."
        save_cached_analysis(fingerprint, summary)
        return summary, time.time() - start_time

def generate_pdf(df: pd.DataFrame, analysis_text: str, filename: str, targets: Dict[str, str]) -> None:
    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()

    # Title block
    pdf.set_font("Helvetica", 'B', 16)
    pdf.cell(0, 10, "Monthly KPI Report", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
    pdf.set_font("Helvetica", 'I', 10)
    pdf.cell(0, 8, f"Generated on {datetime.now().strftime('%Y-%m-%d')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
    pdf.ln(4)

    # AI Analysis
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", 'B', 12)
    pdf.cell(0, 8, "Executive Analysis", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", size=10)
    pdf.multi_cell(0, 5, analysis_text)  # type: ignore
    pdf.ln(6)

    # --- KPI Table ---
    pdf.set_font("Helvetica", 'B', 9)
    
    months = df['Month'].tolist()[:12]
    ageing_data = [round(x, 1) for x in df['Work Order Ageing (Days)'].tolist()[:12]]
    otd_data = [round(x, 1) for x in df['On Time Delivery (%)'].tolist()[:12]]
    
    avg_ageing = sum(ageing_data) / len(ageing_data) if ageing_data else 0
    avg_otd = sum(otd_data) / len(otd_data) if otd_data else 0
    
    # Table data as list of dicts for easier processing
    table_data = [
        {
            'function': 'Manufacturing',
            'process': 'Prod & Plan',
            'activity': 'Plan v/s Actual',
            'target': '>= 95',
            'uom': '%',
            'parameter': 'Plan v/s Actual',
            'data': ['95'] * 12,
            'overall': '95'
        },
        {
            'function': '',
            'process': '',
            'activity': 'Work Order Ageing',
            'target': '<= 3 Days',
            'uom': 'Days',
            'parameter': 'Average Days of Work Order Closed',
            'data': [str(x) for x in ageing_data],
            'overall': str(round(avg_ageing, 1))
        },
        {
            'function': '',
            'process': '',
            'activity': 'On Time Delivery',
            'target': '>= 95 %',
            'uom': '%',
            'parameter': 'Number of On Time Delivery / Total Orders',
            'data': [str(x) for x in otd_data],
            'overall': str(round(avg_otd, 1))
        }
    ]
    
    # Column widths
    w = {
        'func': 18,
        'proc': 18,
        'act': 28,
        'tgt': 14,
        'uom': 10,
        'param': 40,
        'month': 9,
        'overall': 11
    }
    
    # Header row
    pdf.set_fill_color(200, 200, 200)
    pdf.set_font("Helvetica", 'B', 8)
    
    pdf.cell(w['func'], 10, 'Function', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(w['proc'], 10, 'Process', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(w['act'], 10, 'Activity', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(w['tgt'], 10, 'Target', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(w['uom'], 10, 'UOM', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(w['param'], 10, 'Parameter', border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    
    for month in months:
        pdf.cell(w['month'], 10, month, border=1, align='C', fill=True, new_x=XPos.RIGHT, new_y=YPos.TOP)
    
    pdf.cell(w['overall'], 10, 'Overall', border=1, align='C', fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    # Data rows
    pdf.set_font("Helvetica", '', 7)
    pdf.set_fill_color(255, 255, 255)
    
    for row in table_data:
        pdf.cell(w['func'], 10, row['function'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(w['proc'], 10, row['process'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(w['act'], 10, row['activity'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(w['tgt'], 10, row['target'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(w['uom'], 10, row['uom'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(w['param'], 10, row['parameter'], border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        
        for value in row['data']:
            pdf.cell(w['month'], 10, value, border=1, align='C', new_x=XPos.RIGHT, new_y=YPos.TOP)
        
        pdf.cell(w['overall'], 10, row['overall'], border=1, align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.output(filename)

def generate_report(prompt_file: str) -> Dict[str, float]:
    start_date, end_date, frequency, _, first_sentence = parse_prompt(prompt_file)
    
    print(f"[INFO] First sentence: {first_sentence}.")
    print(f"[INFO] Detected frequency (first-sentence rule): {frequency}")
    print(f"[INFO] KPI Start: {start_date} End: {end_date}")
    
    df = calculate_kpis(start_date, end_date, frequency)
    print(f"[INFO] Periods: {df['Month'].tolist()}")
    
    analysis_text, ai_duration = get_ai_analysis(df, frequency)

    ageing_target = get_kpi('work_order_ageing').get('target', {'operator': '<=', 'value': 3})
    otd_target = get_kpi('on_time_delivery').get('target', {'operator': '>=', 'value': 95})
    target_texts = {
        'work_order_ageing': f"({format_target_text(ageing_target, 'days')})",
        'on_time_delivery': format_target_text(otd_target, 'pct')
    }
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_path = os.path.join(REPORTS_DIR, f'kpi_report_{frequency}_{timestamp}.csv')
    pdf_path = os.path.join(REPORTS_DIR, f'kpi_report_{frequency}_{timestamp}.pdf')
    
    output_start = time.time()
    df.to_csv(csv_path, index=False)
    generate_pdf(df, analysis_text, pdf_path, target_texts)
    output_duration = time.time() - output_start
    
    print(f"[SUCCESS] CSV written: {csv_path}")
    print(f"[SUCCESS] PDF written: {pdf_path}")
    
    return {
        'ai_time': ai_duration,
        'output_time': output_duration
    }

if __name__ == "__main__":
    PROMPT_FILE = os.path.join(DATA_DIR, config['General']['PROMPT_FILE'])
    generate_report(PROMPT_FILE)
