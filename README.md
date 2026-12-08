# ComfyUI Universal DNA (`ComfyUI_Universal_DNA`)

Procedural genetics, Mendelian/Codominant trait breeding, AI schema generation, and Image-to-DNA reverse-engineering nodes for ComfyUI—built for deterministic RPG asset generation and 3D meshing (TRELLIS.2).

Buy me a coffee [![Support SypherVos on Ko-fi](https://ko-fi.com/syphervos)](https://ko-fi.com/syphervos)

## Included Nodes
* **Universal DNA Sequence Decoder:** Turns `LOCUS:ALLELE` strings into deterministic prompts and locked seeds (`3D Asset (TRELLIS)` and `Scene / Art Mode`).
<img width="971" height="412" alt="Universal decoder" src="https://github.com/user-attachments/assets/33a7bac2-ce4c-455e-b071-8656282fbeb8" />


* **Universal DNA Sequence Breeder:** Cross-breeds two parent DNA strings using Punnett-square inheritance, codominant hybrid blending, mutation rates, and recessive epistasis overrides.
<img width="814" height="264" alt="breeder" src="https://github.com/user-attachments/assets/f0bc545f-aee5-497c-9570-e4ded06e5268" />


* **Universal DNA Schema Builder:** Uses a local LLM (LM Studio / OpenAI-compatible API) to invent new `.json` genetic schemas from plain English.
<img width="594" height="528" alt="builder" src="https://github.com/user-attachments/assets/9a4d62f2-de6a-4f25-80ff-9ce4d9eaf446" />


* **Image to DNA Genome Allocator:** Scans any input image (with optional Florence-2 captioning), auto-detects the matching schema, and outputs a breedable DNA string.
<img width="884" height="597" alt="allocator" src="https://github.com/user-attachments/assets/c87f11ca-1c86-4b5c-b1b6-ed8dfd2008e6" />

* Sample images
<img width="256" height="256" alt="ComfyUI_00517_" src="https://github.com/user-attachments/assets/889e0b89-c8c8-4dbd-965e-fc3c642c6c2b" />
<img width="256" height="256" alt="ComfyUI_00510_" src="https://github.com/user-attachments/assets/6d44e72d-7d60-4fcf-904d-6eb05e9a073c" />
<img width="192" height="366" alt="ComfyUI_00562_" src="https://github.com/user-attachments/assets/32909331-98ab-48af-b28a-741318d82ab5" />
<img width="256" height="256" alt="ComfyUI_00466_" src="https://github.com/user-attachments/assets/6be6b32b-10ed-45cd-af15-9cfd7d5899cc" />
<img width="192" height="366" alt="ComfyUI_00572_" src="https://github.com/user-attachments/assets/93d0ad93-0f34-4857-9d63-4470091273ce" />
<img width="256" height="256" alt="ComfyUI_00521_" src="https://github.com/user-attachments/assets/1a0fe46b-4715-4b88-8285-2163ecf22ff5" />
<img width="256" height="256" alt="ComfyUI_00480_" src="https://github.com/user-attachments/assets/8c1697dc-df07-42b2-a6d9-a49da3682dc5" />
<img width="256" height="256" alt="ComfyUI_00390_" src="https://github.com/user-attachments/assets/6093951e-fc13-4003-8a39-7a8f1f3d8fda" />
<img width="192" height="366" alt="ComfyUI_00576_" src="https://github.com/user-attachments/assets/c54a8cb1-015e-48d7-9a4c-3b3ff6bc564f" />
<img width="256" height="256" alt="ComfyUI_00593_" src="https://github.com/user-attachments/assets/6e990419-b572-4b03-95df-73aa6904ed21" />
<img width="256" height="256" alt="ComfyUI_00417_" src="https://github.com/user-attachments/assets/01b728c0-171c-4de9-ac0f-ca711d398e0f" />
<img width="256" height="256" alt="ComfyUI_00465_" src="https://github.com/user-attachments/assets/098afd40-c46c-4564-b3b7-e0830aac0479" />
<img width="256" height="256" alt="ComfyUI_00484_" src="https://github.com/user-attachments/assets/15cc2371-526b-48a5-881d-3ad94c02938f" />
<img width="256" height="256" alt="ComfyUI_00491_" src="https://github.com/user-attachments/assets/491a6f59-a78e-49c0-8c1f-07c44d9d8ebd" />



* Sample workflow included

## Installation
1. Clone into your `ComfyUI/custom_nodes/` folder:
   ```bash
   git clone https://github.com/Syphervos/ComfyUI_Universal_DNA.git
