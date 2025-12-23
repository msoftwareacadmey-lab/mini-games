from __future__ import annotations
import random
from flask import Flask, render_template, request, session, jsonify

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # локал хөгжүүлэлтэд OK


# -----------------------------
# Helpers
# -----------------------------
def _ensure_guess_number():
    if "target_number" not in session:
        session["target_number"] = random.randint(1, 100)
        session["tries"] = 0


def _reset_guess_number():
    session["target_number"] = random.randint(1, 100)
    session["tries"] = 0


def _rps_result(user: str, bot: str) -> str:
    if user == bot:
        return "Тэнцлээ!"
    wins = {("rock", "scissors"), ("scissors", "paper"), ("paper", "rock")}
    return "Та хожлоо! 🎉" if (user, bot) in wins else "Компьютер хожлоо 🤖"


# -----------------------------
# Routes
# -----------------------------
@app.get("/")
def home():
    return render_template("index.html")


# 1) Guess number
@app.get("/guess-number")
def guess_number_page():
    _ensure_guess_number()
    return render_template("guess_number.html")


@app.post("/guess-number")
def guess_number_play():
    _ensure_guess_number()
    user_in = request.form.get("guess", "").strip()
    if not user_in.isdigit():
        return render_template("guess_number.html", msg="Тоон утга оруулна уу!", kind="warn")

    g = int(user_in)
    session["tries"] += 1
    target = session["target_number"]

    if g < target:
        return render_template(
            "guess_number.html",
            msg="Илүү том тоо байна!",
            kind="info",
            tries=session["tries"],
        )
    if g > target:
        return render_template(
            "guess_number.html",
            msg="Илүү бага тоо байна!",
            kind="info",
            tries=session["tries"],
        )

    tries = session["tries"]
    _reset_guess_number()
    return render_template(
        "guess_number.html",
        msg=f"Зөв! 🎯 Та {tries} оролдлогоор таалаа.",
        kind="success",
        tries=tries,
    )


@app.post("/guess-number/reset")
def guess_number_reset():
    _reset_guess_number()
    return render_template(
        "guess_number.html", msg="Шинэ тоглоом эхэллээ ✅", kind="success", tries=0
    )


# 2) Rock Paper Scissors
@app.get("/rps")
def rps_page():
    return render_template("rps.html")


@app.post("/rps")
def rps_play():
    user = request.form.get("move")
    if user not in ("rock", "paper", "scissors"):
        return render_template("rps.html", msg="Сонголтоо зөв хийнэ үү.", kind="warn")

    bot = random.choice(["rock", "paper", "scissors"])
    result = _rps_result(user, bot)
    kind = "info"
    if "Та хожлоо" in result:
        kind = "success"
    elif "Компьютер хожлоо" in result:
        kind = "warn"
    return render_template("rps.html", user=user, bot=bot, msg=result, kind=kind)


# 3) Image guess
IMAGES = [
    {"file": "cat.png", "answer": "cat", "label": "Муур"},
    {"file": "dog.png", "answer": "dog", "label": "Нохой"},
    {"file": "panda.png", "answer": "panda", "label": "Панда"},
    {"file": "fox.png", "answer": "fox", "label": "Үнэг"},
]


@app.get("/image-guess")
def image_guess_page():
    if "image_idx" not in session:
        session["image_idx"] = random.randrange(len(IMAGES))
        session["img_score"] = 0
    img = IMAGES[session["image_idx"]]
    return render_template("image_guess.html", img=img, score=session.get("img_score", 0))


@app.post("/image-guess")
def image_guess_play():
    if "image_idx" not in session:
        session["image_idx"] = random.randrange(len(IMAGES))
        session["img_score"] = 0

    guess = request.form.get("guess", "").strip().lower()
    img = IMAGES[session["image_idx"]]

    if guess == img["answer"]:
        session["img_score"] = int(session.get("img_score", 0)) + 1
        session["image_idx"] = random.randrange(len(IMAGES))
        img2 = IMAGES[session["image_idx"]]
        return render_template(
            "image_guess.html",
            img=img2,
            score=session["img_score"],
            msg="Зөв! ✅",
            kind="success",
        )

    return render_template(
        "image_guess.html",
        img=img,
        score=session.get("img_score", 0),
        msg="Буруу байна 😅 Дахиад!",
        kind="warn",
    )


@app.post("/image-guess/reset")
def image_guess_reset():
    session["img_score"] = 0
    session["image_idx"] = random.randrange(len(IMAGES))
    img = IMAGES[session["image_idx"]]
    return render_template("image_guess.html", img=img, score=0, msg="Дахин эхэллээ 🔄", kind="success")


# 4) Fibonacci puzzle
@app.get("/fibonacci")
def fibonacci_page():
    if "fib_a" not in session:
        a, b = random.randint(1, 10), random.randint(1, 10)
        session["fib_a"] = a
        session["fib_b"] = b
        session["fib_step"] = 3
        session["fib_score"] = 0
    return render_template(
        "fibonacci.html",
        a=session["fib_a"],
        b=session["fib_b"],
        step=session["fib_step"],
        score=session["fib_score"],
    )


@app.post("/fibonacci")
def fibonacci_play():
    a = int(session.get("fib_a", 1))
    b = int(session.get("fib_b", 1))
    step = int(session.get("fib_step", 3))
    score = int(session.get("fib_score", 0))

    user_in = request.form.get("next", "").strip()
    if not user_in.isdigit():
        return render_template(
            "fibonacci.html", a=a, b=b, step=step, score=score, msg="Тоон утга оруулна уу!", kind="warn"
        )

    nxt = int(user_in)
    expected = a + b
    if nxt == expected:
        score += 1
        session["fib_score"] = score
        session["fib_a"], session["fib_b"] = b, nxt
        session["fib_step"] = step + 1
        return render_template(
            "fibonacci.html",
            a=session["fib_a"],
            b=session["fib_b"],
            step=session["fib_step"],
            score=score,
            msg="Зөв! 🔥 Дараагийн тоог олоорой.",
            kind="success",
        )

    # wrong => reset sequence, keep message with correct answer
    session.pop("fib_a", None)
    session.pop("fib_b", None)
    session.pop("fib_step", None)
    session["fib_score"] = 0
    return render_template(
        "fibonacci.html",
        a=a,
        b=b,
        step=step,
        score=0,
        msg=f"Буруу 😅 Зөв нь: {expected}. Шинээр эхэллээ.",
        kind="warn",
    )


@app.post("/fibonacci/reset")
def fibonacci_reset():
    session.pop("fib_a", None)
    session.pop("fib_b", None)
    session.pop("fib_step", None)
    session["fib_score"] = 0
    return fibonacci_page()


# 5) Maze game (front-end JS controlled)
@app.get("/maze")
def maze_page():
    return render_template("maze.html")


@app.post("/maze/score")
def maze_score():
    data = request.get_json(force=True)
    score = int(data.get("score", 0))
    session["maze_best"] = max(int(session.get("maze_best", 0)), score)
    return jsonify({"ok": True, "best": session["maze_best"]})


@app.get("/maze/best")
def maze_best():
    return jsonify({"best": int(session.get("maze_best", 0))})


if __name__ == "__main__":
    app.run(debug=True)
