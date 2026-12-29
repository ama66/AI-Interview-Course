import json
from typing import Optional
from openai import OpenAI

OPENAI_CLIENT = OpenAI()

HELPFULNESS_EVAL_PROMPT = (
    "You are an impartial judge for automated AI evaluation. "
    "Compare the assistant's actual output against the user's question."
    "Follow the following steps to evaluate the response:\n"
    "1. Examine the question to understand the user's needs.\n"
    "2. Review the actual output (and the expected answer if provided) to assess how well it satisfies those needs.\n"
    "3. Select the rubric level that best matches your assessment and explain the key evidence for your choice.\n"
    "Assign a helpfulness rating from 1 to 10 using this rubric:\n"
    "9-10 — Very Helpful: Fully addresses the request; accurate, thorough, easy to understand; immediately usable.\n"
    "7-8 — Mostly Helpful: Addresses the request and is largely correct; only minor omissions or clarity issues.\n"
    "5-6 — Moderately Helpful: Covers the request partially but has noticeable omissions, ambiguities, or minor inaccuracies.\n"
    "3-4 — Slightly Helpful: Barely addresses the request; major omissions or inaccuracies; confusing or incomplete.\n"
    "1-2 — Not Helpful: Fails to address the request meaningfully; incorrect, irrelevant, or misleading.\n"
    "Respond strictly as a JSON object with two keys: "
    "'score' (integer 1-10) and 'reason' (short string explaining the score)."
)


def judge_response(
    eval_prompt,
    question: str,
    actual_output: str,
    expected_output: Optional[str] = None,
) -> dict:
    """
    Ask gpt-4o-mini to grade `actual_output` for `question`, optionally against `expected_output`.
    Returns the parsed JSON result (score 1-10 and reason).
    """
    prompt_parts = [
        f"Question:\n{question}",
        f"Actual Output:\n{actual_output}",
    ]

    if expected_output:
        prompt_parts.append(f"Expected Output:\n{expected_output}")

    evaluated_prompt = "\n\n".join(prompt_parts)

    response = OPENAI_CLIENT.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": eval_prompt},
            {"role": "user", "content": evaluated_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0,
    )

    content = response.choices[0].message.content
    result = json.loads(content)

    return result

from helpfulness_eval import judge_response, HELPFULNESS_EVAL_PROMPT

result = judge_response(
    eval_prompt=HELPFULNESS_EVAL_PROMPT,
    question="What is retrieval-augmented generation?",
    actual_output="RAG combines information retrieval with LLM generation.",
    expected_output="RAG retrieves relevant external information to improve LLM responses."
)

print(result)

