#!/usr/bin/env python3
"""Проганяє 10 текстів із prompts.json через ту саму логіку, що й застосунок, і зберігає відповіді в answers_<label>.md.
Запустіть двічі (до й після оптимізації) і порівняйте файли:
    python prompts/run_prompts.py --model qwen3:4b --label before
    python prompts/run_prompts.py --model qwen3:4b-instruct-2507-q8_0 --label after
"""
import argparse, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import flashcards as fc

ap = argparse.ArgumentParser()
ap.add_argument("--base-url", default="http://localhost:11434/v1")
ap.add_argument("--model", required=True)
ap.add_argument("--label", required=True, help="мітка запуску, напр. before / after")
ap.add_argument("--temperature", type=float, default=0.3)
ap.add_argument("--max-tokens", type=int, default=1500)
ap.add_argument("--timeout", type=float, default=180)
ap.add_argument("--reasoning-effort", default="none")
args = ap.parse_args()

prompts = json.load(open(Path(__file__).with_name("prompts.json"), encoding="utf-8"))
client = fc.OpenAI(base_url=args.base_url, api_key="local", timeout=args.timeout, max_retries=0)

lines = [f"# Відповіді моделі `{args.model}` ({args.label})\n",
         f"temperature={args.temperature}, max_tokens={args.max_tokens}\n"]
for p in prompts:
    print(f"[{p['id']}/{len(prompts)}] {p['title']}…", file=sys.stderr)
    t0 = time.time()
    try:
        text, finish = fc.ask(client, args, p["text"])
        secs = time.time() - t0
        try:
            cards = fc.parse_cards(text)
            body = "\n".join(f"{i}. **Q:** {c['q']}  \n   **A:** {c['a']}" for i, c in enumerate(cards, 1)) or "_(карток немає)_"
            status = f"{len(cards)} карток"
        except Exception as e:
            body, status = f"_(некоректний JSON: {e})_\n\n```\n{text}\n```", "некоректний JSON"
    except Exception as e:
        body, status, finish, secs = f"_(помилка: {e})_", "помилка", None, time.time() - t0
    lines += [f"\n## {p['id']}. {p['title']}\n", f"*{status}; {secs:.1f} с; finish_reason={finish}*\n", body + "\n",
              f"**Що перевіряти:** {p['check']}\n", "**Оцінка:** …\n"]

out = Path(f"answers_{args.label}.md")
out.write_text("\n".join(lines), encoding="utf-8")
print(f"\nЗбережено: {out}", file=sys.stderr)
