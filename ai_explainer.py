"""
AI Explainer Module - PILLAR 5 Enhancement
Uses Gemini Flash to explain KPI outcomes (derived data only).
CORE RULE: AI explains, summarizes, compares. Never calculates, decides, or mutates data.
"""

import os
import json
import hashlib
from typing import Dict, List, Any, Optional
from datetime import datetime

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class AIExplainer:
    """
    Tier-1 AI Integration: 4 Explainer Functions
    - explain_kpi_exception(): Why did the KPI miss?
    - generate_executive_summary(): What happened this period?
    - explain_chart(): What does this visualization show?
    - explain_decision_confidence(): How confident is this decision?
    
    Features:
    - 30-day MD5-key-based cache (prevents duplicate calls)
    - 10 calls/day limit (respects free tier)
    - Fallback explanations (works without API key)
    - Derived data only (no raw CSV access)
    """
    
    def __init__(self, api_key: Optional[str] = None, cache_dir: str = "reports/ai_cache"):
        """Initialize with optional API key, fallback to env var or offline mode."""
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.model = None
        
        if genai and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel("gemini-2.5-flash")
            except Exception:
                pass
        
        self.call_count = 0
        self.daily_limit = 10
    
    def _get_cache_key(self, context: Dict[str, Any]) -> str:
        """Generate MD5 hash of context for cache lookup."""
        key_str = json.dumps(context, sort_keys=True, default=str)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _read_cache(self, cache_key: str) -> Optional[str]:
        """Read cached response if <30 days old."""
        cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                    age_days = (datetime.now() - datetime.fromisoformat(data["timestamp"])).days
                    if age_days < 30:
                        return data["response"]
            except Exception:
                pass
        return None
    
    def _write_cache(self, cache_key: str, response: str) -> None:
        """Write response to cache with timestamp."""
        try:
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            with open(cache_file, "w") as f:
                json.dump(
                    {
                        "timestamp": datetime.now().isoformat(),
                        "response": response
                    },
                    f
                )
        except Exception:
            pass
    
    def explain_kpi_exception(
        self,
        kpi_name: str,
        target: float,
        actual: float,
        trend: str,
        period: str,
        historical_context: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Explain why a KPI missed its target.
        
        Args:
            kpi_name: Name of the KPI (e.g., "On-Time Delivery")
            target: Target value
            actual: Actual value
            trend: "up", "down", or "stable"
            period: "2025-Q1", "January", etc.
            historical_context: Optional list of recent values
        
        Returns:
            {
                "primary_cause": "Explanation of main cause",
                "contributing_factors": ["Factor 1", "Factor 2"],
                "confidence": "High|Medium|Low"
            }
        """
        context = {
            "type": "kpi_exception",
            "kpi": kpi_name,
            "target": round(target, 2),
            "actual": round(actual, 2),
            "trend": trend,
            "period": period
        }
        
        cache_key = self._get_cache_key(context)
        cached = self._read_cache(cache_key)
        if cached:
            return json.loads(cached)
        
        # Check rate limit
        if not self.model or self.call_count >= self.daily_limit:
            return self._fallback_kpi_explanation(kpi_name, target, actual, trend)
        
        try:
            variance = ((actual - target) / target) * 100
            variance_str = f"exceeded by {abs(variance):.1f}%" if variance > 0 else f"below by {abs(variance):.1f}%"
            
            prompt = (
                f"Explain KPI breach: {kpi_name}, "
                f"Target: {target}, Actual: {actual} ({variance_str}), "
                f"Trend: {trend}, Period: {period}. "
                f"Return JSON only: "
                f'{{"primary_cause": "...", "contributing_factors": [...], "confidence": "High|Medium|Low"}}'
            )
            
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Extract JSON if embedded in text
            if "{" in result_text:
                result_text = result_text[result_text.find("{"):result_text.rfind("}")+1]
            
            result = json.loads(result_text)
            self.call_count += 1
            self._write_cache(cache_key, json.dumps(result))
            return result
        except Exception:
            return self._fallback_kpi_explanation(kpi_name, target, actual, trend)
    
    def _fallback_kpi_explanation(
        self,
        kpi_name: str,
        target: float,
        actual: float,
        trend: str
    ) -> Dict[str, Any]:
        """Fallback explanation when API unavailable."""
        variance = ((actual - target) / target) * 100
        if variance > 0:
            primary = f"{kpi_name} {trend} trend with increased operational demand"
        else:
            primary = f"{kpi_name} {trend} trend, possibly due to improved efficiency"
        
        return {
            "primary_cause": primary,
            "contributing_factors": ["Insufficient data for detailed analysis"],
            "confidence": "Low"
        }
    
    def generate_executive_summary(
        self,
        module_name: str,
        period: str,
        kpis_summary: Dict[str, Any],
        exceptions: List[str]
    ) -> str:
        """
        Generate executive summary for a module in a period.
        
        Args:
            module_name: "Operations", "Sales", "Inventory", or "HCM"
            period: "2025-Q1", "January", etc.
            kpis_summary: Dict of KPI stats
            exceptions: List of exception KPI names
        
        Returns:
            Multi-sentence summary (6+ lines)
        """
        context = {
            "type": "executive_summary",
            "module": module_name,
            "period": period,
            "exception_count": len(exceptions)
        }
        
        cache_key = self._get_cache_key(context)
        cached = self._read_cache(cache_key)
        if cached:
            return cached
        
        if not self.model or self.call_count >= self.daily_limit:
            return self._fallback_summary(module_name, period, exceptions)
        
        try:
            prompt = (
                f"Generate 6-line executive summary: {module_name} module for {period}. "
                f"Exceptions count: {len(exceptions)}. "
                f"Focus on trends, impact, and recommendations."
            )
            
            response = self.model.generate_content(prompt)
            summary = response.text.strip()
            self.call_count += 1
            self._write_cache(cache_key, summary)
            return summary
        except Exception:
            return self._fallback_summary(module_name, period, exceptions)
    
    def _fallback_summary(
        self,
        module_name: str,
        period: str,
        exceptions: List[str]
    ) -> str:
        """Fallback summary when API unavailable."""
        exc_str = ", ".join(exceptions[:3]) if exceptions else "None"
        return (
            f"{module_name} module performance for {period}: "
            f"Total exceptions: {len(exceptions)}. "
            f"Primary exceptions: {exc_str}. "
            f"Status: Operational with focus areas. "
            f"Recommendation: Monitor exception trend."
        )
    
    def explain_chart(
        self,
        chart_title: str,
        values: List[float],
        labels: List[str],
        trend: str
    ) -> str:
        """
        Explain what a dashboard chart shows.
        
        Args:
            chart_title: Title of the chart
            values: List of numeric values (data points)
            labels: List of labels (categories, dates, etc.)
            trend: "up", "down", or "stable"
        
        Returns:
            2-3 sentence explanation
        """
        context = {
            "type": "chart_explanation",
            "chart": chart_title,
            "trend": trend,
            "data_points": len(values)
        }
        
        cache_key = self._get_cache_key(context)
        cached = self._read_cache(cache_key)
        if cached:
            return cached
        
        if not self.model or self.call_count >= self.daily_limit:
            return self._fallback_chart_explanation(chart_title, trend)
        
        try:
            max_val = max(values) if values else 0
            min_val = min(values) if values else 0
            
            prompt = (
                f"Explain chart '{chart_title}' ({trend} trend, "
                f"range {min_val:.1f}-{max_val:.1f}) in 2-3 sentences. "
                f"What does it show? What are key takeaways?"
            )
            
            response = self.model.generate_content(prompt)
            explanation = response.text.strip()
            self.call_count += 1
            self._write_cache(cache_key, explanation)
            return explanation
        except Exception:
            return self._fallback_chart_explanation(chart_title, trend)
    
    def _fallback_chart_explanation(self, chart_title: str, trend: str) -> str:
        """Fallback explanation when API unavailable."""
        trend_map = {"up": "upward", "down": "downward", "stable": "stable"}
        trend_word = trend_map.get(trend, trend)
        return f"Chart '{chart_title}' shows {trend_word} trend across the period. Data visualization enabled."
    
    def explain_decision_confidence(
        self,
        kpi_id: str,
        confidence_level: str,
        active_exceptions: int,
        stabilization_status: str
    ) -> str:
        """
        Explain why a decision has a certain confidence level.
        
        Args:
            kpi_id: KPI identifier
            confidence_level: "High", "Medium", or "Low"
            active_exceptions: Number of active exceptions
            stabilization_status: "Stabilizing", "Stable", "Declining"
        
        Returns:
            1-2 sentence explanation
        """
        context = {
            "type": "decision_confidence",
            "kpi": kpi_id,
            "confidence": confidence_level,
            "exceptions": active_exceptions
        }
        
        cache_key = self._get_cache_key(context)
        cached = self._read_cache(cache_key)
        if cached:
            return cached
        
        if not self.model or self.call_count >= self.daily_limit:
            return self._fallback_confidence_explanation(confidence_level, active_exceptions)
        
        try:
            prompt = (
                f"Explain (1 sentence) why {kpi_id} has {confidence_level} decision confidence "
                f"with {active_exceptions} active exceptions and {stabilization_status} status."
            )
            
            response = self.model.generate_content(prompt)
            explanation = response.text.strip()
            self.call_count += 1
            self._write_cache(cache_key, explanation)
            return explanation
        except Exception:
            return self._fallback_confidence_explanation(confidence_level, active_exceptions)
    
    def _fallback_confidence_explanation(self, confidence_level: str, active_exceptions: int) -> str:
        """Fallback explanation when API unavailable."""
        exc_text = f"{active_exceptions} active exceptions" if active_exceptions > 0 else "no active exceptions"
        return f"Decision confidence is {confidence_level} ({exc_text})."
    
    def get_call_status(self) -> Dict[str, Any]:
        """Return API call usage status."""
        return {
            "calls_used": self.call_count,
            "daily_limit": self.daily_limit,
            "remaining": max(0, self.daily_limit - self.call_count),
            "cache_active": True,
            "api_available": self.model is not None
        }


def get_ai_explainer(api_key: Optional[str] = None) -> AIExplainer:
    """Factory function to create AI explainer instance."""
    return AIExplainer(api_key=api_key)
