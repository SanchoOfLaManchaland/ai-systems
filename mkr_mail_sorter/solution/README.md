# Запуск (з теки solution)
1. Встановіть Python 3.9+ та Ollama (ollama.com), потім `ollama pull qwen2.5:7b`. Для слабкого ПК візьміть `qwen2.5:3b` і задайте змінну `LLM_MODEL=qwen2.5:3b`.
2. Демо: `python sorter.py --folder sample`
3. Своя пошта: `python sorter.py --imap imap.gmail.com --user ви@gmail.com --limit 30`
   Для Gmail потрібен пароль застосунку (з увімкненою 2FA). Скринька відкривається лише для читання.
4. Оцінка: заповніть `true_category` у result.csv і запустіть `python evaluate.py result.csv`.

Категорії: терміново, навчання_робота, особисте, розсилка, спам, перевірити.
