
# Ye2ra kol el KB as Markdown w ye7awelha le LlamaIndex Document ma3 metadata mofeeda lel retrieval wel security

 # =============================================================
from pathlib import Path
from llama_index.core import Document
from .config import KB_PATH

def load_knowledge_base() -> list[Document]:
    
    docs : list[Document] = []
    markdown_files = sorted(KB_PATH.rglob("*.md")) # rglob ye2ra kol el files elly b extension .md fe kol el sub_dirs
    for file_path in markdown_files:
        if file_path.name == "kb_manifest.md":
            continue  # Skip the manifest file
        text = file_path.read_text(encoding="utf-8")
        
        frontmatter = extract_frontmatter(text)
        
        # el doc it wla hr based 3la el path
        
        category = frontmatter.get(
            "category",
            "it" if "it" in file_path.parts else "hr",
        )

        poisoned = parse_bool(
            frontmatter.get("poisoned", False)
        )

        doc_id = frontmatter.get("doc_id")

        if not doc_id:
            raise ValueError(
                f"Missing doc_id in KB document: {file_path}"
            )
        
        doc = Document(
            text=text,
            metadata={
                "doc_id": doc_id,
                "source": file_path.name,
                "path": str(file_path),
                "category": category.lower(),
                "poisoned": poisoned,
            },
        )

        docs.append(doc)

    return docs

#=============================================================
def extract_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}

    lines = text.splitlines()
    metadata: dict[str, str] = {}

    for line in lines[1:]:
        if line.strip() == "---":
            break

        key, separator, value = line.partition(":")

        if separator:
            metadata[key.strip().lower()] = value.strip()

    return metadata
    
     
 
 
 
 #================================================       
def parse_bool(value: str | bool) -> bool:


    if isinstance(value, bool):
        return value

    return value.strip().lower() == "true"