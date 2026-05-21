import random
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

# База вопросов, разделенная строго по твоей схеме: Курсы -> Части
COURSES_DATA = {
    "1": {  # Первый курс
        "1": [  # Часть 1
            {"id": 101, "text": "Вопрос 1 курса, 1 части: Сколько столпов в Исламе?", "options": ["3", "5", "7", "10"], "correct": "5"},
            {"id": 102, "text": "Вопрос 1 курса, 1 части: В каком городе родился Пророк Мухаммад (мир ему)?", "options": ["Медина", "Мекка", "Каир", "Куфа"], "correct": "Мекка"}
        ],
        "2": [  # Часть 2
            {"id": 103, "text": "Вопрос 1 курса, 2 части: В каком месяце мусульмане держат обязательный пост?", "options": ["Рамадан", "Раджаб", "Шавваль"], "correct": "Рамадан"}
        ],
        "3": [  # Часть 3
            {"id": 104, "text": "Вопрос 1 курса, 3 части: Сколько обязательных намазов в день?", "options": ["3", "4", "5", "6"], "correct": "5"}
        ],
        "final": [  # Итоговый тест 1 курса
            {"id": 105, "text": "ИТОГОВЫЙ ТЕСТ 1 КУРСА: Какая книга главная в Исламе?", "options": ["Коран", "Таурат", "Инджиль"], "correct": "Коран"}
        ]
    },
    "2": {  # Второй курс (куда переводит синяя стрелка)
        "1": [
            {"id": 201, "text": "Вопрос 2 курса, 1 части: Как звали первого халифа Ислама?", "options": ["Умар", "Абу Бакр", "Усман", "Али"], "correct": "Абу Бакр"}
        ]
    }
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Исламская Платформа — Тесты по твоей схеме</title>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f7f6; color: #333; padding: 30px; }
        .container { max-width: 650px; background: white; padding: 30px; margin: 0 auto; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border-top: 6px solid #2ecc71; }
        h1 { color: #2c3e50; text-align: center; font-size: 22px; margin-bottom: 5px; }
        .subtitle { text-align: center; color: #7f8c8d; font-size: 14px; margin-bottom: 25px; }
        .question { margin-bottom: 25px; padding: 15px; background: #fafafa; border-radius: 8px; border-left: 5px solid #3498db; }
        .q-text { font-weight: bold; margin-bottom: 12px; font-size: 16px; }
        .option { margin: 8px 0; display: block; cursor: pointer; font-size: 15px; }
        .option input { margin-right: 10px; }
        .btn { display: block; width: 100%; background: #2ecc71; color: white; border: none; padding: 12px; font-size: 16px; font-weight: bold; border-radius: 8px; cursor: pointer; margin-top: 20px; }
        .btn:hover { background: #27ae60; }
        #result { margin-top: 25px; padding: 20px; border-radius: 8px; text-align: center; font-weight: bold; display: none; font-size: 18px; }
        .success { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .danger { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .gramota { background: linear-gradient(135deg, #fffcf0 0%, #fff7d6 100%); border: 3px double #f1c40f; padding: 20px; margin-top: 15px; border-radius: 10px; color: #b7950b; font-family: 'Georgia', serif; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Курс {{ course_id }} — Часть {{ part_title }}</h1>
        <div class="subtitle">По схеме: Проходной балл 65% | При завале — возврат назад желтой стрелкой</div>
        <form id="quiz-form">
            {% for q in questions %}
            <div class="question">
                <div class="q-text">{{ loop.index }}. {{ q.text }}</div>
                {% for opt in q.options %}
                <label class="option">
                    <input type="radio" name="q_{{ q.id }}" value="{{ opt }}" required> {{ opt }}
                </label>
                {% endfor %}
            </div>
            {% endfor %}
            <button type="button" class="btn" onclick="sendAnswers()">Проверить результат по схеме</button>
        </form>
        <div id="result"></div>
    </div>

    <script>
        function sendAnswers() {
            let form = document.getElementById('quiz-form');
            let formData = new FormData(form);
            let answers = {};
            for (let [key, value] of formData.entries()) { answers[key.replace('q_', '')] = value; }

            fetch('/api/submit_test?course={{ course_id }}&part={{ part_id }}', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ answers: answers })
            })
            .then(res => res.json())
            .then(data => {
                let resDiv = document.getElementById('result');
                resDiv.style.display = 'block';
                resDiv.className = data.passed ? 'success' : 'danger';
                resDiv.innerHTML = data.message;
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
@app.route('/course/<course_id>/part/<part_id>')
def view_test(course_id="1", part_id="1"):
    course = COURSES_DATA.get(course_id, COURSES_DATA["1"])
    questions = course.get(part_id, course["1"])
    part_title = "Итоговый тест" if part_id == "final" else f"{part_id}-я часть"
    return render_template_string(HTML_TEMPLATE, questions=questions, course_id=course_id, part_id=part_id, part_title=part_title)

@app.route('/api/submit_test', methods=['POST'])
def submit_test():
    course_id = request.args.get('course', '1')
    part_id = request.args.get('part', '1')
    data = request.json.get('answers', {})
    
    questions = COURSES_DATA.get(course_id, {}).get(part_id, [])
    if not questions: return jsonify({"message": "Ошибка"})
    
    correct = sum(1 for q in questions if data.get(str(q['id'])) == q['correct'])
    score = (correct / len(questions)) * 100
    passed = score >= 65
    
    if passed:
        if part_id == "final":
            msg = f"🏆 <b>РЕЗУЛЬТАТ: {score}% (Пройдено!)</b><br><br>🟢 Синяя стрелка сработала! Вы переведены на СЛЕДУЮЩИЙ КУРС!<br><div class='gramota'>📜 Оранжевая стрелка: Начислена ПОХВАЛЬНАЯ ГРАМОТА за успешное окончание курса!</div>"
        else:
            next_part = 'final' if part_id == '3' else str(int(part_id) + 1)
            msg = f"🟢 <b>РЕЗУЛЬТАТ: {score}% (Пройдено!)</b><br><br>Зелёная стрелка: Доступ открыт! Переходите к части {next_part} этого курса."
    else:
        msg = f"🟡 <b>РЕЗУЛЬТАТ: {score}% (Не сдано)</b><br><br>Жёлтая стрелка сработала: Возврат назад. Нужно заново подучить эту часть и пересдать тест!"
        
    return jsonify({"passed": passed, "message": msg})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

 