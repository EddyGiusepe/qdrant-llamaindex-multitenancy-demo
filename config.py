import os

from dotenv import find_dotenv, load_dotenv
from qdrant_client import models

_ = load_dotenv(find_dotenv()) # read local .env file

HF_TOKEN = os.environ['HF_TOKEN']

# ---------------------------------------------------------------------------
# Qdrant connection
# ---------------------------------------------------------------------------

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")  # None for local/unsecured

COLLECTION = "sec10k_multitenant_demo"

# ---------------------------------------------------------------------------
# Ollama models
# ---------------------------------------------------------------------------

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

EMBED_MODEL_NAME = "embeddinggemma:latest"
EMBED_DIM = 768  # fixed dimensionality of embeddinggemma:latest

LLM_MODEL_NAME = "gemma3:latest"

# ---------------------------------------------------------------------------
# Dual-vector schema names (dense + sparse)
# ---------------------------------------------------------------------------

DENSE_VECTOR_NAME = "dense"
SPARSE_VECTOR_NAME = "sparse"
SPARSE_MODEL_NAME = "Qdrant/bm25"

DENSE_CONFIG = models.VectorParams(
    size=EMBED_DIM,
    distance=models.Distance.COSINE,
)

SPARSE_CONFIG = models.SparseVectorParams(
    index=models.SparseIndexParams(on_disk=False)
)

# ---------------------------------------------------------------------------
# Tenants (one per company) and sharding
# ---------------------------------------------------------------------------

TENANTS = ["honeywell", "ge", "3m", "rtx"]

SHARDS_PER_TENANT = 2
SHARD_NUMBER = len(TENANTS) * SHARDS_PER_TENANT
REPLICATION_FACTOR = 2

SHARDING_METHOD = models.ShardingMethod.CUSTOM


def shard_key_selector_fn(tenant_id: str) -> models.ShardKeySelector:
    """Routes both writes and reads to the shard group for this tenant."""
    if tenant_id not in TENANTS:
        raise ValueError(f"Unknown tenant_id: {tenant_id}. Expected one of {TENANTS}")
    return tenant_id


# ---------------------------------------------------------------------------
# Payload indexes (fields we filter on)
# ---------------------------------------------------------------------------

PAYLOAD_INDEXES = [
    {
        "field_name": "tenant_id",
        "field_schema": models.PayloadSchemaType.KEYWORD,
    },
    {
        "field_name": "fiscal_year",
        "field_schema": models.PayloadSchemaType.INTEGER,
    },
]

# ---------------------------------------------------------------------------
# Chunking (used by the ingestion step)
# ---------------------------------------------------------------------------

CHUNK_SIZE = 1024      # tokens per node
CHUNK_OVERLAP = 200    # ~20% overlap between adjacent chunks

# ---------------------------------------------------------------------------
# SEC EDGAR requires a descriptive User-Agent identifying the requester,
# or it returns 403 Forbidden. Replace with your own name + email.
# See: https://www.sec.gov/os/webmaster-faq#developers
# ---------------------------------------------------------------------------

SEC_USER_AGENT = "Eddy Giusepe research admin@admin.com"

# ---------------------------------------------------------------------------
# Eval Q&A dataset generation (step4)
# ---------------------------------------------------------------------------

QA_PER_TENANT = 10
QA_OUTPUT_PATH = "sec10k_qa_dataset.jsonl"
QA_RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Source filings: company -> fiscal_year -> filing URL
# (from EDGAR lookup; used by the ingestion step)
# ---------------------------------------------------------------------------

FILINGS = {
    "honeywell": {
        2023: "https://www.sec.gov/Archives/edgar/data/773840/000077384024000014/hon-20231231.htm",
        2024: "https://www.sec.gov/Archives/edgar/data/773840/000077384025000010/hon-20241231.htm",
        2025: "https://www.sec.gov/Archives/edgar/data/773840/000077384026000013/hon-20251231.htm",
    },
    "ge": {
        2023: "https://www.sec.gov/Archives/edgar/data/40545/000004054524000027/ge-20231231.htm",
        2024: "https://www.sec.gov/Archives/edgar/data/40545/000004054525000015/ge-20241231.htm",
        2025: "https://www.sec.gov/Archives/edgar/data/40545/000004054526000008/ge-20251231.htm",
    },
    "3m": {
        2023: "https://www.sec.gov/Archives/edgar/data/66740/000006674024000016/mmm-20231231.htm",
        2024: "https://www.sec.gov/Archives/edgar/data/66740/000006674025000006/mmm-20241231.htm",
        2025: "https://www.sec.gov/Archives/edgar/data/66740/000006674026000014/mmm-20251231.htm",
    },
    "rtx": {
        2023: "https://www.sec.gov/Archives/edgar/data/101829/000010182924000008/rtx-20231231.htm",
        2024: "https://www.sec.gov/Archives/edgar/data/101829/000010182925000005/rtx-20241231.htm",
        2025: "https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm",
    },
}
