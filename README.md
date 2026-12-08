# ComfyUI Universal DNA (`ComfyUI_Universal_DNA`)

Procedural genetics, Mendelian/Codominant trait breeding, AI schema generation, and Image-to-DNA reverse-engineering nodes for ComfyUI—built for deterministic RPG asset generation and 3D meshing (TRELLIS.2).

Buy me a coffee [![Support SypherVos on Ko-fi](https://ko-fi.com/syphervos)](https://ko-fi.com/syphervos)

## Included Nodes
* **Universal DNA Sequence Decoder:** Turns `LOCUS:ALLELE` strings into deterministic prompts and locked seeds (`3D Asset (TRELLIS)` and `Scene / Art Mode`).
* **Universal DNA Sequence Breeder:** Cross-breeds two parent DNA strings using Punnett-square inheritance, codominant hybrid blending, mutation rates, and recessive epistasis overrides.
* **Universal DNA Schema Builder:** Uses a local LLM (LM Studio / OpenAI-compatible API) to invent new `.json` genetic schemas from plain English.
* **Image to DNA Genome Allocator:** Scans any input image (with optional Florence-2 captioning), auto-detects the matching schema, and outputs a breedable DNA string.

* Sample workflow included

## Installation
1. Clone into your `ComfyUI/custom_nodes/` folder:
   ```bash
   git clone https://github.com/Syphervos/ComfyUI_Universal_DNA.git