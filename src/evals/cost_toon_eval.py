import json
from pathlib import Path

import tiktoken

from src.api.mock_data import MOCK_INCOMING_REQUESTS


BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPORT_FILE = BASE_DIR / "reports" / "cost_and_toon.md"


def json_to_toon(records: list[dict]) -> str:
    

    if not records:
        return ""

    keys = list(records[0].keys())

    header = f"records[{len(records)}]{{{','.join(keys)}}}:"

    lines = [header]

    for record in records:
        values = []

        for key in keys:
            value = str(record.get(key, ""))

            # Keep the simple comma-separated format safe
            value = value.replace(",", " ")

            values.append(value)

        lines.append("  " + ",".join(values))

    return "\n".join(lines)


def calculate_token_count(text: str, encoding) -> int:
    
    return len(encoding.encode(text))


def calculate_reduction(json_tokens: int, toon_tokens: int) -> float:

    if json_tokens == 0:
        return 0.0

    return round(
        ((json_tokens - toon_tokens) / json_tokens) * 100,
        2
    )


def calculate_cost(tokens: int, cost_per_1k: float) -> float:
    

    return (tokens / 1000) * cost_per_1k


def run_cost_toon_eval():

    # ---------------------------------------------------------
    # 1. Tokenizer
    # ---------------------------------------------------------

    encoding = tiktoken.encoding_for_model("gpt-4o")

    # ---------------------------------------------------------
    # 2. Create JSON representation
    # ---------------------------------------------------------

    json_str = json.dumps(
        MOCK_INCOMING_REQUESTS,
        indent=2,
        ensure_ascii=False
    )

    # ---------------------------------------------------------
    # 3. Create TOON representation
    # ---------------------------------------------------------

    toon_str = json_to_toon(MOCK_INCOMING_REQUESTS)

    # ---------------------------------------------------------
    # 4. Count tokens
    # ---------------------------------------------------------

    json_tokens = calculate_token_count(
        json_str,
        encoding
    )

    toon_tokens = calculate_token_count(
        toon_str,
        encoding
    )

    # ---------------------------------------------------------
    # 5. Calculate reduction
    # ---------------------------------------------------------

    reduction_percent = calculate_reduction(
        json_tokens,
        toon_tokens
    )

    # ---------------------------------------------------------
    # 6. Cost calculation
    # ---------------------------------------------------------

    # Example input-token price.
    cost_per_1k_input = 0.0025

    json_cost = calculate_cost(
        json_tokens,
        cost_per_1k_input
    )

    toon_cost = calculate_cost(
        toon_tokens,
        cost_per_1k_input
    )

    savings = json_cost - toon_cost

    # ---------------------------------------------------------
    # 7. Generate report
    # ---------------------------------------------------------

    json_preview = json_str[:2000]
    toon_preview = toon_str[:2000]

    report_md = (
        f"# Cost & TOON vs JSON Evaluation\n\n"
        f"## 1. Dataset\n\n"
        f"- Number of request records: **{len(MOCK_INCOMING_REQUESTS)}**\n"
        f"- Evaluation compares the same request records encoded as JSON and TOON.\n\n"
        f"---\n\n"
        f"## 2. Token Usage\n\n"
        f"| Format | Tokens |\n"
        f"|---|---:|\n"
        f"| JSON | {json_tokens} |\n"
        f"| TOON | {toon_tokens} |\n\n"
        f"### Token Reduction\n\n"
        f"**TOON reduces the input token count by {reduction_percent}% compared with JSON.**\n\n"
        f"---\n\n"
        f"## 3. Cost Projection\n\n"
        f"Assuming input token pricing of **${cost_per_1k_input:.4f}** per 1,000 tokens:\n\n"
        f"- **JSON Batch Cost:** ${json_cost:.6f} USD\n"
        f"- **TOON Batch Cost:** ${toon_cost:.6f} USD\n"
        f"- **Direct Savings per batch:** **${savings:.6f} USD**\n\n"
        f"---\n\n"
        f"## 4. Format Previews\n\n"
        f"### JSON Sample\n"
        f"```json\n{json_preview}\n```\n\n"
        f"### TOON Sample\n"
        f"```text\n{toon_preview}\n```\n"
    )

    # 9. Save Report
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(report_md, encoding="utf-8")
    print(f"[COST EVAL SUCCESS] Report successfully saved to {REPORT_FILE}")


if __name__ == "__main__":
    run_cost_toon_eval()