"""Chess Coach MVP — Streamlit application.

Minimal cycle: user move → Stockfish response → candidate moves with evaluations.
LLM explanations are optional and degrade gracefully when unavailable.
"""

import chess
import chess.engine
import chess.svg
import streamlit as st

STOCKFISH_PATH = "/usr/games/stockfish"
ENGINE_DEPTH = 15
NUM_CANDIDATES = 3


@st.cache_resource
def get_engine():
    return chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)


def reset_game():
    st.session_state.board = chess.Board()
    st.session_state.history = []
    st.session_state.status = ""
    st.session_state.candidates = []


def render_board(board: chess.Board) -> str:
    return chess.svg.board(board, size=400)


def get_candidates(engine, board: chess.Board, num: int = NUM_CANDIDATES):
    result = engine.analyse(board, chess.engine.Limit(depth=ENGINE_DEPTH), multipv=num)
    candidates = []
    for info in result:
        pv = info.get("pv", [])
        score = info.get("score")
        if pv and score:
            tmp = board.copy()
            line_san = []
            for m in pv[:5]:
                if tmp.is_legal(m):
                    line_san.append(tmp.san(m))
                    tmp.push(m)
                else:
                    break
            candidates.append(
                {
                    "move": board.san(pv[0]),
                    "line": " ".join(line_san),
                    "score": str(score.white()),
                    "pv": pv,
                }
            )
    return candidates


def main():
    st.set_page_config(page_title="Chess Coach", page_icon="♟️", layout="centered")
    st.title("♟️ Chess Coach")
    st.caption("Ход → Stockfish → кандидаты → объяснение")

    if "board" not in st.session_state:
        reset_game()

    board: chess.Board = st.session_state.board
    engine = get_engine()

    col_board, col_info = st.columns([2, 1])

    with col_board:
        st.markdown(render_board(board), unsafe_allow_html=True)

    with col_info:
        if board.is_game_over():
            result = board.result()
            st.error(f"Партия завершена: {result}")
        else:
            st.info(f"Ход: {'белых' if board.turn == chess.WHITE else 'чёрных'}")

        move_count = len(st.session_state.history)
        st.write(f"Ходов сделано: {move_count}")

    if not board.is_game_over():
        with st.form("move_form"):
            user_move = st.text_input(
                "Ваш ход (SAN, например e4, Nf3, O-O):",
                key="move_input",
            )
            submitted = st.form_submit_button("Сделать ход")

        if submitted and user_move:
            try:
                move = board.parse_san(user_move.strip())
            except (chess.InvalidMoveError, chess.IllegalMoveError, ValueError):
                st.error(f"Нелегальный или некорректный ход: {user_move}")
                return

            board.push(move)
            st.session_state.history.append(user_move.strip())

            if board.is_game_over():
                st.rerun()

            with st.spinner("Stockfish думает..."):
                sf_result = engine.play(board, chess.engine.Limit(depth=ENGINE_DEPTH))
                sf_move = sf_result.move
                sf_san = board.san(sf_move)
                board.push(sf_move)
                st.session_state.history.append(sf_san)

            with st.spinner("Анализ кандидатов..."):
                st.session_state.candidates = get_candidates(engine, board)

            st.rerun()

    if st.session_state.candidates:
        st.subheader("Сильные продолжения")
        for i, c in enumerate(st.session_state.candidates, 1):
            st.markdown(
                f"**{i}. {c['move']}** (оценка: {c['score']})\n\n"
                f"Линия: {c['line']}"
            )

    if st.session_state.history:
        st.subheader("История ходов")
        pairs = []
        for idx in range(0, len(st.session_state.history), 2):
            move_num = idx // 2 + 1
            white = st.session_state.history[idx]
            black = st.session_state.history[idx + 1] if idx + 1 < len(st.session_state.history) else "..."
            pairs.append(f"{move_num}. {white} {black}")
        st.text(" ".join(pairs))

    st.button("Новая партия", on_click=reset_game)


if __name__ == "__main__":
    main()
