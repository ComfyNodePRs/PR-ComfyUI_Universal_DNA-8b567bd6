import os
import re
import json
import random

SCHEMA_DIR = os.path.join(os.path.dirname(__file__), "schemas")

TRANSLUCENT_KEYWORDS = (
    "smoke", "shadow", "mist", "fog", "ethereal", "spectral",
    "ghost", "translucent", "wisp", "vapor", "dissolv", "swarm"
)

NON_HUMANOID_KEYWORDS = (
    "plant", "flora", "tree", "flower", "botanical", "fungus", "mushroom",
    "insect", "beetle", "wasp", "spider", "arachnid", "beast", "dragon",
    "quadruped", "animal", "vehicle", "weapon", "mech", "artifact", "relic",
    "armor", "chest", "bottle", "potion", "talisman", "ring", "scroll"
)

def get_available_schemas():
    if not os.path.exists(SCHEMA_DIR):
        os.makedirs(SCHEMA_DIR)
    files = sorted([f for f in os.listdir(SCHEMA_DIR) if f.endswith(".json")])
    return files if files else ["none_found.json"]

def sanitize_trait_for_3d(text: str) -> str:
    """Converts gaseous/fire/smoke language into solid sculpted materials for clean 3D mesh generation."""
    cleaned = re.sub(
        r"\b(surrounded by|shrouded in|wreath(?:ed)? in|emitting|venting|exhausting|dripping|leaking|oozing|floating|trailing|billowing)\s+[^,]+",
        "",
        text,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\b[\w-]+-(?:venting|emitting|dripping)\b", "", cleaned, flags=re.IGNORECASE)
    replacements = [
        (r"\b(black\s+)?smoke\b|\bsteam\b|\bexhaust\b", "matte obsidian stone"),
        (r"\b(wispy\s+)?flames?\b|\bfire\b", "carved amber crystal"),
        (r"\bembers?\b|\bmagma\b|\blava\b", "inlaid glowing orange mineral"),
        (r"\bshadowy?\b|\bshadow\b", "dark matte slate"),
        (r"\bmist\b|\bfog\b|\bvapor\b", "frosted mineral"),
        (r"\bgossamer\b|\btranslucent\b|\btransparent\b", "iridescent chitinous"),
        (r"\bfloating\s+halo\b|\bhalo\b", "ornate metallic crown"),
    ]
    for pattern, repl in replacements:
        cleaned = re.sub(pattern, repl, cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" ,")
    return cleaned

def generate_random_dna_from_schema(schema: dict, seed: int) -> str:
    rng = random.Random(seed)
    segments = []

    for locus, config in schema.get("loci", {}).items():
        trait_type = config.get("type", "mendelian")

        if trait_type == "mendelian":
            dom = config.get("dominant_allele", "A")
            rec = dom.lower() if dom.isupper() else dom.upper()
            pair = f"{rng.choice([dom, rec])}{rng.choice([dom, rec])}"
            if pair == f"{rec}{dom}":
                pair = f"{dom}{rec}"
            segments.append(f"{locus}:{pair}")

        elif trait_type == "codominant":
            alleles_list = list(config.get("alleles", {}).keys())
            if alleles_list:
                segments.append(f"{locus}:{rng.choice(alleles_list)}")
            else:
                segments.append(f"{locus}:{config.get('default', 'AA')}")

        elif trait_type == "lookup":
            options_list = list(config.get("options", {}).keys())
            if options_list:
                segments.append(f"{locus}:{rng.choice(options_list)}")
            else:
                segments.append(f"{locus}:{config.get('default', 'none')}")

    for rule in schema.get("epistasis_rules", []):
        trig_locus = rule.get("trigger_locus")
        trig_geno = rule.get("trigger_genotype", "zz")
        if trig_locus and not any(s.startswith(f"{trig_locus}:") for s in segments):
            if rng.random() < 0.15:
                segments.append(f"{trig_locus}:{trig_geno}")
            else:
                dom = trig_geno[0].swapcase() if trig_geno else "Z"
                rec = dom.lower()
                segments.append(f"{trig_locus}:{dom}{rec}")

    return "|".join(segments)

class UniversalDNADecoder:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "schema_file": (get_available_schemas(),),
                "render_mode": (["3D Asset (TRELLIS)", "Scene / Art Mode"],),
                "random_sequence": ("BOOLEAN", {"default": False, "label_on": "Random ON", "label_off": "Manual / Slotted"}),
                "random_seed": ("INT", {"default": 0, "min": 0, "max": 2147483647}),
                "dna_sequence": ("STRING", {
                    "multiline": False,
                    "default": "STM:Ww|LEAF:ss|PIG:Bb|EPI:Mm|MUT:cryo"
                }),
                "override_subject": ("STRING", {
                    "multiline": False,
                    "default": ""
                }),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "INT", "STRING", "STRING")
    RETURN_NAMES = ("positive_prompt", "negative_prompt", "genetic_seed", "decoded_summary", "active_dna")
    FUNCTION = "decode"
    CATEGORY = "ProceduralDNA"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def decode(self, schema_file, render_mode, random_sequence, random_seed, dna_sequence, override_subject):
        schema_path = os.path.join(SCHEMA_DIR, schema_file)
        if not os.path.exists(schema_path):
            return ("Error: Schema not found", "", 0, f"Missing JSON schema at {schema_path}", "")

        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)

        is_3d_mode = (render_mode == "3D Asset (TRELLIS)")
        subject = override_subject.strip() if override_subject.strip() else schema.get("base_subject", "3D game asset")
        subj_lower = subject.lower()

        is_plant = any(kw in subj_lower for kw in ("plant", "flora", "tree", "flower", "botanical", "fungus", "mushroom"))
        is_non_humanoid = is_plant or any(kw in subj_lower for kw in NON_HUMANOID_KEYWORDS)

        if random_sequence:
            active_dna = generate_random_dna_from_schema(schema, random_seed)
        else:
            active_dna = dna_sequence.strip()

        genes = {}
        for segment in active_dna.split("|"):
            if ":" in segment:
                locus, alleles = segment.split(":", 1)
                genes[locus.strip()] = alleles.strip()

        masked_loci = set()
        epistasis_overrides = []
        mode_tag = f"RANDOM (Seed {random_seed})" if random_sequence else "MANUAL / BREEDER"
        summary_lines = [
            f"Schema: {schema.get('schema_name', schema_file)} [{render_mode} | {mode_tag}]",
            f"Active DNA: {active_dna}"
        ]

        for rule in schema.get("epistasis_rules", []):
            if genes.get(rule["trigger_locus"]) == rule["trigger_genotype"]:
                forced = rule.get("forced_prompt", "")
                if is_3d_mode and any(kw in forced.lower() for kw in TRANSLUCENT_KEYWORDS):
                    summary_lines.append(
                        f"EPISTASIS ({rule['trigger_locus']}:{rule['trigger_genotype']}): [SKIPPED IN 3D MODE — NON-SOLID MESH]"
                    )
                    continue
                for target in rule.get("masks_loci", []):
                    masked_loci.add(target)
                if forced:
                    epistasis_overrides.append(forced)
                    summary_lines.append(f"EPISTASIS ({rule['trigger_locus']}:{rule['trigger_genotype']}): {forced}")

        active_traits = []

        for locus, config in schema.get("loci", {}).items():
            if locus in masked_loci:
                summary_lines.append(f"{locus}: [MASKED BY EPISTASIS]")
                continue

            raw_val = genes.get(locus, config.get("default", ""))
            trait_type = config.get("type", "mendelian")

            if trait_type == "mendelian":
                dom_char = config["dominant_allele"]
                if dom_char in raw_val:
                    desc = config["dominant_prompt"]
                    label = config.get("dominant_label", "Dominant")
                else:
                    desc = config["recessive_prompt"]
                    label = config.get("recessive_label", "Recessive")
                if is_3d_mode:
                    desc = sanitize_trait_for_3d(desc)
                active_traits.append(desc)
                summary_lines.append(f"{locus} ({raw_val}): {label}")

            elif trait_type == "codominant":
                alleles_map = config.get("alleles", {})
                rev_val = raw_val[::-1] if len(raw_val) == 2 else raw_val
                desc = alleles_map.get(raw_val) or alleles_map.get(rev_val, "")
                if desc:
                    if is_3d_mode:
                        desc = sanitize_trait_for_3d(desc)
                    active_traits.append(desc)
                    summary_lines.append(f"{locus} ({raw_val}): {desc}")

            elif trait_type == "lookup":
                options = config.get("options", {})
                desc = options.get(raw_val, "")

                is_attire_locus = (not is_non_humanoid) and (
                    locus.upper() in ("ATR", "ATTIRE", "ARMOR", "ARM", "CLT", "CLOTH", "OUTFIT", "GEAR")
                    or any(k in " ".join(options.values()).lower() for k in ("armor", "cloak", "robe", "tunic", "silk", "garment"))
                )

                if is_attire_locus and not desc:
                    desc = "wearing fitted dark charcoal leather tunic, utility belt, and trousers"
                    summary_lines.append(f"{locus} ({raw_val}): [DEFAULT BASE ATTIRE] {desc}")
                elif desc:
                    if is_3d_mode:
                        desc = sanitize_trait_for_3d(desc)
                    summary_lines.append(f"{locus} ({raw_val}): {desc}")

                if desc:
                    active_traits.append(desc)

        all_descriptors = epistasis_overrides + active_traits
        base_neg = schema.get("negative_prompt", "text, watermark, multiple objects, cropped, low quality")

        if is_plant:
            pose_phrase = (
                "zoomed-out full view, entire plant from exposed root base at bottom to top blossom tip "
                "completely visible inside frame with generous margins on all four sides"
            )
        elif is_non_humanoid:
            pose_phrase = (
                "zoomed-out wide-shot side-three-quarter view, natural anatomical stance, "
                "entire specimen completely visible inside frame from head to tail with wide margins on all sides"
            )
        else:
            pose_phrase = (
                "standing in a balanced neutral A-pose, full-body view from head to toe completely visible inside frame with clean margins"
                if is_3d_mode else
                "wide full-body action stance from head to toe completely visible inside frame with generous margins"
            )

        if is_3d_mode:
            style_prefix = "3D game asset render of a single isolated"
            style_suffix = (
                f"{pose_phrase}, "
                "solid uniform neutral mid-gray background, even diffuse studio lighting, "
                "solid opaque sculpted geometry, no ground plane, no floor, no smoke, no floating particles, sharp clean silhouette"
            )
            negative_prompt = (
                f"{base_neg}, humanoid, biped, human body, close-up, portrait, cropped limbs, cropped wings, cut off at bottom, "
                "dark background, black background, scenery, environment, floor, pedestal, "
                "smoke, fog, mist, steam, floating sparks, fire embers, flames, lens flare, dramatic shadow cast"
            ) if is_non_humanoid else (
                f"{base_neg}, nude, naked, topless, close-up, portrait, cropped limbs, cropped wings, cut off at bottom, "
                "dark background, black background, scenery, environment, floor, pedestal, "
                "smoke, fog, mist, steam, floating sparks, fire embers, flames, lens flare, dramatic shadow cast"
            )
        else:
            style_prefix = "distant establishing wide-angle landscape shot, tiny full-body"
            style_suffix = (
                f"{pose_phrase}, "
                "rich atmospheric environment, dramatic rim lighting, volumetric depth, intricate textures, 8k resolution"
            )
            negative_prompt = (
                f"{base_neg}, humanoid, biped, human torso, standing upright on two legs, "
                "close-up, extreme close-up, macro portrait, headshot, face only, "
                "cropped limbs, cropped wings, cut off at edges, out of frame"
            ) if is_non_humanoid else (
                f"{base_neg}, close-up, extreme close-up, macro portrait, headshot, face only, "
                "cropped limbs, cropped wings, cut off at edges, out of frame"
            )

        positive_prompt = f"{style_prefix} {subject}, {', '.join(all_descriptors)}, {style_suffix}"

        seed_source = f"{schema_file}::{render_mode}::{active_dna}"
        genetic_seed = abs(hash(seed_source)) % (2**31)

        return (positive_prompt, negative_prompt, genetic_seed, "\n".join(summary_lines), active_dna)