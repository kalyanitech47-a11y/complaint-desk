import os 
import json

from dotenv import load_dotenv
from openai import AsyncOpenAI
from pydantic import ValidationError
import asyncio

from desk.models import Triage

SYSTEM = (
    "You traige customer complaints for Setu Bank\n"
    "Reply with JSON only, with exactly these keys:\n"
    ' "category": one of "Card", "Loan", "Account", "Digital"\n'
    ' "urgency" : one of "low", "medium", "high"\n'
    ' "reason": one short sentence explaining your choice\n'
    'Return one JSON object, for example: {"category":"Card","urgency":"high",'
    '"reason":"The customer reports an unauthorized card charge."}\n'
    "Do not include markdown or text outside the JSON object.\n"
    "Card: debit or credit cards, ATMs, PINs, card transactions.\n"
    "Loan: loans, EMIs, loan interest, loan applications\n"
    "Account: savings or current accounts, balances, statements, KYC, "
    "account opening or closing, cheques, branch services.\n"
    "Digital: mobile app, net banking, UPI, OTPs, login or password problems\n"
    "high: money lost or at risk (fraud, unauthorised or double charges), "
    "customer fully blocked, or a deadline today.\n"
    "medium: some thing is wrong but nothing is at risk.\n"
    "low: questions, requests for information, minor annoyances.\n\n"
)

def make_client():
    load_dotenv(override=True)
    client = AsyncOpenAI(
        base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"), max_retries=5
    )
    return client, os.getenv("MODEL")

def parse_triage(raw):
    try:
        return Triage(**json.loads(raw or "")), None
    except json.JSONDecodeError as err:
        return None, f"not valid JSON {err}"
    except(ValidationError, TypeError) as err:
        return None, f"wrong fields: {err}"

async def classify(client, model, text):
    messages = [{"role": "system", "content": SYSTEM}, {"role":"user", "content": text}]
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    for attempt in range(2):
        reply = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0,
            response_format={"type": "json_object"}
        )

        usage["prompt_tokens"] += reply.usage.prompt_tokens
        usage["completion_tokens"] += reply.usage.completion_tokens
        raw = reply.choices[0].message.content
        traige, problem = parse_triage(raw)
        if traige is not None:
            return traige, usage
        messages += [
            {"role": "assistant", "content": raw or ""},
            {"role": "user",  "content": f"Not vaild ({problem}). Reply again with JSON only."},
        ]   
    return None, usage