#!/usr/bin/env python3
"""Оцінка 'бюджету заліза' для розділу 1.2: які моделі вміщаються в пам'ять і яка стеля швидкості.

Формули (звірте їх із блоком «Бюджет заліза» в лекції 5 і за потреби поправте):
  ваги, GB        = параметри × біт_на_вагу / 8
  KV-кеш, GB      = 2 × шарів × kv_голів × head_dim × довжина_контексту × 2 байти (fp16) × паралельних_слотів
  разом, GB       = ваги + KV-кеш + запас на рантайм
  стеля tokens/s  ≈ пропускна_здатність_пам'яті / (активні_параметри × біт_на_вагу / 8)
                    (генерація упирається в читання ваг з пам'яті; у реальності зазвичай 50–70% від стелі)

Приклад (GPU з 8 GB VRAM і 256 GB/s):
  python budget.py --mem-gb 8 --bandwidth-gbs 256 --ctx 4096
Приклад (лише CPU, 16 GB RAM, ~50 GB/s; під систему лишаємо ~6 GB):
  python budget.py --mem-gb 10 --bandwidth-gbs 50 --ctx 4096
"""
import argparse

# назва: (всього параметрів, млрд; активних, млрд; шарів; kv-голів; head_dim). Архітектури Qwen3 з Hugging Face config.json.
MODELS = {
    "Qwen3-0.6B":     (0.6, 0.6, 28, 8, 128),
    "Qwen3-1.7B":     (1.7, 1.7, 28, 8, 128),
    "Qwen3-4B":       (4.0, 4.0, 36, 8, 128),
    "Qwen3-8B":       (8.2, 8.2, 36, 8, 128),
    "Qwen3-14B":      (14.8, 14.8, 40, 8, 128),
    "Qwen3-30B-A3B (MoE)": (30.5, 3.3, 48, 4, 128),
}
# приблизна кількість біт на вагу у форматах GGUF
QUANTS = {"Q4_K_M": 4.85, "Q5_K_M": 5.7, "Q6_K": 6.6, "Q8_0": 8.5, "FP16": 16.0}

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--mem-gb", type=float, required=True, help="пам'ять, доступна моделі: VRAM (GPU) або RAM мінус запас під ОС (CPU)")
ap.add_argument("--bandwidth-gbs", type=float, required=True, help="пропускна здатність цієї пам'яті, GB/s (зі специфікації)")
ap.add_argument("--ctx", type=int, default=4096, help="потрібна довжина контексту, токенів")
ap.add_argument("--parallel", type=int, default=1, help="паралельних запитів (OLLAMA_NUM_PARALLEL)")
ap.add_argument("--overhead-gb", type=float, default=1.0, help="запас на рантайм, буфери, CUDA-контекст")
a = ap.parse_args()

rows = []
for name, (total, active, layers, kvh, hd) in MODELS.items():
    kv = 2 * layers * kvh * hd * a.ctx * 2 * a.parallel / 1e9
    for q, bpw in QUANTS.items():
        weights = total * 1e9 * bpw / 8 / 1e9
        need = weights + kv + a.overhead_gb
        read_per_token = active * 1e9 * bpw / 8 / 1e9
        ceiling = a.bandwidth_gbs / read_per_token
        rows.append((name, q, weights, kv, need, ceiling, need <= a.mem_gb))

print(f"Пам'ять: {a.mem_gb} GB | пропускна здатність: {a.bandwidth_gbs} GB/s | контекст: {a.ctx} | слотів: {a.parallel} | запас: {a.overhead_gb} GB\n")
print(f"{'модель':22} {'квант.':7} {'ваги GB':>8} {'KV GB':>6} {'разом GB':>9} {'стеля tok/s':>12}  вміщається")
for name, q, w, kv, need, ceil, ok in rows:
    print(f"{name:22} {q:7} {w:8.2f} {kv:6.2f} {need:9.2f} {ceil:12.1f}  {'так' if ok else 'ні'}")
print("\nСтеля tok/s — теоретична. Порівняйте її з виміром bench.py і поясніть різницю (розділ 1.4).")
