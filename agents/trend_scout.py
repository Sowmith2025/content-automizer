# agents/trend_scout.py
import json
from google import genai
import os

class TrendScout:
    """
    Agent B: The Trend Scout
    Role: Researches live trends using Gemini 1.5 Flash + Manual Grounding.
    """
    def __init__(self, memory):
        self.memory = memory
        
        if os.getenv("GOOGLE_API_KEY"):
            # Initialize the new GenAI Client
            self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
            self.model_id = 'gemini-2.5-flash'
        else:
            print("[TrendScout] Error: No API Key found.")
            self.client = None

    def run(self):
        query = self.memory.get("search_query")
        description = self.memory.get("product_description")
        uvp = self.memory.get("uvp")
        
        print(f"[TrendScout] Scouting trends for: '{query}'...")
        
        # 1. Perform Real Google Search (Manual Grounding)
        print("[TrendScout] Searching Google (via googlesearch-python)...")
        search_results = []
        try:
            from googlesearch import search
            # Search for recent trends
            for result in search(f"{query} trends 2025", num_results=5, advanced=True):
                 search_results.append(f"Title: {result.title}\nDescription: {result.description}\nURL: {result.url}")
        except ImportError:
            print("[TrendScout] Error: googlesearch-python not installed.")
            return
        except Exception as e:
             print(f"[TrendScout] Search Error: {e}")
        
        search_context = "\n\n".join(search_results)
        if not search_context:
            search_context = "No direct search results found. Use your general knowledge."

        # 2. Generate Report using Gemini
        prompt = f"""
        You are a Trend Scout.
        
        PRODUCT CONTEXT:
        Name: {query}
        Description: {description}
        UVP: {uvp}
        
        REAL SEARCH RESULTS:
        {search_context}
        
        Based on the search results above (and your knowledge), identify HIGHLY SPECIFIC and UNIQUE rising trends for: '{query}'.
        CRITICAL: Do NOT simply return generic "TikTok Trend" or "Upbeat Pop". 
        The trends MUST be tailored to the specific product vibe ("{description}") and its unique value proposition ("{uvp}").
        For example, if it's a cozy coffee, find a "Cozy/Autumn" aesthetic. If it's a tech gadget, find a "Cyberpunk/Clean" aesthetic.
        
        Ensure the "meme_name", "audio_trend", and "visual_aesthetic" are DISTINCT and RELATABLE to this specific product.
        DO NOT REUSE GENERIC OUTPUTS.
        
        Return a strict JSON object:
        {{
            "meme_name": "Name of a specific meme format or visual trend",
            "audio_trend": "Name of a trending song or audio snippet",
            "slang_keywords": ["list", "of", "3", "slang", "words"],
            "visual_aesthetic": "Description of the visual vibe (colors, lighting)",
            "context_summary": "1 sentence explaining why this is trending"
        }}
        """
        
        if not self.client:
             print("[TrendScout] Error: No AI Client initialized.")
             return

        try:
             # New SDK call format
             response = self.client.models.generate_content(
                 model=self.model_id,
                 contents=prompt
             )
             result_text = response.text
             
             # Clean up json
             result_text = result_text.replace("```json", "").replace("```", "")
             data = json.loads(result_text)
            
             self.memory.set("trend_report", data)
             print("[TrendScout] Trend Report Generated.")
             print(json.dumps(data, indent=2))
            
        except Exception as e:
            import traceback
            print(f"[TrendScout] Critical Error during trend analysis: {e}")
            traceback.print_exc()
            self.memory.set("trend_report", None)


