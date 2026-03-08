"""
Report Sections Generator
Contains all methods for generating individual report sections using Gemini API
"""

from typing import Dict, Any
import os
from .config import GEMINI_MODEL, SECTION_TOKEN_LIMITS, get_api_key

class ReportSectionsGenerator:
    """Handles generation of individual report sections using Gemini API"""

    def __init__(self):
        """Initialize the sections generator"""
        self.model = None
        self.ai_available = False
        enable_ai = os.getenv("ENABLE_AI_REPORTS", "false").strip().lower() == "true"

        if enable_ai:
            try:
                import google.generativeai as genai
                genai.configure(api_key=get_api_key())
                self.model = genai.GenerativeModel(GEMINI_MODEL)
                self.ai_available = True
            except Exception:
                self.model = None
                self.ai_available = False

        self.report_data = {}

    def load_data(self, data: Dict[str, Any]) -> None:
        """Load report data for section generation"""
        self.report_data = data

    def generate_section(self, section_name: str, prompt: str) -> str:
        """
        Generate a single report section using Gemini API

        Args:
            section_name: Name of the section being generated
            prompt: Structured prompt for Gemini

        Returns:
            Generated section text
        """
        print(f"Generating {section_name}...")
        max_tokens = SECTION_TOKEN_LIMITS.get(section_name, 1000)

        if not self.ai_available or self.model is None:
            return self._generate_fallback_section(section_name)

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'max_output_tokens': max_tokens,
                    'temperature': 0.7,
                }
            )

            if response.text:
                return response.text
            else:
                print(f"Warning: Empty response for {section_name}")
                return ""

        except Exception as e:
            print(f"Error generating {section_name}: {str(e)}")
            return self._generate_fallback_section(section_name)

    def _generate_fallback_section(self, section_name: str) -> str:
        """Generate deterministic local content when AI is unavailable."""
        data = self.report_data
        heart = data.get('heart_rate_data', {})
        metrics = data.get('analysis_metrics', {})
        trends = data.get('temporal_trends', {})

        current_bpm = heart.get('current_bpm', 'N/A')
        rhr = heart.get('resting_heart_rate', 'N/A')
        avg_bpm = heart.get('average_bpm', 'N/A')
        min_bpm = heart.get('min_bpm', 'N/A')
        max_bpm = heart.get('max_bpm', 'N/A')
        hrv = metrics.get('hrv_rmssd', 'N/A')
        classification = metrics.get('heart_rate_classification', 'Normal')
        stress = metrics.get('stress_level', 'Normal')
        risk = metrics.get('cardiovascular_risk', 'Normal')
        trend = trends.get('trend_direction', 'Stable')
        stability = trends.get('stability', 'Stable')

        fallback_sections = {
            "Executive Summary": (
                f"This report summarizes your recent heart-rate readings. "
                f"Your current heart rate is {current_bpm} BPM and your resting heart rate is {rhr} BPM. "
                f"Overall status is {classification.lower()} with {stress.lower()} stress indication."
            ),
            "Simple Explanation": (
                f"Current Heart Rate: {current_bpm} BPM reflects your latest measurement.\n\n"
                f"Resting Heart Rate: {rhr} BPM is a baseline indicator when calm.\n\n"
                f"Stress Level: {stress} is inferred from heart-rate patterns and variability.\n\n"
                f"HRV (RMSSD): {hrv} provides a rough view of autonomic adaptability."
            ),
            "Key Findings": (
                f"- Current heart rate is {current_bpm} BPM ({classification}).\n"
                f"- Resting heart rate is {rhr} BPM with average {avg_bpm} BPM.\n"
                f"- Observed BPM range is {min_bpm} to {max_bpm}.\n"
                f"- Stress assessment is {stress} and cardiovascular risk is {risk}."
            ),
            "Recommendations": (
                "- Maintain regular sleep, hydration, and light daily activity.\n"
                "- Use paced breathing for 5-10 minutes during stress periods.\n"
                "- Track resting heart rate at the same time each day.\n"
                "- Seek medical advice if sustained tachycardia, dizziness, or chest pain occurs."
            ),
            "Technical Analysis": (
                f"Resting heart rate: {rhr} BPM; average heart rate: {avg_bpm} BPM; range: {min_bpm}-{max_bpm} BPM. "
                f"HRV (RMSSD): {hrv}. Classification: {classification}. "
                f"Cardiovascular risk category: {risk}."
            ),
            "Trend Analysis": (
                f"Trend direction is {trend} with {stability.lower()} stability. "
                f"Heart-rate range ({min_bpm}-{max_bpm} BPM) should be interpreted alongside symptoms and activity context."
            ),
            "Clinical Interpretation": (
                f"Findings indicate {classification.lower()} rate behavior with {stress.lower()} stress marker and "
                f"{risk.lower()} cardiovascular risk category. Clinical follow-up is advised if persistent symptoms are present."
            ),
            "Actionable Recommendations": (
                "- Continue routine monitoring of resting and current BPM.\n"
                "- Build consistency in sleep, hydration, and moderate exercise.\n"
                "- Reassess trends weekly for worsening baselines.\n"
                "- Consult a clinician for sustained out-of-range readings or symptoms."
            ),
        }

        return fallback_sections.get(
            section_name,
            "Section generated using local fallback mode."
        )

    def create_executive_summary(self) -> str:
        """Generate simple, non-technical executive summary"""

        data = self.report_data
        current_bpm = data.get('heart_rate_data', {}).get('current_bpm', 'N/A')
        rhr = data.get('heart_rate_data', {}).get('resting_heart_rate', 'N/A')
        stress = data.get('analysis_metrics', {}).get('stress_level', 'Unknown')

        prompt = f"""
Based on the following heart rate data, write a 2-3 sentence executive summary that a 10-year-old could understand:

Current Heart Rate: {current_bpm} BPM
Resting Heart Rate: {rhr} BPM
Stress Level: {stress}
Average BPM: {data.get('heart_rate_data', {}).get('average_bpm', 'N/A')}

Write in simple language. Focus on whether the person's heart is healthy or if there's something to care about.
Use no medical jargon. Make it encouraging but honest.
"""
        return self.generate_section("Executive Summary", prompt)

    def create_simple_explanation(self) -> str:
        """Create simple explanations of key metrics"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})

        prompt = f"""
Explain these heart metrics in simple, everyday language that anyone can understand:

1. Current Heart Rate: {data.get('heart_rate_data', {}).get('current_bpm', 'N/A')} BPM
   - Is this normal? Why does it matter?

2. Resting Heart Rate: {data.get('heart_rate_data', {}).get('resting_heart_rate', 'N/A')} BPM
   - What does this say about fitness level?

3. Stress Level: {metrics.get('stress_level', 'Unknown')}
   - What does this mean for daily life?

4. Heart Rate Variability: {metrics.get('hrv_rmssd', 'N/A')}
   - Explain what this means in simple terms (good sign = body is adaptable)

For each metric:
- Start with what the number means in everyday terms
- Explain why it matters for health
- Use short paragraphs (max 3 sentences each)
- Use no medical jargon
- Use analogies if helpful (e.g., "Your heart is beating like...")
"""
        return self.generate_section("Simple Explanation", prompt)

    def create_key_findings(self) -> str:
        """Create 3-4 key findings in simple language"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})

        prompt = f"""
Based on this heart rate data, create 3-4 bullet points showing the key findings:

Data:
- Current BPM: {data.get('heart_rate_data', {}).get('current_bpm', 'N/A')}
- Resting BPM: {data.get('heart_rate_data', {}).get('resting_heart_rate', 'N/A')}
- Average BPM: {data.get('heart_rate_data', {}).get('average_bpm', 'N/A')}
- Min/Max BPM: {data.get('heart_rate_data', {}).get('min_bpm', 'N/A')}/{data.get('heart_rate_data', {}).get('max_bpm', 'N/A')}
- Classification: {metrics.get('heart_rate_classification', 'Normal')}
- Stress: {metrics.get('stress_level', 'Normal')}
- Risk: {metrics.get('cardiovascular_risk', 'Normal')}

Requirements:
- Use simple language only
- Each bullet point is 1-2 sentences
- No medical jargon
- Use analogies where helpful
- Focus on what's good and what needs attention
"""
        return self.generate_section("Key Findings", prompt)

    def create_recommendations(self) -> str:
        """Create simple lifestyle recommendations"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})
        stress = metrics.get('stress_level', 'Normal')

        prompt = f"""
Based on this heart rate profile, give 5-7 simple, actionable recommendations:

Heart Rate Summary:
- Resting HR: {data.get('heart_rate_data', {}).get('resting_heart_rate', 'N/A')} BPM
- Stress Level: {stress}
- Exercise tolerance: {data.get('heart_rate_data', {}).get('average_bpm', 'N/A')} BPM average
- Classification: {metrics.get('heart_rate_classification', 'Normal')}

Create sections:
1. "Daily Life Tips" (3-4 suggestions for everyday, like sleep, water, breathing)
2. "Exercise & Activity" (1-2 suggestions based on heart rate data)
3. "When to See a Doctor" (very clear warning signs if any)

Format as bullet points. Keep language simple. Be encouraging.
"""
        return self.generate_section("Recommendations", prompt)

    def create_technical_analysis(self) -> str:
        """Create detailed technical cardiovascular analysis"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})
        hr_data = data.get('heart_rate_data', {})

        prompt = f"""
Provide comprehensive technical cardiovascular analysis for healthcare professionals:

## Resting Heart Rate Analysis
- RHR: {hr_data.get('resting_heart_rate', 'N/A')} BPM
- Average: {hr_data.get('average_bpm', 'N/A')} BPM
- What does this indicate about cardiovascular fitness?
- Compare to reference ranges

## Heart Rate Classification
- Current: {metrics.get('heart_rate_classification', 'Normal')}
- Range: {hr_data.get('min_bpm', 'N/A')}-{hr_data.get('max_bpm', 'N/A')} BPM
- Clinical implications?

## Autonomic Nervous System
- Balance: {metrics.get('autonomic_balance', 'Balanced')}
- HRV (RMSSD): {metrics.get('hrv_rmssd', 'N/A')}
- What does HRV indicate about nervous system health?

## Risk Assessment
- Category: {metrics.get('cardiovascular_risk', 'Normal')}
- Supporting evidence from data?

## Stress Markers
- Level: {metrics.get('stress_level', 'Normal')}
- Any indicators of elevated chronic stress?

Include proper medical terminology, clinical interpretation, and evidence-based analysis.
"""
        return self.generate_section("Technical Analysis", prompt)

    def create_trend_analysis(self) -> str:
        """Analyze temporal patterns and trends"""

        data = self.report_data
        trends = data.get('temporal_trends', {})

        prompt = f"""
Analyze heart rate temporal trends and patterns:

## Data Pattern Analysis
- Trend Direction: {trends.get('trend_direction', 'Stable')}
- Stability: {trends.get('stability', 'Stable')}
- Anomalies Detected: {', '.join(trends.get('anomalies', ['None']))}

Analysis Details:
1. **Daily Patterns**: How does heart rate vary throughout the day?
2. **Consistency**: Is the pattern stable or changing?
3. **Anomalies**: Explain any unusual spikes or drops
4. **Recovery**: How well does heart rate return to baseline?
5. **Interpretation**: What do these patterns tell us?

Include clinical significance and recommendations for pattern management.
"""
        return self.generate_section("Trend Analysis", prompt)

    def create_clinical_interpretation(self) -> str:
        """Create comprehensive clinical interpretation"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})

        prompt = f"""
Provide comprehensive clinical interpretation of heart rate data:

## Overall Cardiovascular Health Assessment
Based on:
- Resting HR: {data.get('heart_rate_data', {}).get('resting_heart_rate', 'N/A')} BPM
- Classification: {metrics.get('heart_rate_classification', 'Normal')}
- Risk Level: {metrics.get('cardiovascular_risk', 'Normal')}
- Stress Indicators: {metrics.get('stress_level', 'Normal')}
- HRV: {metrics.get('hrv_rmssd', 'N/A')}

Provide:
1. Interpretation of findings
2. Comparison to reference ranges
3. Individual baseline assessment
4. Possible causes for any abnormal values
5. Clinical significance

## Specific Concerns if Any
- Identify and explain any concerning patterns
- Suggest follow-up actions or monitoring

## Positive Indicators
- Highlight what's working well
- Areas of good cardiovascular health
"""
        return self.generate_section("Clinical Interpretation", prompt)

    def create_actionable_recommendations(self) -> str:
        """Create evidence-based, actionable recommendations"""

        data = self.report_data
        metrics = data.get('analysis_metrics', {})

        prompt = f"""
Based on the heart rate analysis, create actionable recommendations:

Current Status:
- Classification: {metrics.get('heart_rate_classification', 'Normal')}
- Stress Level: {metrics.get('stress_level', 'Normal')}
- HRV: {metrics.get('hrv_rmssd', 'N/A')}
- Risk: {metrics.get('cardiovascular_risk', 'Normal')}

Create recommendations for:

## For General Health
- Exercise recommendations
- Sleep optimization
- Stress management techniques
- Diet/hydration suggestions

## For Athletes (if applicable)
- Training optimization
- Overtraining signs to watch for
- Recovery protocols

## Medical Follow-up
- When to consult healthcare provider
- What symptoms warrant immediate attention
- Screening recommendations

## Monitoring Plan
- What to track going forward
- How frequently to check
- Red flags to watch for

Make recommendations specific, measurable, and evidence-based.
"""
        return self.generate_section("Actionable Recommendations", prompt)