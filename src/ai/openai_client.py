"""
OpenAI Client
Artion Medical - Tender Intelligence System

Wrapper for OpenAI API with retry logic and error handling.
"""

import logging
import json
from typing import Dict, Optional
import os
from openai import OpenAI, RateLimitError, APIError

logger = logging.getLogger(__name__)


class OpenAIClient:
    """Client for OpenAI API interactions."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            raise ValueError("OpenAI API key not provided and OPENAI_API_KEY env var not set")
        
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4"
        self.timeout = 60
        self.max_retries = 3
    
    def classify_tender(self, tender_text: str, categories: list) -> Dict:
        """
        Classify tender into medical categories using AI.
        
        Args:
            tender_text: Tender title and description
            categories: List of possible categories
            
        Returns:
            Classification result with category, confidence, etc.
        """
        try:
            category_list = ", ".join(categories)
            
            prompt = f"""
Analyze the following medical tender and classify it.

Tender:
{tender_text}

Categories to classify into:
{category_list}
5. Other/Not Medical

Respond in JSON format:
{{
  "primary_category": "string",
  "secondary_categories": ["string"],
  "relevance_score": 0.0-1.0,
  "key_products": ["string"],
  "confidence": 0.0-1.0,
  "reasoning": "string"
}}

Be strict: only classify as medical if clearly relevant to the categories.
Confidence 0.0 = not medical, 1.0 = definitely medical.
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a medical procurement expert. Classify tenders accurately."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            logger.debug(f"Tender classified: {result.get('primary_category')} (confidence: {result.get('confidence')})")
            
            return result
            
        except RateLimitError as e:
            logger.warning("Rate limit exceeded, retrying...")
            # Implement retry with backoff
            return self._retry_with_backoff(lambda: self.classify_tender(tender_text, categories))
        
        except APIError as e:
            logger.error(f"OpenAI API error: {e}")
            return {
                "primary_category": "Error",
                "confidence": 0,
                "error": str(e)
            }
    
    def summarize_pdf(self, pdf_text: str) -> Dict:
        """
        Summarize PDF content using AI.
        
        Args:
            pdf_text: Extracted text from PDF (first ~2000 chars)
            
        Returns:
            Summary with key points
        """
        try:
            prompt = f"""
Summarize the following tender PDF in 150-200 words.
Focus on: products, specifications, quantities, deadlines, evaluation criteria.

PDF Text:
{pdf_text[:2000]}

Respond in JSON:
{{
  "summary": "string",
  "key_specs": ["string"],
  "quantities": ["string"],
  "evaluation_criteria": ["string"],
  "important_dates": ["string"]
}}
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert in medical procurement documents."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            logger.debug(f"PDF summarized: {len(result.get('summary', ''))} characters")
            
            return result
            
        except Exception as e:
            logger.error(f"Error summarizing PDF: {e}")
            return {"summary": "Error processing PDF", "error": str(e)}
    
    def generate_strategy(self, analysis_data: Dict) -> Dict:
        """
        Generate strategic recommendations using AI.
        
        Args:
            analysis_data: Hospital analysis, competitor data, trends
            
        Returns:
            Strategic recommendations
        """
        try:
            prompt = f"""
Based on Artion Medical's market data, generate 5 strategic recommendations.

Data:
- Top competitors: {analysis_data.get('competitors', [])}
- Weak hospital zones: {analysis_data.get('weak_hospitals', [])}
- Category trends: {analysis_data.get('category_trends', {})}
- Recent contract losses: {analysis_data.get('recent_losses', [])}
- Market gaps: {analysis_data.get('market_gaps', [])}

Respond in JSON:
{{
  "recommendations": [
    {{
      "rank": 1-5,
      "target": "Hospital Name",
      "opportunity": "string",
      "estimated_value": "€ amount",
      "competitor": "Competitor Name",
      "action_items": ["string"],
      "urgency": "High/Medium/Low"
    }}
  ],
  "market_insights": ["string"],
  "risk_factors": ["string"]
}}
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a strategic business advisor for medical device sales."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,  # Higher temp for creative strategy
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            logger.debug(f"Generated {len(result.get('recommendations', []))} strategic recommendations")
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating strategy: {e}")
            return {"recommendations": [], "error": str(e)}
    
    def _retry_with_backoff(self, func, max_retries: int = 3):
        """Retry function with exponential backoff."""
        import time
        
        for attempt in range(max_retries):
            try:
                return func()
            except RateLimitError:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.warning(f"Rate limit, waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    raise
