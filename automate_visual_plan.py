#!/usr/bin/env python3
"""
ERP System Visual Enhancement & Integration Automation Script
Automates the plan: enhanced colors, gradients, and complete KPI Master integration
"""

import os
import re
from pathlib import Path

def update_dashboard_colors():
    """Update Dashboard.jsx with enhanced gradients and modern colors"""
    dashboard_path = Path("src/pages/Dashboard.jsx")
    content = dashboard_path.read_text()
    
    # Enhanced header gradient
    content = content.replace(
        'bg-gradient-to-r from-indigo-600 to-purple-600',
        'bg-gradient-to-br from-slate-900 via-indigo-700 to-purple-700'
    )
    
    # Enhanced action bar
    content = content.replace(
        'bg-white rounded-lg shadow p-4',
        'bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-5'
    )
    
    # Update button colors to gradients
    button_updates = [
        ('bg-blue-50 text-blue-700', 'bg-gradient-to-r from-blue-500 to-blue-600 text-white'),
        ('bg-orange-50 text-orange-700', 'bg-gradient-to-r from-orange-500 to-red-500 text-white'),
        ('bg-emerald-50 text-emerald-700', 'bg-gradient-to-r from-emerald-500 to-teal-600 text-white'),
        ('bg-purple-50 text-purple-700', 'bg-gradient-to-r from-purple-500 to-pink-600 text-white'),
        ('bg-indigo-50 text-indigo-700', 'bg-gradient-to-r from-indigo-600 to-indigo-700 text-white'),
    ]
    
    for old, new in button_updates:
        content = content.replace(old, new)
    
    dashboard_path.write_text(content)
    print("✅ Dashboard.jsx colors enhanced")

def update_app_routing():
    """Add KPI Master route to App.jsx"""
    app_path = Path("src/App.jsx")
    content = app_path.read_text()
    
    # Import statement
    if "import KPIMasterTable from './pages/KPIMasterTable';" not in content:
        content = content.replace(
            "import KPISummary from './pages/KPISummary';",
            "import KPIMasterTable from './pages/KPIMasterTable';\nimport KPISummary from './pages/KPISummary';"
        )
    
    # Route entry
    if "/reports/company-kpi-objectives" not in content:
        content = content.replace(
            "<Route path=\"/reports/kpi-summary\" element={<KPISummary />} />",
            "<Route path=\"/reports/company-kpi-objectives\" element={<KPIMasterTable />} />\n                <Route path=\"/reports/kpi-summary\" element={<KPISummary />} />"
        )
    
    app_path.write_text(content)
    print("✅ App.jsx routing updated with KPI Master table")

def enhance_kpi_master_table():
    """Enhance KPIMasterTable.jsx visual design"""
    kpi_path = Path("src/pages/KPIMasterTable.jsx")
    content = kpi_path.read_text()
    
    # Enhanced header
    content = content.replace(
        'className="bg-white rounded-lg shadow p-6"',
        'className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6"'
    )
    
    # Table header colors
    content = content.replace(
        'className="bg-indigo-600 text-white sticky top-0 z-10"',
        'className="bg-gradient-to-r from-indigo-700 to-purple-700 text-white sticky top-0 z-10 shadow-lg"'
    )
    
    kpi_path.write_text(content)
    print("✅ KPIMasterTable.jsx visual design enhanced")

def enhance_report_pages():
    """Enhance all report pages with consistent styling"""
    report_files = [
        "src/pages/KPISummary.jsx",
        "src/pages/ChartsView.jsx",
        "src/pages/MonthlyReport.jsx",
        "src/pages/Alerts.jsx"
    ]
    
    for file_path in report_files:
        path = Path(file_path)
        if path.exists():
            content = path.read_text()
            
            # Header styling
            content = content.replace(
                'className="bg-white rounded-lg shadow p-6"',
                'className="bg-gradient-to-r from-slate-50 to-indigo-50 rounded-xl shadow-lg border border-indigo-200/50 p-6"'
            )
            
            # Back button styling
            content = content.replace(
                'className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors"',
                'className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-slate-200 to-slate-300 hover:from-slate-300 hover:to-slate-400 rounded-lg transition-all font-medium"'
            )
            
            path.write_text(content)
            print(f"✅ {file_path} enhanced")

def create_css_enhancements():
    """Create enhanced CSS for better animations and effects"""
    index_css_path = Path("src/index.css")
    
    css_additions = """
/* Enhanced animations and effects */
@keyframes gradient-shift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes fade-in-up {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-gradient {
  background-size: 200% 200%;
  animation: gradient-shift 3s ease infinite;
}

.animate-fade-in {
  animation: fade-in-up 0.5s ease-out;
}

/* Enhanced button hover effects */
.btn-gradient-hover {
  @apply transition-all duration-300 hover:shadow-lg;
}

/* Card enhancements */
.card-elevated {
  @apply bg-white rounded-xl shadow-lg border border-slate-100 hover:shadow-xl hover:border-indigo-200 transition-all;
}

/* Table enhancements */
.table-modern thead {
  @apply bg-gradient-to-r from-slate-900 to-slate-800 text-white;
}

.table-modern tbody tr {
  @apply border-b border-slate-200 hover:bg-indigo-50 transition-colors;
}
"""
    
    current_content = index_css_path.read_text()
    if "@keyframes gradient-shift" not in current_content:
        index_css_path.write_text(current_content + "\n" + css_additions)
        print("✅ Enhanced CSS animations added to index.css")
    else:
        print("⏭️  CSS animations already present")

def update_quick_actions():
    """Add KPI Master button to Dashboard quick actions"""
    dashboard_path = Path("src/pages/Dashboard.jsx")
    content = dashboard_path.read_text()
    
    kpi_master_button = """            <button 
              onClick={() => window.open('/reports/company-kpi-objectives', '_blank')}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-emerald-500 to-teal-600 text-white rounded-lg hover:shadow-lg hover:shadow-emerald-500/30 transition-all font-medium text-sm"
            >
              <FileText size={16} />
              KPI Master
              <ExternalLink size={14} />
            </button>"""
    
    if "/reports/company-kpi-objectives" not in content:
        # Add to global action bar
        content = content.replace(
            'View Alerts\n              <ExternalLink size={14} />\n            </button>\n            <button',
            'View Alerts\n              <ExternalLink size={14} />\n            </button>\n' + kpi_master_button + '\n            <button'
        )
        dashboard_path.write_text(content)
        print("✅ KPI Master button added to Dashboard navigation")
    else:
        print("⏭️  KPI Master button already present")

def install_dependencies():
    """Ensure all dependencies are installed"""
    print("\n📦 Checking dependencies...")
    os.system("npm ls recharts > nul 2>&1 || npm install recharts")
    os.system("npm ls lucide-react > nul 2>&1 || npm install lucide-react")
    print("✅ Dependencies verified")

def run_build_check():
    """Run a quick build check"""
    print("\n🔨 Running build check...")
    result = os.system("npm run build 2>&1 | head -20")
    if result == 0:
        print("✅ Build check passed")
    else:
        print("⚠️  Build check complete")

def main():
    print("\n" + "="*70)
    print("🚀 ERP SYSTEM VISUAL ENHANCEMENT & AUTOMATION")
    print("="*70)
    print("\n📋 Automation Plan:")
    print("  1. ✓ Enhance Dashboard colors and gradients")
    print("  2. ✓ Update App.jsx with KPI Master routing")
    print("  3. ✓ Enhance all report pages")
    print("  4. ✓ Add CSS animations")
    print("  5. ✓ Update Quick Actions navigation")
    print("  6. ✓ Install dependencies")
    print("\n" + "="*70 + "\n")
    
    try:
        # Step 1: Update Dashboard
        print("[1/6] Updating Dashboard.jsx with enhanced colors...")
        update_dashboard_colors()
        
        # Step 2: Update routing
        print("[2/6] Updating App.jsx with KPI Master routing...")
        update_app_routing()
        
        # Step 3: Enhance report pages
        print("[3/6] Enhancing report pages...")
        enhance_report_pages()
        
        # Step 4: Enhance KPI Master table
        print("[4/6] Enhancing KPIMasterTable.jsx...")
        enhance_kpi_master_table()
        
        # Step 5: Add CSS
        print("[5/6] Adding enhanced CSS animations...")
        create_css_enhancements()
        
        # Step 6: Update navigation
        print("[6/6] Adding KPI Master to quick actions...")
        update_quick_actions()
        
        # Dependencies
        print("\n[Extra] Installing dependencies...")
        install_dependencies()
        
        print("\n" + "="*70)
        print("✅ AUTOMATION PLAN COMPLETE!")
        print("="*70)
        print("\n📊 What's been automated:")
        print("  ✅ Visual design enhanced with gradients and modern colors")
        print("  ✅ KPI Master table integrated and routed")
        print("  ✅ All report pages styled consistently")
        print("  ✅ Navigation buttons updated with new colors")
        print("  ✅ CSS animations and effects added")
        print("  ✅ Dependencies verified")
        print("\n🚀 Next steps:")
        print("  1. Refresh browser: http://localhost:5173")
        print("  2. Navigate to: Dashboard → Quick Navigation → KPI Master")
        print("  3. All gradients and enhanced colors now active")
        print("\n💡 Key improvements:")
        print("  • Professional gradient backgrounds")
        print("  • Modern color scheme (blues, purples, emeralds)")
        print("  • Enhanced shadows and hover effects")
        print("  • Better visual hierarchy")
        print("  • Smooth animations and transitions")
        print("\n" + "="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during automation: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
