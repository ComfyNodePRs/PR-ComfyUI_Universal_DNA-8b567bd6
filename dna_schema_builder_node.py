import os
import re
import json
import urllib.request
import urllib.error

SCHEMA_DIR = os.path.join(os.path.dirname(__file__), "schemas")

SYSTEM_PROMPT = """You are a procedural genetics schema architect for ComfyUI.
Output ONLY valid raw JSON (no markdown fences, no commentary, no explanations).
Follow this exact structure and rules:
{
  "schema_name": "Human Readable Title",
  "base_subject": "core subject noun phrase (e.g. steampunk cyber-insect creature)",
  "style_prefix": "photorealistic concept art of a",
  "style_suffix": "dramatic rim lighting, intricate mechanical and organic textures, sharp focus, 8k resolution",
  "negative_prompt": "cartoon, anime, blurry, deformed, extra limbs, text, watermark, cropped, low quality",
  "epistasis_rules": [
    {
      "trigger_locus": "EPI",
      "trigger_genotype": "zz",
      "masks_loci": ["LOC2", "LOC3"],
      "forced_prompt": "dramatic full-body override visual state when zz triggers"
    }
  ],
  "loci": {
    "LOC1": {
      "type": "codominant",
      "default": "AB",
      "alleles": {
        "AA": "pure trait A visual description",
        "BB": "pure trait B visual description",
        "AB": "blended codominant hybrid of trait A and trait B visual description"
      }
    },
    "LOC2": {
      "type": "mendelian",
      "default": "Dd",
      "dominant_allele": "D",
      "dominant_label": "Short Dominant Name",
      "dominant_prompt": "concrete visual description for dominant trait",
      "recessive_label": "Short Recessive Name",
      "recessive_prompt": "concrete visual description for recessive trait"
    },
    "LOC3": {
      "type": "lookup",
      "default": "none",
      "options": {
        "none": "",
        "opt_one": "concrete visual accessory or mutation 1",
        "opt_two": "concrete visual accessory or mutation 2",
        "opt_three": "concrete visual accessory or mutation 3"
      }
    }
  }
}

Strict Rules:
1. Create the exact number of loci requested by the user using 3-to-4 uppercase letter codes (e.g., WNG, SHL, CORE, WPN, MUT).
2. Include at least one 'codominant' locus (with AA, BB, and AB hybrid blend), one 'mendelian' locus, and one 'lookup' locus with a "none": "" option.
3. Make every prompt string strictly concrete, physical, and visual—never abstract.
4. Ensure 'masks_loci' in 'epistasis_rules' only references real locus codes defined in 'loci'."""


def sanitize_filename(name: str) -> str:
    base = re.sub(r"\.json$", "", name.strip(), flags=re.IGNORECASE)
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", base.lower()).strip("_")
    if not clean:
        clean = "custom_theme"
    return f"{clean}.json"


def extract_json_object(raw_text: str) -> dict:
    # Strip <think>...</think> or <thought>...</thought> blocks if reasoning/thinking is enabled
    cleaned = re.sub(r"<(?:think|thought)>.*?</(?:think|thought)>", "", raw_text, flags=re.DOTALL | re.IGNORECASE).strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"LLM response truncated or missing a valid JSON object:\n{cleaned[:1000]}")

    return json.loads(cleaned[start:end + 1])


def build_starter_dna(schema: dict) -> str:
    segments = []
    for locus, cfg in schema.get("loci", {}).items():
        default_val = cfg.get("default", "")
        if not default_val:
            t = cfg.get("type", "mendelian")
            if t == "codominant":
                keys = list(cfg.get("alleles", {}).keys())
                default_val = keys[-1] if keys else "AA"
            elif t == "mendelian":
                dom = cfg.get("dominant_allele", "A")
                default_val = f"{dom}{dom.lower()}"
            elif t == "lookup":
                opts = list(cfg.get("options", {}).keys())
                default_val = opts[0] if opts else "none"
        segments.append(f"{locus}:{default_val}")
    return "|".join(segments)


def normalize_api_url(url: str) -> str:
    u = url.strip().rstrip("/")
    if not u.endswith("/chat/completions"):
        if u.endswith("/v1"):
            u += "/chat/completions"
        else:
            u += "/v1/chat/completions"
    return u


class DNASchemaBuilder:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "schema_filename": ("STRING", {
                    "multiline": False,
                    "default": "cyber_insects.json"
                }),
                "theme_description": ("STRING", {
                    "multiline": True,
                    "default": "Steampunk cyber-insects with brass clockwork carapaces, glowing neon plasma wings, and alchemical acid stingers"
                }),
                "num_loci": ("INT", {
                    "default": 5,
                    "min": 3,
                    "max": 10
                }),
                "asset_framing": (["Character / Creature Portrait", "Isolated 3D Asset (TRELLIS.2)"],),
                "api_url": ("STRING", {
                    "multiline": False,
                    "default": "http://127.0.0"
                }),
                "model_name": ("STRING", {
                    "multiline": False,
                    "default": "google/gemma-4-12b-qat"
                }),
                "temperature": ("FLOAT", {
                    "default": 0.4,
                    "min": 0.0,
                    "max": 1.5,
                    "step": 0.05
                }),
                "seed": ("INT", {
                    "default": 42,
                    "min": 0,
                    "max": 2147483647
                }),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("saved_schema_file", "starter_dna", "generated_json_preview")
    FUNCTION = "build_schema"
    CATEGORY = "ProceduralDNA"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def build_schema(self, schema_filename, theme_description, num_loci, asset_framing, api_url, model_name, temperature, seed):
        if not os.path.exists(SCHEMA_DIR):
            os.makedirs(SCHEMA_DIR)

        endpoint = normalize_api_url(api_url)

        framing_instruction = (
            "Frame style_prefix and style_suffix for a single isolated 3D game asset on a solid neutral light-gray background with even studio lighting and no ground/base."
            if "3D" in asset_framing
            else "Frame style_prefix and style_suffix for photorealistic dark-fantasy/sci-fi concept art with dramatic rim lighting and atmospheric depth."
        )

        # Fold instructions directly into a single user message so Gemma & strict chat templates never reject 'system' role
        combined_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"--- TASK ---\n"
            f"Create a procedural DNA JSON schema for this theme: {theme_description.strip()}\n"
            f"Number of gene loci required: {num_loci}\n"
            f"{framing_instruction}"
        )

        payload = {
            "model": model_name,
            "messages": [
                {"role": "user", "content": combined_prompt}
            ],
            "temperature": temperature,
            "max_tokens": 16384,
            "seed": seed,
            "stream": False
        }

        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            return ("ERROR", "", f"HTTP {e.code} from {endpoint}:\n{body}")
        except urllib.error.URLError as e:
            return ("ERROR", "", f"Connection Error to {endpoint}: {e}")
        except Exception as e:
            return ("ERROR", "", f"Request Failed ({endpoint}): {e}")

        try:
            raw_content = resp_data["choices"][0]["message"]["content"]
            schema_obj = extract_json_object(raw_content)

            if "loci" not in schema_obj or not isinstance(schema_obj["loci"], dict) or not schema_obj["loci"]:
                raise ValueError("Generated JSON is missing a valid 'loci' dictionary.")

            safe_name = sanitize_filename(schema_filename)
            out_path = os.path.join(SCHEMA_DIR, safe_name)
            formatted_json = json.dumps(schema_obj, indent=2, ensure_ascii=False)

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(formatted_json)

            starter_dna = build_starter_dna(schema_obj)
            return (safe_name, starter_dna, formatted_json)

        except Exception as e:
            return ("ERROR", "", f"Schema Parse/Validation Failed: {e}\n\nRaw LLM Output:\n{json.dumps(resp_data, indent=2)}")
