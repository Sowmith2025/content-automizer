# agents/content_writer.py
import json
from google import genai
import os

class ContentWriter:
    """
    Phase 2: Creative Content Generation (Text)
    Uses Gemini (via API Key) to write scripts.
    """
    def __init__(self, memory):
        self.memory = memory
        if os.getenv("GOOGLE_API_KEY"):
             self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
             self.model_id = 'gemini-2.5-flash'
        else:
             self.client = None

    def run(self):
        trend_report = self.memory.get("trend_report")
        product = self.memory.get("search_query")
        description = self.memory.get("product_description")
        uvp = self.memory.get("uvp")
        audience = self.memory.get("target_audience")
        content_type = self.memory.get("content_type")
        
        if not trend_report:
            print("[ContentWriter] No trend report found.")
            return

        print(f"[ContentWriter] Writing scripts for {product}...")

        if content_type == "Email Campaign":
            print("[ContentWriter] Drafting Email Campaign...")
            prompt = f"""
            You are an Email Marketing Specialist targeting {audience}.
            
            PRODUCT CONTEXT:
            Product: {product}
            Description: {description}
            UVP: {uvp}
            
            TREND CONTEXT:
            {json.dumps(trend_report)}
            
            TASK:
            Write a high-converting email campaign that aligns with the trends but focuses on the product UVP.
            
            Return a strict JSON object:
            {{
                "subject_line": "Catchy, click-worthy subject",
                "preheader": "Preview text shown in inbox",
                "email_body": "Main email content (formatted with newlines)",
                "cta_button": "Actionable button text"
            }}
            """
        else:
            print("[ContentWriter] Drafting Social Media Scripts...")
            prompt = f"""
            You are a Gen Z Content Writer. Create creative assets based on this Trend Report:
            {json.dumps(trend_report)}
            
            PRODUCT CONTEXT:
            Product: {product}
            Description: {description}
            UVP: {uvp}
            Target Audience: {audience}
            
            Return a strict JSON object:
            {{
                "tiktok_script": {{
                    "hook": "Visual and Audio instructions for the first 3 seconds",
                    "timeline": [
                        {{
                            "timestamp": "0:00",
                            "visual": "Description of the visual action",
                            "audio": "Audio/SFX/Voiceover"
                        }},
                        {{
                            "timestamp": "0:05",
                            "visual": "Next visual scene",
                            "audio": "Next audio segment"
                        }}
                    ],
                    "caption": "Overlay text for the video",
                    "script_body": "Full script summary (optional)"
                }},
                "instagram_caption": "Caption with emojis and hashtags",
                "twitter_post": "Short punchy tweet"
            }}
            """
        
        if not self.client:
            print("[ContentWriter] Error: No AI Client initialized.")
            return

        try:
             response = self.client.models.generate_content(
                 model=self.model_id,
                 contents=prompt
             )
             result_json = response.text.replace("```json", "").replace("```", "")
             try:
                data = json.loads(result_json)
             except json.JSONDecodeError:
                print("[ContentWriter] JSON Decode Error.")
                self.memory.set("final_output", None)
                return
            
             # Apply cringe filter to all text content
             # Apply cringe filter to all text content
             if content_type == "Email Campaign":
                if "subject_line" in data:
                    data["subject_line"] = self._cringe_filter(data["subject_line"])
                if "email_body" in data:
                    data["email_body"] = self._cringe_filter(data["email_body"])
             else:
                 if "tiktok_script" in data:
                    if "hook" in data["tiktok_script"]:
                        data["tiktok_script"]["hook"] = self._cringe_filter(data["tiktok_script"]["hook"])
                    
                    # Filter timeline if exists
                    if "timeline" in data["tiktok_script"]:
                        for scene in data["tiktok_script"]["timeline"]:
                            if "visual" in scene:
                                scene["visual"] = self._cringe_filter(scene["visual"])
                            if "audio" in scene:
                                scene["audio"] = self._cringe_filter(scene["audio"])
                                
                    if "caption" in data["tiktok_script"]:
                        data["tiktok_script"]["caption"] = self._cringe_filter(data["tiktok_script"]["caption"])
                 if "instagram_caption" in data:
                    data["instagram_caption"] = self._cringe_filter(data["instagram_caption"])
                 if "twitter_post" in data:
                    data["twitter_post"] = self._cringe_filter(data["twitter_post"])

             self.memory.set("final_output", data)
             print("[ContentWriter] Content Generated.")
            
        except Exception as e:
            import traceback
            print(f"[ContentWriter] Critical Error during content generation: {e}")
            traceback.print_exc()
            self.memory.set("final_output", None)
            
    def _cringe_filter(self, text):
        """Applies a 'cringe filter' to the given text."""
        if not text:
            return text
        # Define cringe words and their replacements or just remove them
        cringe_words = {
            "delve": "dive deep",
            "tapestry": "mix",
            "synergy": "collaboration",
            "paradigm": "mindset",
            "leverage": "use",
            "utilize": "use",
            "strategize": "plan",
            "holistic": "complete",
            "innovate": "create new",
            "disrupt": "change",
            "pivot": "change direction",
            "deep dive": "thorough look",
            "bleeding edge": "cutting edge",
            "thought leader": "expert"
        }
        
        filtered_text = text
        for cringe, replacement in cringe_words.items():
            # Use regex to replace whole words, case-insensitive
            import re
            filtered_text = re.sub(r'\b' + re.escape(cringe) + r'\b', replacement, filtered_text, flags=re.IGNORECASE)
        return filtered_text


