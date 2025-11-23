"""
Snow Analyzer - Logic for determining when to shovel snow
"""
from typing import Dict, List, Tuple
from datetime import datetime, time


class SnowAnalyzer:
    """Analyzes snow conditions and provides shoveling recommendations"""

    # Thresholds for recommendations (in mm)
    LIGHT_SNOW_THRESHOLD = 10  # 1 cm
    MODERATE_SNOW_THRESHOLD = 30  # 3 cm
    HEAVY_SNOW_THRESHOLD = 50  # 5 cm
    CRITICAL_SNOW_THRESHOLD = 100  # 10 cm

    def __init__(self):
        """Initialize the Snow Analyzer"""
        self.recommendations = []

    def analyze_current_conditions(self, snow_data: Dict) -> Dict:
        """
        Analyze current snow conditions

        Args:
            snow_data: Dictionary containing current snow information

        Returns:
            Dictionary with analysis results
        """
        analysis = {
            "severity": "none",
            "should_shovel": False,
            "urgency": "low",
            "reason": "",
            "snow_amount": 0
        }

        snow_amount = max(snow_data.get("snow_1h", 0), snow_data.get("snow_3h", 0) / 3)
        analysis["snow_amount"] = snow_amount

        if snow_amount >= self.CRITICAL_SNOW_THRESHOLD:
            analysis["severity"] = "critical"
            analysis["should_shovel"] = True
            analysis["urgency"] = "high"
            analysis["reason"] = f"Heavy snow accumulation ({snow_amount:.1f}mm). Shovel immediately to prevent buildup."
        elif snow_amount >= self.HEAVY_SNOW_THRESHOLD:
            analysis["severity"] = "heavy"
            analysis["should_shovel"] = True
            analysis["urgency"] = "high"
            analysis["reason"] = f"Significant snow ({snow_amount:.1f}mm). Shovel soon to avoid difficulty."
        elif snow_amount >= self.MODERATE_SNOW_THRESHOLD:
            analysis["severity"] = "moderate"
            analysis["should_shovel"] = True
            analysis["urgency"] = "medium"
            analysis["reason"] = f"Moderate snow ({snow_amount:.1f}mm). Consider shoveling when convenient."
        elif snow_amount >= self.LIGHT_SNOW_THRESHOLD:
            analysis["severity"] = "light"
            analysis["should_shovel"] = False
            analysis["urgency"] = "low"
            analysis["reason"] = f"Light snow ({snow_amount:.1f}mm). Can wait unless more is forecasted."
        else:
            analysis["reason"] = "No significant snow accumulation."

        return analysis

    def analyze_forecast(self, forecast_data: List[Dict]) -> Dict:
        """
        Analyze snow forecast to determine if preemptive shoveling is needed

        Args:
            forecast_data: List of forecast data points with snow information

        Returns:
            Dictionary with forecast analysis
        """
        forecast_analysis = {
            "total_expected": 0,
            "peak_hours": [],
            "should_shovel_preemptively": False,
            "recommendation": ""
        }

        if not forecast_data:
            forecast_analysis["recommendation"] = "No snow expected in the near future."
            return forecast_analysis

        total_snow = sum(item.get("snow_3h", 0) for item in forecast_data)
        forecast_analysis["total_expected"] = total_snow

        # Find peak snow hours
        for item in forecast_data:
            if item.get("snow_3h", 0) > self.MODERATE_SNOW_THRESHOLD:
                forecast_analysis["peak_hours"].append(item.get("timestamp"))

        # Determine if preemptive shoveling is recommended
        if total_snow > self.HEAVY_SNOW_THRESHOLD:
            forecast_analysis["should_shovel_preemptively"] = True
            forecast_analysis["recommendation"] = (
                f"Heavy snow expected ({total_snow:.1f}mm total). "
                "Consider shoveling in stages rather than waiting for all accumulation."
            )
        elif total_snow > self.MODERATE_SNOW_THRESHOLD:
            forecast_analysis["recommendation"] = (
                f"Moderate snow expected ({total_snow:.1f}mm total). "
                "Monitor conditions and shovel when accumulation becomes significant."
            )
        else:
            forecast_analysis["recommendation"] = (
                f"Light snow expected ({total_snow:.1f}mm total). "
                "Likely won't require shoveling."
            )

        return forecast_analysis

    def get_optimal_shovel_time(self, current_data: Dict, forecast_data: List[Dict]) -> str:
        """
        Determine the optimal time to shovel based on current and forecast data

        Args:
            current_data: Current snow conditions
            forecast_data: Forecast data

        Returns:
            String recommendation for when to shovel
        """
        current_hour = datetime.now().hour
        is_snowing = current_data.get("is_snowing", False)

        # Check if it's nighttime (10 PM - 6 AM)
        is_nighttime = current_hour >= 22 or current_hour < 6

        # If it's still actively snowing heavily
        if is_snowing and current_data.get("snow_1h", 0) > self.MODERATE_SNOW_THRESHOLD:
            if is_nighttime:
                return "It's snowing heavily, but it's nighttime. Consider waiting until morning unless accumulation is critical."
            else:
                # Check if more snow is coming
                total_forecast = sum(item.get("snow_3h", 0) for item in forecast_data)
                if total_forecast > self.HEAVY_SNOW_THRESHOLD:
                    return "Heavy snow is falling with more expected. Shovel now to manage accumulation in stages."
                else:
                    return "Wait for the snow to stop before shoveling to avoid doing it multiple times."

        # If snow has stopped
        if not is_snowing:
            total_forecast = sum(item.get("snow_3h", 0) for item in forecast_data)
            if total_forecast < self.LIGHT_SNOW_THRESHOLD:
                if is_nighttime:
                    return "Snow has stopped and no more expected. Shovel in the morning for best results."
                else:
                    return "Snow has stopped. Now is a good time to shovel."
            else:
                return f"Snow has paused, but more is expected ({total_forecast:.1f}mm). Consider shoveling now before the next round."

        return "Monitor conditions and shovel when convenient."

    def generate_recommendation(self, current_data: Dict, forecast_data: List[Dict]) -> Dict:
        """
        Generate comprehensive shoveling recommendation

        Args:
            current_data: Current snow conditions
            forecast_data: List of forecast data

        Returns:
            Dictionary with complete recommendation
        """
        current_analysis = self.analyze_current_conditions(current_data)
        forecast_analysis = self.analyze_forecast(forecast_data)
        optimal_time = self.get_optimal_shovel_time(current_data, forecast_data)

        recommendation = {
            "timestamp": datetime.now().isoformat(),
            "current_conditions": current_analysis,
            "forecast": forecast_analysis,
            "action": "SHOVEL NOW" if current_analysis["should_shovel"] and current_analysis["urgency"] == "high" else
                     "SHOVEL SOON" if current_analysis["should_shovel"] else
                     "MONITOR" if forecast_analysis["total_expected"] > self.MODERATE_SNOW_THRESHOLD else
                     "NO ACTION NEEDED",
            "timing_advice": optimal_time,
            "temperature": current_data.get("temperature"),
            "current_conditions_text": current_data.get("conditions", "Clear")
        }

        return recommendation

    def format_recommendation(self, recommendation: Dict) -> str:
        """
        Format recommendation as human-readable text

        Args:
            recommendation: Recommendation dictionary

        Returns:
            Formatted string
        """
        output = []
        output.append("=" * 60)
        output.append("OTTAWA SNOW SHOVEL RECOMMENDATION")
        output.append("=" * 60)
        output.append(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append(f"Temperature: {recommendation['temperature']:.1f}°C" if recommendation['temperature'] else "Temperature: N/A")
        output.append(f"Current Conditions: {recommendation['current_conditions_text']}")
        output.append("")
        output.append(f"ACTION: {recommendation['action']}")
        output.append("-" * 60)
        output.append("")
        output.append("CURRENT CONDITIONS:")
        current = recommendation['current_conditions']
        output.append(f"  Severity: {current['severity'].upper()}")
        output.append(f"  Snow Amount: {current['snow_amount']:.1f}mm")
        output.append(f"  {current['reason']}")
        output.append("")
        output.append("FORECAST:")
        forecast = recommendation['forecast']
        output.append(f"  Expected Snow (24h): {forecast['total_expected']:.1f}mm")
        output.append(f"  {forecast['recommendation']}")
        output.append("")
        output.append("TIMING ADVICE:")
        output.append(f"  {recommendation['timing_advice']}")
        output.append("=" * 60)

        return "\n".join(output)
