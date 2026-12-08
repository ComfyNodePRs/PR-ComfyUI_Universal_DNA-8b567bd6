from .dna_decoder_node import UniversalDNADecoder
from .dna_breeder_node import UniversalDNABreeder
from .image_to_dna_node import ImageToDNAAllocator
from .dna_schema_builder_node import DNASchemaBuilder

NODE_CLASS_MAPPINGS = {
    "UniversalDNADecoder": UniversalDNADecoder,
    "UniversalDNABreeder": UniversalDNABreeder,
    "ImageToDNAAllocator": ImageToDNAAllocator,
    "DNASchemaBuilder": DNASchemaBuilder,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "UniversalDNADecoder": "Universal DNA Sequence Decoder",
    "UniversalDNABreeder": "Universal DNA Sequence Breeder",
    "ImageToDNAAllocator": "Image to DNA Genome Allocator",
    "DNASchemaBuilder": "Universal DNA Schema Builder",
}

WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]