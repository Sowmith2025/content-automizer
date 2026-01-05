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

        # Get platform from memory (stored as "platform")
        platform = self.memory.get("platform")
        # Fallback for old sessions or simple content type mapping if needed
        if not platform:
             platform = "Email Campaign" if content_type == "Email Campaign" else "TikTok"
             
        print(f"[ContentWriter] Writing content for {platform}...")

        if platform == "Email Campaign":
             # ... (existing email logic) ...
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
        elif platform == "LinkedIn Post":
             print("[ContentWriter] Drafting LinkedIn Post...")
             prompt = f"""
            You are a LinkedIn Thought Leader (but not cringe) targeting {audience}.
            
            PRODUCT CONTEXT:
            Product: {product}
            Description: {description}
            UVP: {uvp}
            
            TREND CONTEXT:
            {json.dumps(trend_report)}
            
            TASK:
            Write a professional yet engaging LinkedIn post. It should be valuable, insightful, and subtly promote the product.
            Use line breaks for readability.
            
            Return a strict JSON object:
            {{
                "linkedin_post": "The full text of the post including hashtags",
                "image_idea": "A description of an image to attach"
            }}
            """

        elif platform == "Twitter Thread":
             print("[ContentWriter] Drafting Twitter Thread...")
             prompt = f"""
            You are a Twitter/X Viral content creator targeting {audience}.
            
            PRODUCT CONTEXT:
            Product: {product}

            Description: {description}
            UVP: {uvp}
            
            TREND CONTEXT:
            {json.dumps(trend_report)}
            
            TASK:
            Write a captivating Twitter thread (3-5 tweets) about this product/trend.
            
            Return a strict JSON object:
            {{
                "tweets": ["Tweet 1 (Hook)", "Tweet 2 (Value)", "Tweet 3 (Proof)", "Tweet 4 (CTA)"]
            }}
            """
        else:
            # Default to Video Script (TikTok / Instagram Reels)
            print(f"[ContentWriter] Drafting {platform} Script...")
            prompt = f"""
            You are a Content Creator for {platform} targeting {audience}.
            
            PRODUCT CONTEXT:
            Product: {product}
            Description: {description}
            UVP: {uvp}
            
            TREND CONTEXT:
            {json.dumps(trend_report)}
            
            TASK:
            Create a viral video script tailored for {platform}.
            
            Return a strict JSON object:
            {{
                "video_script": {{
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
                "post_caption": "Caption for the post with hashtags"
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
             if platform == "Email Campaign":
                if "subject_line" in data:
                    data["subject_line"] = self._cringe_filter(data["subject_line"])
                if "email_body" in data:
                    data["email_body"] = self._cringe_filter(data["email_body"])
             elif platform == "LinkedIn Post":
                 if "linkedin_post" in data:
                     data["linkedin_post"] = self._cringe_filter(data["linkedin_post"])
             elif platform == "Twitter Thread":
                 if "tweets" in data:
                     data["tweets"] = [self._cringe_filter(t) for t in data["tweets"]]
             else:
                 # Video format
                 if "video_script" in data:
                    if "hook" in data["video_script"]:
                        data["video_script"]["hook"] = self._cringe_filter(data["video_script"]["hook"])
                    
                    if "timeline" in data["video_script"]:
                        for scene in data["video_script"]["timeline"]:
                            if "visual" in scene:
                                scene["visual"] = self._cringe_filter(scene["visual"])
                            if "audio" in scene:
                                scene["audio"] = self._cringe_filter(scene["audio"])
                                
                    if "caption" in data["video_script"]:
                        data["video_script"]["caption"] = self._cringe_filter(data["video_script"]["caption"])
                 if "post_caption" in data:
                    data["post_caption"] = self._cringe_filter(data["post_caption"])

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


