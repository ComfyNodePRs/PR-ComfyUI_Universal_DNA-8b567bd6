import os
import json
import random

SCHEMA_DIR = os.path.join(os.path.dirname(__file__), "schemas")

def get_available_schemas():
    if not os.path.exists(SCHEMA_DIR):
        os.makedirs(SCHEMA_DIR)
    files = sorted([f for f in os.listdir(SCHEMA_DIR) if f.endswith(".json")])
    return files if files else ["none_found.json"]

def parse_dna(dna_str):
    genes = {}
    for segment in dna_str.split("|"):
        if ":" in segment:
            locus, alleles = segment.split(":", 1)
            genes[locus.strip()] = alleles.strip()
    return genes

class UniversalDNABreeder:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "schema_file": (get_available_schemas(),),
                "parent_a_dna": ("STRING", {
                    "multiline": False,
                    "default": "WNG:BB|SKN:VV|FNG:VV|ATR:gothic_ember|MUT:none"
                }),
                "parent_b_dna": ("STRING", {
                    "multiline": False,
                    "default": "WNG:FF|SKN:PP|FNG:vv|ATR:ash_cloak|MUT:none"
                }),
                "mutation_rate": ("FLOAT", {
                    "default": 0.10,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01
                }),
                "seed": ("INT", {
                    "default": 42,
                    "min": 0,
                    "max": 2147483647
                }),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("child_dna", "breeding_log")
    FUNCTION = "breed"
    CATEGORY = "ProceduralDNA"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def breed(self, schema_file, parent_a_dna, parent_b_dna, mutation_rate, seed):
        schema_path = os.path.join(SCHEMA_DIR, schema_file)
        if not os.path.exists(schema_path):
            return ("Error: Schema not found", f"Missing JSON schema at {schema_path}")

        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)

        rng = random.Random(seed)
        genes_a = parse_dna(parent_a_dna)
        genes_b = parse_dna(parent_b_dna)

        loci_defs = schema.get("loci", {})
        all_loci = list(loci_defs.keys())

        # Include any extra epistasis trigger loci present in parents or rules
        for rule in schema.get("epistasis_rules", []):
            trig = rule.get("trigger_locus")
            if trig and trig not in all_loci:
                all_loci.append(trig)

        for k in list(genes_a.keys()) + list(genes_b.keys()):
            if k not in all_loci:
                all_loci.append(k)

        child_segments = []
        log_lines = [
            f"=== Breeding Log (Seed: {seed} | Mutation Rate: {int(mutation_rate * 100)}%) ===",
            f"Parent A: {parent_a_dna}",
            f"Parent B: {parent_b_dna}",
            "----------------------------------------"
        ]

        for locus in all_loci:
            config = loci_defs.get(locus, {})
            default_val = config.get("default", "AA")
            val_a = genes_a.get(locus, default_val)
            val_b = genes_b.get(locus, default_val)
            trait_type = config.get("type", "mendelian")

            mutated = False

            # Two-character diploid allele inheritance (Mendelian or Codominant)
            if len(val_a) == 2 and len(val_b) == 2 and trait_type in ("mendelian", "codominant"):
                allele_from_a = rng.choice(list(val_a))
                allele_from_b = rng.choice(list(val_b))
                child_val = f"{allele_from_a}{allele_from_b}"

                # Canonical sorting for codominant lookups (e.g., FB -> BF)
                if trait_type == "codominant" and "alleles" in config:
                    if child_val not in config["alleles"] and child_val[::-1] in config["alleles"]:
                        child_val = child_val[::-1]

                # Point mutation check (flips case on one allele)
                if rng.random() < mutation_rate:
                    idx = rng.randint(0, 1)
                    chars = list(child_val)
                    chars[idx] = chars[idx].swapcase()
                    candidate = "".join(chars)
                    if trait_type == "codominant" and "alleles" in config:
                        if candidate not in config["alleles"] and candidate[::-1] in config["alleles"]:
                            candidate = candidate[::-1]
                    child_val = candidate
                    mutated = True

            # Lookup / categorical traits (e.g., MUT, ATR)
            else:
                child_val = rng.choice([val_a, val_b])
                if rng.random() < mutation_rate and trait_type == "lookup":
                    options = list(config.get("options", {}).keys())
                    non_empty = [o for o in options if o != "none"]
                    pool = non_empty if non_empty else options
                    if pool:
                        child_val = rng.choice(pool)
                        mutated = True

            child_segments.append(f"{locus}:{child_val}")
            mut_tag = " [MUTATED!]" if mutated else ""
            log_lines.append(f"{locus}: {val_a} x {val_b} -> {child_val}{mut_tag}")

        child_dna = "|".join(child_segments)
        log_lines.append("----------------------------------------")
        log_lines.append(f"Child DNA: {child_dna}")

        return (child_dna, "\n".join(log_lines))
