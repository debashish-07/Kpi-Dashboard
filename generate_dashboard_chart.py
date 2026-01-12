"""
Dashboard Chart Generator - Q1 2024 Report with Fixed Layout
Generates dashboard_chart.png with improved spacing to prevent text overlapping
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle
import numpy as np
from datetime import datetime
import os

def generate_dashboard_chart():
    """Generate KPI Dashboard chart with proper spacing to avoid overlaps."""
    
    # Create figure with larger size to prevent crowding
    fig = plt.figure(figsize=(16, 10))
    fig.suptitle('KPI Dashboard - Q1 2024 Report', fontsize=20, fontweight='bold', y=0.98)
    
    # Create grid for subplots with more space
    gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.35, left=0.08, right=0.95, top=0.93, bottom=0.08)
    
    # ====== ROW 1: PIE CHARTS ======
    
    # 1. Completion Rate (Pie)
    ax1 = fig.add_subplot(gs[0, 0])
    completion_sizes = [60.0, 40.0]
    completion_labels = ['Complete\n60.0%', 'Incomplete\n40.0%']
    colors_pie1 = ['#10b981', '#e5e7eb']
    wedges, texts, autotexts = ax1.pie(completion_sizes, labels=completion_labels, colors=colors_pie1,
                                         autopct='', startangle=90, textprops={'fontsize': 9, 'weight': 'bold'})
    ax1.set_title('Completion Rate', fontsize=11, fontweight='bold', pad=10)
    
    # 2. Revenue by Order Status (Bar)
    ax2 = fig.add_subplot(gs[0, 1])
    statuses = ['Completed', 'In Progress', 'Pending']
    revenues = [250, 75, 45]
    colors_bar = ['#10b981', '#f59e0b', '#ef4444']
    bars = ax2.bar(statuses, revenues, color=colors_bar, edgecolor='black', linewidth=0.5)
    ax2.set_ylabel('Revenue ($K)', fontsize=9, fontweight='bold')
    ax2.set_title('Revenue by Order Status', fontsize=11, fontweight='bold', pad=10)
    ax2.set_ylim(0, 280)
    
    # Add value labels ON TOP of bars (not overlapping)
    for bar, revenue in zip(bars, revenues):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'${revenue}k', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # Rotate x-axis labels to avoid overlap
    ax2.set_xticklabels(statuses, rotation=45, ha='right', fontsize=8)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')
    
    # 3. On-Time Delivery (Pie)
    ax3 = fig.add_subplot(gs[0, 2])
    otd_sizes = [66.7, 33.3]
    otd_labels = ['On-Time\n66.7%', 'Late\n33.3%']
    colors_pie2 = ['#10b981', '#ef4444']
    wedges, texts, autotexts = ax3.pie(otd_sizes, labels=otd_labels, colors=colors_pie2,
                                         autopct='', startangle=90, textprops={'fontsize': 9, 'weight': 'bold'})
    ax3.set_title('On-Time Delivery (SLA=5d)', fontsize=11, fontweight='bold', pad=10)
    
    # ====== ROW 2: BAR CHARTS ======
    
    # 4. Order Status Distribution (Horizontal Bar)
    ax4 = fig.add_subplot(gs[1, 0:2])
    order_statuses = ['Pending', 'In Progress', 'Completed']
    order_counts = [1, 1, 2.5]
    colors_hbar = ['#ef4444', '#f59e0b', '#10b981']
    bars_h = ax4.barh(order_statuses, order_counts, color=colors_hbar, edgecolor='black', linewidth=0.5)
    ax4.set_xlabel('Number of Orders', fontsize=9, fontweight='bold')
    ax4.set_title('Order Status Distribution', fontsize=11, fontweight='bold', pad=10)
    ax4.set_xlim(0, 3)
    
    # Add value labels to the right of bars
    for bar, count in zip(bars_h, order_counts):
        width = bar.get_width()
        ax4.text(width + 0.05, bar.get_y() + bar.get_height()/2.,
                f'{int(count)}', ha='left', va='center', fontsize=9, fontweight='bold')
    
    ax4.grid(axis='x', alpha=0.3, linestyle='--')
    
    # 5. Orders Created Timeline (Line)
    ax5 = fig.add_subplot(gs[1, 2])
    months_short = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']
    orders_timeline = [0.2, 0.4, 0.6, 0.8, 1.0]
    ax5.plot(months_short, orders_timeline, marker='o', linewidth=2, markersize=6, color='#3b82f6')
    ax5.fill_between(range(len(months_short)), orders_timeline, alpha=0.2, color='#93c5fd')
    ax5.set_ylabel('Orders Created', fontsize=9, fontweight='bold')
    ax5.set_title('Orders Created Timeline', fontsize=11, fontweight='bold', pad=10)
    ax5.set_ylim(0, 1.2)
    ax5.grid(alpha=0.3, linestyle='--')
    ax5.set_xticklabels(months_short, fontsize=8)
    
    # ====== ROW 3: BOTTOM BAR CHART ======
    
    # 6. Average Order Value by Status (Bar)
    ax6 = fig.add_subplot(gs[2, :3])
    statuses_aov = ['Completed', 'In Progress', 'Pending']
    aov_values = [85, 75, 45]
    colors_aov = ['#10b981', '#f59e0b', '#ef4444']
    bars_aov = ax6.bar(statuses_aov, aov_values, color=colors_aov, edgecolor='black', linewidth=0.5, width=0.5)
    ax6.set_ylabel('Average Order Value ($K)', fontsize=9, fontweight='bold')
    ax6.set_title('Average Order Value by Status', fontsize=11, fontweight='bold', pad=10)
    ax6.set_ylim(0, 100)
    
    # Add value labels ON TOP of bars
    for bar, value in zip(bars_aov, aov_values):
        height = bar.get_height()
        ax6.text(bar.get_x() + bar.get_width()/2., height + 2,
                f'${value}k', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax6.set_xticklabels(statuses_aov, rotation=0, ha='center', fontsize=9)
    ax6.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    # Save the figure
    output_dir = 'reports/powerbi_export'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'dashboard_chart.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    print(f"✓ Dashboard chart saved to: {output_path}")
    
    plt.close()

if __name__ == '__main__':
    generate_dashboard_chart()
    print("\n✓ Chart generation complete!")
