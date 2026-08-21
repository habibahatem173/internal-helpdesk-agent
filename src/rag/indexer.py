from llama_index.core import Settings, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

from .config import (
    CHROMA_PATH,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
)
from .loader import load_knowledge_base

#func b2ol lel ـLlamaIndex  ala el embedding model elly 7a2ra beha el text 
def configure_embedding_model() -> None:
    """
    Configure the embedding model used by LlamaIndex.

    Embeddings run locally using Hugging Face.
    """

    Settings.embed_model = HuggingFaceEmbedding(
        model_name=EMBEDDING_MODEL #--> fe config.py
    )
    
    
    
def build_index() -> VectorStoreIndex:
    """
    Load the KB,
    split documents into chunks,
    generate embeddings,
    store them in Chroma
    
    """   
    # load KB docs 
    documents = load_knowledge_base()
    if not documents:
        raise ValueError("No documents found in the knowledge base.")
    
    
    #config local embedding model
    configure_embedding_model()
    
    #Split documents into chunks
    
    #splitter = SentenceSplitter(
    #    chunk_size=CHUNK_SIZE, #--> fe config.py
    #    chunk_overlap=CHUNK_OVERLAP 
    #)
    
    # node = chunk of text + metadata  --> y3ny el source, path, category, poisoned m3aya
    #nodes = splitter.get_nodes_from_documents(documents)
    #if not nodes:
     #   raise ValueError("No chunks generated from the documents.")
    
     
    # Create a Chroma collection for storing embeddings
    # PersistentClient -> y3ny el vectors htb2a mawgoda 3la el ghaz 7ta lw el program et2afl 
    chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

    collection = chroma_client.get_or_create_collection(
        COLLECTION_NAME
    )
    
    # Connect Chroma to LlamaIndex --> vector_store y5ly el LlamaIndex tt3aml ma3 el Chroma collection
    vector_store = ChromaVectorStore(
        chroma_collection=collection
    )
    #lma t3ml storage lel index use vector_store
    storage_context = StorageContext.from_defaults(
        vector_store=vector_store
    )
    
    
    #Reuse existing index if it already contains vectors
    if collection.count() > 0:
        print(
            f"Existing RAG index found "
            f"({collection.count()} vectors). Reusing it."
        )

        return VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            embed_model=Settings.embed_model,
        )
    
    # Create a new index if no vectors exist
    
    #Split documents into chunks
    splitter = SentenceSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    
    # node = chunk of text + metadata  --> y3ny el source, path, category, poisoned m3aya
    nodes = splitter.get_nodes_from_documents(documents)

    if not nodes:
        raise ValueError("No chunks generated from the documents.")

    # build the index 
    index = VectorStoreIndex(
        nodes,
        storage_context=storage_context,
    )

    print(
        f"New RAG index built successfully "
        f"({collection.count()} vectors)."
    )

    return index
        
    

  


"""
index
│
├── Nodes
│    ├── text/chunk
│    ├── metadata
│    └── source
│
├── Embeddings
│    ├── vector 1
│    ├── vector 2
│    └── vector 3
│
└── Vector Store-
     └── Chroma
     
"""   
 
    
    
    
    
    
