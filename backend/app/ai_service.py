import os, json, base64
from openai import OpenAI

def enabled():
    return bool(os.getenv("OPENAI_API_KEY"))

def recognize_photo(path):
    if not enabled():
        raise RuntimeError("Photo recognition requires OPENAI_API_KEY in your .env file. Typed food analysis works without it.")
    encoded = base64.b64encode(path.read_bytes()).decode()
    mime = "image/png" if path.suffix.lower()==".png" else "image/webp" if path.suffix.lower()==".webp" else "image/jpeg"
    result = OpenAI().chat.completions.create(
        model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"), temperature=0,
        response_format={"type":"json_object"},
        messages=[
            {"role":"system","content":"Identify visible foods. Return JSON keys foods (array of {name, estimated_grams}) and notes. Portion weights are estimates, never claim exact weight. Mention uncertainty."},
            {"role":"user","content":[{"type":"text","text":"Identify the visible foods and estimate portion grams for each."},
             {"type":"image_url","image_url":{"url":f"data:{mime};base64,{encoded}"}}]}
        ])
    return json.loads(result.choices[0].message.content)

def estimate_unknown(name, grams):
    if not enabled(): return None
    result = OpenAI().chat.completions.create(
        model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),temperature=0,
        response_format={"type":"json_object"},
        messages=[
            {"role":"system","content":"Return JSON with category, nutrients object containing calories,protein,carbohydrates,fat,fibre,sugar,saturated_fat,sodium,calcium,iron,potassium,vitamin_c, and note. Estimate values for the requested serving grams. State uncertainty. These are not verified database values."},
            {"role":"user","content":f"Estimate nutrition for {name}, {grams} grams."}
        ])
    return json.loads(result.choices[0].message.content)
