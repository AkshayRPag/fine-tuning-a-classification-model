"""Score a local Ollama model on YOUR OWN held-out reviews.
Input:  a JSONL file, one object per line: {"text": "<review>", "gold": {"primary": "...", "status": "...", ...}}
Usage:  python evaluate.py heldout.jsonl system_prompt.txt llama31-tagger-ft2
No schema constraint is sent (the model was trained to write the JSON itself), temperature 0.
"""
import json, sys, time, urllib.request

KEYS = ["tone", "meant", "review_type", "not_recommend", "language", "meaning", "primary", "secondary", "priority", "controllability",
        "status", "host_handling", "watch", "primary_quote", "secondary_quote", "handling_quote", "also_mentioned"]
SCORED = ["review_type", "primary", "secondary", "priority", "controllability", "status", "host_handling", "watch", "meant", "tone"]
data, prompt_file, model = sys.argv[1], sys.argv[2], sys.argv[3]
SYSTEM = open(prompt_file, encoding="utf-8").read().strip()

def tag(text):
    body = {"model": model, "stream": False, "options": {"temperature": 0, "seed": 0, "num_ctx": 4096, "num_predict": 700},
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "Review:\n" + text}]}
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    out = json.load(urllib.request.urlopen(req, timeout=900))["message"]["content"]
    try:
        obj = json.loads(out)
        return obj if isinstance(obj, dict) and all(k in obj for k in KEYS) else None
    except Exception:
        return None

rows = [json.loads(l) for l in open(data, encoding="utf-8")]
ok = {k: 0 for k in SCORED}; valid = 0; t0 = time.time(); invented = praise = 0
for r in rows:
    f = tag(r["text"])
    if f is None:
        continue
    valid += 1
    for k in SCORED:
        ok[k] += f[k] == r["gold"].get(k)
    if r["gold"].get("primary") == "none":
        praise += 1; invented += f["primary"] != "none"      # an issue invented on a praise review
print(f"{valid}/{len(rows)} valid JSON, {(time.time() - t0) / len(rows):.1f}s per review")
for k in SCORED:
    print(f"{k:<16}{100 * ok[k] / max(valid, 1):5.0f}%")
print(f"issues invented on praise reviews: {invented} of {praise}")
