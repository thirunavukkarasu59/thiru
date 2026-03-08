# AI Report Generation Framework

## Purpose
Generate consistent, comprehensive heart rate analysis reports using the Gemini API. This document ensures every report follows the same structure and quality standards.

---

## Report Structure (5-8 Pages)

### Part 1: Human-Readable Summary (Pages 1-2)
**Goal:** Anyone can understand the key findings without technical knowledge.

#### 1.1 Executive Summary
- Brief 2-3 sentence overview of the user's heart health status
- One main takeaway message

#### 1.2 What Your Numbers Mean (Simple Language)
- **Current Heart Rate:** Explain if it's normal, fast, or slow
- **Resting Heart Rate:** What it says about fitness level
- **Stress Level:** Is the user stressed or relaxed?
- **Heart Variability:** Simple explanation (good sign = body is adaptable)

#### 1.3 Key Findings in Everyday Terms
- 3-4 bullet points using simple language
- No medical jargon; use analogies if helpful
- Example: "Your heart is beating like a healthy runner at rest"

#### 1.4 What Should You Do? (Recommendations)
- Simple lifestyle suggestions
- When to see a doctor
- What's normal vs. concerning

---

### Part 2: Technical Analysis (Pages 3-8)
**Goal:** Provide detailed medical/clinical insights for healthcare professionals or informed users.

#### 2.1 Data Overview
- Time period analyzed
- Total data points collected
- Data quality assessment
- Any gaps or issues in data

#### 2.2 Cardiovascular Metrics Analysis
- **Resting Heart Rate (RHR) Analysis:** Detailed assessment
- **Heart Rate Classification:** Bradycardia/Normal/Tachycardia with clinical implications
- **Heart Rate Zone Distribution:** Time spent in different intensity zones
- **Cardiovascular Risk Category:** Risk assessment with supporting evidence

#### 2.3 Autonomic Nervous System Assessment
- **Sympathetic vs. Parasympathetic Balance:** Detailed analysis
- **Heart Rate Variability (HRV):** RMSSD values, what they indicate
- **Temporal Patterns:** How the autonomic system varies throughout the day

#### 2.4 Stress & Recovery Analysis
- **Stress Level Detection:** Based on HRV and RHR patterns
- **Recovery Times:** How quickly heart rate returns to baseline
- **Stress Episodes:** When elevated stress was detected
- **Sleep Quality Indicators:** Night-time heart rate patterns

#### 2.5 Cardiac Workload Assessment
- **Average Cardiac Load:** Daily/hourly breakdown
- **Workload Trends:** Increasing, stable, or improving
- **Fatigue Indicators:** Signs of overtraining or excessive exertion

#### 2.6 Temporal Trends & Patterns
- **Daily Patterns:** Morning, afternoon, evening trends
- **Weekly Patterns:** If available, show consistency
- **Trend Direction:** Improving, stable, or declining
- **Anomalies:** Unusual spikes or drops explained

#### 2.7 Clinical Interpretation
- Comparison to reference ranges
- Individual baseline assessment
- Possible causes for abnormal values
- Clinical significance of findings

#### 2.8 Recommendations Based on Data
- **For General Health:** Exercise, sleep, stress management
- **For Athletes:** Training optimization suggestions
- **For Medical Monitoring:** When to consult healthcare provider
- **Follow-up Actions:** What to monitor going forward

---

## Gemini API Configuration

### Model Selection
- **Use:** `gemini-1.5-flash`
- **Reason:** Free tier, optimized for longer prompts, lower token consumption
- **Max Output:** Configure for ~2000-3000 tokens per section

### Token Management Strategy
- Break report into logical sections
- Generate sections sequentially rather than full report at once
- Use structured prompts to reduce unnecessary verbosity
- Cache instruction prompts if possible

---

## Data Input Format

The report should accept the following data structure:

```json
{
  "user_id": "string",
  "analysis_period": {
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD"
  },
  "heart_rate_data": {
    "current_bpm": number,
    "resting_heart_rate": number,
    "average_bpm": number,
    "min_bpm": number,
    "max_bpm": number,
    "bpm_history": [number]
  },
  "analysis_metrics": {
    "hrv_rmssd": number,
    "stress_level": "string",
    "cardiovascular_risk": "string",
    "heart_rate_classification": "string",
    "autonomic_balance": "string",
    "cardiac_workload": "string",
    "heart_rate_zones": {
      "resting": number,
      "fat_burn": number,
      "aerobic": number,
      "anaerobic": number
    }
  },
  "temporal_trends": {
    "trend_direction": "string",
    "stability": "string",
    "anomalies": [string]
  }
}
```

---

## Quality Checklist

Before finalizing the report:

- [ ] Executive summary is non-technical and clear
- [ ] Part 1 uses short paragraphs (max 5 sentences each)
- [ ] No medical jargon in Part 1
- [ ] Part 2 sections are properly detailed
- [ ] Recommendations are actionable
- [ ] Report length is 5-8 pages
- [ ] All data points are explained
- [ ] No contradictions between sections
- [ ] Professional formatting and organization
- [ ] Timestamp included for data collection period

---

## Output Format

- **File Format:** PDF (using FPDF library)
- **Font:** Clean, readable sans-serif
- **Colors:** Professional color scheme (minimal, accent colors for emphasis)
- **Sections:** Clear headers with visual separation
- **Page Numbers:** Yes, with "Page X of Y"

---

## Compliance Notes

- All recommendations should be general health guidance, not medical advice
- Include disclaimer: "This report is for informational purposes only and should not replace professional medical advice."
- Date the report with generation timestamp
- Include data quality confidence level
