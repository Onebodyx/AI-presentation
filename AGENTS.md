# AGENTS.md

## Cursor Cloud specific instructions

### Overview

Chess Coach — учебное Streamlit-приложение: пользователь делает ход, Stockfish отвечает и анализирует кандидатов, LLM объясняет варианты текстом. Подробности — в `task-brief.md` и `project-concept.md`.

### System dependencies

- **Stockfish** установлен через `apt` по пути `/usr/games/stockfish`. Этот путь не входит в стандартный `$PATH`, поэтому в коде используется полный путь.
- **Python 3.12** — системный.

### Running the app

```bash
streamlit run app.py --server.port 8501 --server.headless true
```

### Linting

```bash
ruff check .
```

`ruff` устанавливается в `~/.local/bin` — убедитесь, что этот каталог в `$PATH` (`export PATH="$HOME/.local/bin:$PATH"`).

### Key caveats

- `python-chess` PV (principal variation) содержит последовательные ходы — для конвертации в SAN нужно применять их к копии доски по одному, а не вызывать `board.san()` на каждом без `push()`.
- LLM-провайдер не зафиксирован и опционален; приложение должно работать без LLM API ключа (graceful degradation).
- Stockfish binary path: `/usr/games/stockfish`.
