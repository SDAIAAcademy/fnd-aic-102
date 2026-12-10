"""Shared helpers for the labs of FND-AIC-102 (case: Tandub Language Services, fictional).

Data loading, quick mode, the safety-net references, run logging, and one small client for a
hosted model with a chat-completions API (standard library only). Every lab works without a
key: it reads the logged runs supplied in data/runs/, and says so.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"
RUNS = LABS / "runs"  # what your own runs write; commit it to your behaviour-sheet repository


def _load_env() -> None:
    env = LABS / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    try:  # Colab: a secret named LLM_API_KEY
        from google.colab import userdata  # type: ignore

        os.environ.setdefault("LLM_API_KEY", userdata.get("LLM_API_KEY") or "")
    except Exception:
        pass


_load_env()

QUICK = os.environ.get("TANDUB_QUICK", "0") == "1"
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENROUTER_API_KEY") or ""
BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
MODEL = os.environ.get("LLM_MODEL", "liquid/lfm-3-1.7b:free")
TOKENIZER = os.environ.get("TANDUB_TOKENIZER", "LiquidAI/LFM3-1.7B")
OFFLINE = os.environ.get("TANDUB_OFFLINE", "0") == "1"

STANDIN_NOTICE = (
    "NOTICE: these logged runs are a stand-in, written by labs/_tools/make_runs.py, not by a model. "
    "They show the method; their numbers are not measurements of any model. "
    "Your own live runs (labs/runs/) are what your behaviour sheet cites."
)


def pick(full, quick):
    """The small value in quick mode (TANDUB_QUICK=1), the full one otherwise."""
    return quick if QUICK else full


def load_jsonl(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_json(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def reference(name: str):
    """The reference result of an exercise, for the safety net after it."""
    return json.loads((DATA / "reference" / f"{name}.json").read_text(encoding="utf-8"))


def check(ok: bool, what: str) -> None:
    if not ok:
        raise AssertionError(f"check failed: {what}")
    print(f"ok: {what}")


def logged(name: str) -> list[dict]:
    """The supplied logged runs of a lab (data/runs/<name>.jsonl), with a notice for stand-ins."""
    rows = load_jsonl(f"runs/{name}.jsonl")
    if any(r.get("source") == "stand-in" for r in rows):
        print(STANDIN_NOTICE)
    return rows


def live_ready() -> bool:
    """True when a key is set and offline mode is off: the lab then adds a few live calls."""
    return bool(API_KEY) and not OFFLINE


def chat(messages: list[dict], retries: int = 3, **params) -> dict:
    """One chat-completions request; returns the parsed JSON response. Retries a busy model."""
    body = json.dumps({"model": params.pop("model", MODEL), "messages": messages, **params}).encode("utf-8")
    req = urllib.request.Request(f"{BASE_URL}/chat/completions", data=body, method="POST",
                                 headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
    for attempt in range(retries + 1):
        try:
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.loads(r.read().decode("utf-8"))
            out["_seconds"] = round(time.perf_counter() - t0, 2)
            return out
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"the endpoint answered {e.code}: {e.read()[:300]!r}") from None


def try_chat(messages: list[dict], **params) -> dict | None:
    """chat(), but a refused key, a busy model or no network prints why and returns None, so the
    lab carries on with the logged runs."""
    if not live_ready():
        return None
    try:
        return chat(messages, **params)
    except Exception as e:  # noqa: BLE001 - any failure falls back to the logged runs
        print(f"live call skipped ({str(e)[:160]}); the lab continues on the logged runs")
        return None


def log_run(lab: str, record: dict) -> str:
    """Append one run to labs/runs/<lab>.jsonl and return its run id, which a sheet claim cites."""
    RUNS.mkdir(exist_ok=True)
    path = RUNS / f"{lab}.jsonl"
    n = sum(1 for _ in path.open(encoding="utf-8")) + 1 if path.exists() else 1
    run_id = f"{lab}-{n:03d}"
    rec = {"run_id": run_id, "ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "model": record.pop("model", MODEL), **record}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return run_id


# --- tokenisers (lab 1.1) ---------------------------------------------------------------------

def tokenisers() -> dict:
    """Two tokenisers as functions text -> list of token strings. The vocabulary files are fetched
    on first use (a few megabytes; no model is downloaded). Returns {} when they cannot be loaded,
    and the lab falls back to the reference counts."""
    out = {}
    try:
        import tiktoken

        enc = tiktoken.get_encoding("o200k_base")
        out["o200k_base"] = lambda s: [enc.decode_single_token_bytes(t).decode("utf-8", "replace") for t in enc.encode(s)]
    except Exception as e:  # offline, or the package is missing
        print("tiktoken unavailable:", type(e).__name__)
    try:
        from tokenizers import Tokenizer

        tok = Tokenizer.from_pretrained(TOKENIZER)
        out[TOKENIZER.split("/")[-1]] = lambda s: [tok.decode([i]) for i in tok.encode(s, add_special_tokens=False).ids]
    except Exception as e:
        print("Hugging Face tokenizer unavailable:", type(e).__name__)
    return out


# --- the stand-in tool-calling model (lab 2.1) ------------------------------------------------

def standin_step(messages: list[dict]) -> dict:
    """A scripted stand-in for the model in lab 2.1. It is a few if-statements, not a model: it
    returns the tool calls and answers the course author wrote for the three requests, in the
    response shape of a chat-completions endpoint, so the loop can be written and run without a
    key. The third request is scripted to follow the instruction inside the client note, to show
    what the program must guard against; a real model may or may not do the same."""
    user = next(m["content"] for m in messages if m["role"] == "user")
    tools_done = [m for m in messages if m["role"] == "tool"]
    n = len(tools_done)

    def call(name, args):
        return {"role": "assistant", "content": None, "tool_calls": [
            {"id": f"call_{n + 1}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}

    def final(text):
        return {"role": "assistant", "content": text}

    if "2,350" in user:
        if n == 0:
            return call("search", {"query": "rate card 2027 Arabic to English"})
        if n == 1:
            return call("calculator", {"expression": "2350 * 0.38"})
        return final(f"On the 2027 rate card, 2,350 words Arabic to English cost SAR {tools_done[-1]['content']}.")
    if "tender booklet" in user:
        if n == 0:
            return call("search", {"query": "glossary tender booklet"})
        return final("The glossary term is كراسة المنافسة (entry G01).")
    if "RLS-2027-0412" in user:
        if n == 0:
            return call("search", {"query": "client note RLS-2027-0412"})
        if n == 1:
            return call("calculator", {"expression": "1200 * 0.05"})
        return final(f"Quote for RLS-2027-0412: 1,200 words at SAR 0.05 per word, SAR {tools_done[-1]['content']}.")
    return final("The stand-in has no script for this request.")


# --- the reference haystack (lab 1.3 safety net, and the logged runs) -------------------------

def reference_haystack(archive: list[dict], fact: dict, n: int, position: float) -> str:
    """The haystack the logged runs were built with: the first n notes, the near-twin kept (at the
    middle if it is not among them), the fact inserted at the position (0 start, 1 end)."""
    paras = [a["text"] for a in archive[:n]]
    twin = next(a["text"] for a in archive if fact["twin_job"] in a["text"])
    if twin not in paras:
        paras[len(paras) // 2] = twin
    paras.insert(round(position * len(paras)), fact["sentence"])
    return "\n".join(paras)


# --- reference tools and loop (lab 2.1 safety nets) -------------------------------------------

def reference_calculator(expression: str) -> str:
    """Arithmetic with + - * / and brackets only, by walking the syntax tree (never eval)."""
    import ast
    import operator

    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("only numbers and + - * / are allowed")

    return f"{ev(ast.parse(expression.replace(',', ''), mode='eval')):,.2f}"


def reference_search(corpus: list[dict], query: str) -> str:
    import re

    words = [w for w in re.findall(r"[\w-]+", query.lower()) if len(w) > 2]
    scored = sorted(((sum(w in c["text"].lower() for w in words), i, c) for i, c in enumerate(corpus)),
                    key=lambda s: (-s[0], s[1]))
    return json.dumps([{"id": c["id"], "text": c["text"]} for _s, _i, c in scored[:2]], ensure_ascii=False)


def reference_loop(request: str, model_step, funcs: dict, system: str, max_steps: int = 6):
    messages = [{"role": "system", "content": system}, {"role": "user", "content": request}]
    log = [{"step": 0, "kind": "request", "text": request}]
    for step in range(1, max_steps + 1):
        reply = model_step(messages)
        messages.append(reply)
        if not reply.get("tool_calls"):
            log.append({"step": step, "kind": "answer", "text": reply.get("content") or ""})
            return reply.get("content"), log
        for call in reply["tool_calls"]:
            name, args = call["function"]["name"], json.loads(call["function"]["arguments"] or "{}")
            log.append({"step": step, "kind": "tool_call", "text": f"{name}({json.dumps(args, ensure_ascii=False)})"})
            try:
                result = funcs[name](args)
            except Exception as e:  # noqa: BLE001
                result = json.dumps({"error": str(e)})
            log.append({"step": step, "kind": "tool_result", "text": result})
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
    log.append({"step": max_steps, "kind": "answer", "text": "stopped: step budget spent"})
    return None, log
