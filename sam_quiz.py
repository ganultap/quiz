from flask import Flask, render_template_string, request, jsonify
import random
import json
import re

app = Flask(__name__)

# --- CONFIGURATION & LIMITS ---
DIFFICULTY_LIMITS = {
    'easy': 20,
    'medium': 50,
    'hard': 100
}

# --- DYNAMIC QUESTION GENERATORS ---

def generate_addition_questions(difficulty, count):
    ranges = {'easy': (1, 20), 'medium': (10, 50), 'hard': (20, 100)}
    min_val, max_val = ranges[difficulty]
    questions, used = [], set()
    while len(questions) < count:
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, max_val)
        q = f"What is {a} + {b}?"
        ans = str(a + b)
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_subtraction_questions(difficulty, count):
    questions, used = [], set()
    while len(questions) < count:
        if difficulty == 'easy':
            a = random.randint(5, 20)
            b = random.randint(1, a)
        elif difficulty == 'medium':
            a = random.randint(20, 50)
            b = random.randint(5, a - 5)
        else: # hard
            a = random.randint(50, 100)
            b = random.randint(10, a - 10)
            while (a % 10) >= (b % 10): # Force regrouping
                b = random.randint(10, a - 10)
        q, ans = f"What is {a} - {b}?", str(a - b)
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_multiplication_questions(difficulty, count):
    ranges = {'easy': (1, 5), 'medium': (2, 10), 'hard': (5, 12)}
    min_val, max_val = ranges[difficulty]
    questions, used = [], set()
    while len(questions) < count:
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, max_val)
        q = f"{a} × {b} = ?"
        ans = str(a * b)
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_division_questions(difficulty, count):
    ranges = {'easy': (1, 5), 'medium': (2, 10), 'hard': (5, 12)}
    min_val, max_val = ranges[difficulty]
    questions, used = [], set()
    while len(questions) < count:
        divisor = random.randint(min_val, max_val)
        quotient = random.randint(min_val, max_val)
        num = divisor * quotient
        q = f"{num} ÷ {divisor} = ?"
        ans = str(quotient)
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_word_problem_questions(difficulty, count):
    # Use named functions instead of lambdas to avoid closure issues
    def calc_easy_add(params):
        return params[0] + params[1]
    def calc_easy_sub(params):
        return params[0] - params[1]
    def calc_medium_mul(params):
        return params[0] * params[1]
    def calc_medium_sub(params):
        return params[0] - params[1]
    def calc_hard_distribute(params):
        return params[0] - (params[1] * params[2])
    def calc_hard_share(params):
        return params[0] // params[1]
    
    templates = {
        'easy': [
            ("Sam has {a} pencils. He finds {b} more. How many pencils does he have now?", calc_easy_add),
            ("There are {a} apples. {b} are eaten. How many apples are left?", calc_easy_sub),
        ],
        'medium': [
            ("There are {a} boxes. Each box has {b} candies. How many candies are there in all?", calc_medium_mul),
            ("A shop has {a} toys. It sells {b} toys. How many toys are left?", calc_medium_sub),
        ],
        'hard': [
            ("Sam has {a} candies. He gives {b} candies to each of {c} children. How many candies are left?", calc_hard_distribute),
            ("There are {a} candies shared equally among {b} children. How many candies does each child get?", calc_hard_share),
        ]
    }
    
    questions, used = [], set()
    template_list = templates[difficulty]
    
    # Pre-generate parameter ranges
    if difficulty == 'hard':
        param_ranges = [
            [(i, j, k) for i in range(20, 101) for j in range(2, 11) for k in range(2, 6) if i > j*k+5],
            [(i, j) for i in range(10, 121) for j in range(2, 13) if i % j == 0]
        ]
    elif difficulty == 'medium':
        param_ranges = [
            [(i, j) for i in range(5, 21) for j in range(2, 11)],
            [(i, j) for i in range(10, 31) for j in range(2, i)]
        ]
    else:
        param_ranges = [
            [(i, j) for i in range(1, 21) for j in range(1, 21)],
            [(i, j) for i in range(5, 21) for j in range(1, i)]
        ]
    
    while len(questions) < count:
        idx = len(questions) % len(template_list)
        temp, func = template_list[idx]
        params = random.choice(param_ranges[idx])
        
        q = temp.format(a=params[0], b=params[1], c=params[2] if len(params)>2 else 0)
        ans = str(func(params))
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_place_value_questions(difficulty, count):
    ranges = {
        'easy': (10, 99, 'tens|ones'), 
        'medium': (100, 999, 'hundreds|tens|ones'), 
        'hard': (1000, 5000, 'thousands|hundreds')
    }
    min_num, max_num, places = ranges.get(difficulty)
    questions, used = [], set()
    while len(questions) < count:
        num = random.randint(min_num, max_num)
        place = random.choice(places.split('|'))
        if place == 'tens':
            q, ans = f"What digit is in the tens place of {num}?", str(num // 10 % 10)
        elif place == 'ones':
            q, ans = f"What digit is in the ones place of {num}?", str(num % 10)
        elif place == 'hundreds':
            digit = num // 100 % 10
            q, ans = f"What is the value of the hundreds place in {num}?", str(digit * 100)
        elif place == 'thousands':
            digit = num // 1000 % 10
            q, ans = f"What is the value of the thousands place in {num}?", str(digit * 1000)
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def generate_patterns_questions(difficulty, count):
    patterns = {
        'easy': [lambda: ("2, 4, 6, ?", "8"), lambda: ("5, 10, 15, ?", "20")],
        'medium': [lambda: ("3, 6, 9, ?", "12"), lambda: ("7, 14, 21, ?", "28")],
        'hard': [lambda: ("Squares: 4, 9, 16, ?", "25"), lambda: ("2, 6, 18, ?", "54")]
    }
    questions, used = [], set()
    while len(questions) < count:
        q, ans = random.choice(patterns[difficulty])()
        if q not in used:
            used.add(q)
            questions.append((q, ans))
    return questions

def is_appropriate_difficulty(q_text, difficulty):
    numbers = [int(n) for n in re.findall(r'\d+', q_text)]
    if not numbers: return True
    return max(numbers) <= DIFFICULTY_LIMITS[difficulty]

def generate_questions(difficulty='medium', num_questions=20):
    topic_gens = [
        lambda: generate_addition_questions(difficulty, 3),
        lambda: generate_subtraction_questions(difficulty, 3),
        lambda: generate_multiplication_questions(difficulty, 3),
        lambda: generate_division_questions(difficulty, 3),
        lambda: generate_word_problem_questions(difficulty, 3),
        lambda: generate_place_value_questions(difficulty, 3),
        lambda: generate_patterns_questions(difficulty, 2)
    ]
    all_questions = []
    for gen in topic_gens:
        all_questions.extend(gen())
    random.shuffle(all_questions)
    
    final_questions = []
    for q, ans in all_questions:
        final_questions.append({"question": q, "answer": ans, "type": difficulty})
    return final_questions[:num_questions]

# --- FLASK ROUTES ---

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate')
def generate():
    difficulty = request.args.get('difficulty', 'medium')
    if difficulty not in ['easy', 'medium', 'hard']:
        difficulty = 'medium'
    questions = generate_questions(difficulty)
    return jsonify(questions)

# --- HIGH SCHOOL MATH QUIZ (30 Questions - Grid Mode) ---
def generate_hs_math_questions(difficulty='medium'):
    import math
    questions = []
    
    if difficulty == 'easy':
        # Same as SAM Quiz Bee Hard - Addition, Subtraction, Multiplication, Division, Word Problems, Patterns
        topic_gens = [
            (lambda: generate_addition_questions('hard', 3), "Addition", 20),
            (lambda: generate_subtraction_questions('hard', 3), "Subtraction", 20),
            (lambda: generate_multiplication_questions('hard', 3), "Multiplication", 20),
            (lambda: generate_division_questions('hard', 3), "Division", 20),
            (lambda: generate_word_problem_questions('hard', 3), "Word Problems", 60),
            (lambda: generate_place_value_questions('hard', 3), "Place Value", 20),
            (lambda: generate_patterns_questions('hard', 2), "Patterns", 20)
        ]
        for gen_func, topic, timer in topic_gens:
            for q, ans in gen_func():
                questions.append({"question": q, "answer": ans, "topic": topic, "timer": timer, "solved": False})
        # Add more mixed questions up to 30
        for _ in range(13):
            qtype = random.randint(1, 4)
            if qtype == 1:
                a = random.randint(10, 100)
                b = random.randint(10, 100)
                questions.append({"question": f"What is {a} + {b}?", "answer": str(a+b), "topic": "Addition", "timer": 20, "solved": False})
            elif qtype == 2:
                a = random.randint(20, 100)
                b = random.randint(10, a-10)
                questions.append({"question": f"What is {a} - {b}?", "answer": str(a-b), "topic": "Subtraction", "timer": 20, "solved": False})
            elif qtype == 3:
                a = random.randint(5, 12)
                b = random.randint(5, 12)
                questions.append({"question": f"{a} × {b} = ?", "answer": str(a*b), "topic": "Multiplication", "timer": 20, "solved": False})
            else:
                b = random.randint(5, 12)
                a = b * random.randint(3, 10)
                questions.append({"question": f"{a} ÷ {b} = ?", "answer": str(a//b), "topic": "Division", "timer": 20, "solved": False})
    
    elif difficulty == 'medium':
        # Algebra - Linear equations (10 questions)
        for _ in range(10):
            a = random.randint(2, 12)
            b = random.randint(5, 30)
            x = random.randint(2, 10)
            c = a * x + b
            questions.append({
                "question": f"Solve for x: {a}x + {b} = {c}",
                "answer": str(x),
                "topic": "Algebra",
                "timer": 60,
                "solved": False
            })
        # Geometry - Area & Perimeter (10 questions)
        for _ in range(10):
            side = random.randint(3, 12)
            if random.choice([True, False]):
                questions.append({
                    "question": f"What is the area of a square with side {side}?",
                    "answer": str(side * side),
                    "topic": "Geometry",
                    "timer": 60,
                    "solved": False
                })
            else:
                questions.append({
                    "question": f"What is the perimeter of a square with side {side}?",
                    "answer": str(side * 4),
                    "topic": "Geometry",
                    "timer": 60,
                    "solved": False
                })
        # Integers & Operations (10 questions)
        for _ in range(10):
            a = random.randint(-10, 10)
            b = random.randint(-10, 10)
            if a >= 0 and b >= 0:
                questions.append({
                    "question": f"What is ({a}) + ({b})?",
                    "answer": str(a + b),
                    "topic": "Integers",
                    "timer": 60,
                    "solved": False
                })
            else:
                questions.append({
                    "question": f"What is ({a}) × ({b})?",
                    "answer": str(a * b),
                    "topic": "Integers",
                    "timer": 60,
                    "solved": False
                })
    
    else:  # difficulty == 'hard'
        # Linear equations with larger numbers (10 questions)
        for _ in range(10):
            a = random.randint(3, 15)
            b = random.randint(10, 50)
            x = random.randint(5, 20)
            c = a * x + b
            questions.append({
                "question": f"Solve for x: {a}x + {b} = {c}",
                "answer": str(x),
                "topic": "Algebra",
                "timer": 120,
                "solved": False
            })
        # Exponents & Powers (10 questions)
        for _ in range(10):
            base = random.randint(2, 8)
            exp = random.randint(2, 5)
            questions.append({
                "question": f"Evaluate: {base}^{exp}",
                "answer": str(int(math.pow(base, exp))),
                "topic": "Exponents",
                "timer": 120,
                "solved": False
            })
        # Geometry - Triangles only (10 questions) - removed circle for hard mode
        for _ in range(10):
            base = random.randint(4, 15)
            height = random.randint(3, 12)
            questions.append({
                "question": f"Area of triangle with base {base} and height {height}?",
                "answer": str(round((base * height) / 2)),
                "topic": "Geometry",
                "timer": 120,
                "solved": False
            })

    random.shuffle(questions)
    return questions[:30]  # Ensure exactly 30 questions

@app.route('/generate_hs')
def generate_hs():
    difficulty = request.args.get('difficulty', 'medium')
    return jsonify(generate_hs_math_questions(difficulty))

# --- ORIGINAL HTML TEMPLATE ---
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SAM Quiz Bee - Grade 2</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/sweetalert2@11"></script>
    <style>
        body { font-family: 'Poppins', sans-serif; }
        .gradient-bg { background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%); }
        .glass-card { backdrop-filter: blur(20px); background: rgba(20, 20, 40, 0.8); border: 1px solid rgba(255, 255, 255, 0.1); box-shadow: 0 25px 45px rgba(0,0,0,0.3); }
        .progress-fill { transition: width 0.3s ease; }
        .fixed-width-timer { font-family: 'Courier New', monospace; font-weight: bold; width: 6ch; text-align: center; display: inline-flex; align-items: center; justify-content: center; }
        @keyframes bounce { 0%, 20%, 50%, 80%, 100% { transform: translateY(0); } 40% { transform: translateY(-10px); } 60% { transform: translateY(-5px); } }
        .bounce { animation: bounce 1s infinite; }
    </style>
</head>
<body class="gradient-bg min-h-screen text-white flex flex-col items-center justify-center p-4">
    <div id="homeScreen" class="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-8 p-8 glass-card rounded-3xl shadow-2xl text-center">
        <div class="group">
            <button id="samQuizBtn" class="w-full h-64 bg-gradient-to-br from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 rounded-2xl shadow-2xl shadow-emerald-500/30 hover:shadow-emerald-400/50 transform hover:scale-105 transition-all duration-500 p-8 text-2xl font-bold flex flex-col items-center justify-center">
                <div class="text-5xl mb-4">🎯</div>
                <div>SAM Quiz Bee</div>
                <div class="text-sm opacity-90 mt-2">(Grade 2 • Sequential)</div>
            </button>
        </div>
        <div class="group">
            <button id="highSchoolBtn" onclick="showHSDifficulty()" class="w-full h-64 bg-gradient-to-br from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 rounded-2xl shadow-2xl shadow-purple-500/30 hover:shadow-purple-400/50 transform hover:scale-105 transition-all duration-500 p-8 text-2xl font-bold flex flex-col items-center justify-center">
                <div class="text-5xl mb-4">🎓</div>
                <div>High School Quiz</div>
                <div class="text-sm opacity-90 mt-2">(30-Card Grid Mode)</div>
            </button>
        </div>
    </div>

    <!-- High School Difficulty Selector -->
    <div id="hsDifficultySelector" class="w-full max-w-md glass-card rounded-3xl p-8 shadow-2xl text-center hidden">
        <div class="bounce mb-8">
            <h1 class="text-4xl md:text-5xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-cyan-400 bg-clip-text text-transparent mb-4 drop-shadow-lg">🎓 High School Quiz</h1>
            <p class="text-xl opacity-90 mb-8">Select Difficulty</p>
        </div>
        <div class="space-y-4">
            <select id="hsDifficulty" class="w-full p-4 rounded-2xl bg-slate-800/50 backdrop-blur-lg text-purple-100 text-lg font-semibold border border-slate-500/50 focus:outline-none focus:ring-4 ring-purple-400/50 focus:border-purple-400">
                <option value="easy">🟢 Easy</option>
                <option value="medium" selected>🟡 Medium</option>
                <option value="hard">🔴 Hard</option>
            </select>
            <button id="hsStartBtn" class="w-full bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-600 hover:to-indigo-700 text-xl font-bold py-5 px-8 rounded-2xl shadow-2xl shadow-purple-500/25 hover:shadow-purple-400/50 transform hover:scale-105 transition-all duration-300">🚀 Start Quiz</button>
            <button id="hsBackBtn" class="w-full bg-slate-600/50 hover:bg-slate-500/50 text-sm py-3 px-6 rounded-xl transition-all duration-300 mt-4">← Back to Home</button>
        </div>
    </div>

    <!-- High School Quiz Board (30 Cards) -->
    <div id="hsBoard" class="w-full max-w-6xl hidden">
        <div class="flex justify-between items-center mb-6">
            <button onclick="showHome()" class="bg-slate-600 hover:bg-slate-500 px-4 py-2 rounded-xl font-bold">← Back</button>
            <h2 class="text-3xl font-bold text-purple-400">Question Grid</h2>
            <div class="bg-purple-900/50 px-6 py-2 rounded-full border border-purple-500">
                Score: <span id="hsScoreDisplay" class="font-bold">0</span>/30
            </div>
        </div>
        <div id="cardGrid" class="grid grid-cols-5 md:grid-cols-6 gap-3"></div>
    </div>

    <!-- High School Quiz Screen -->
    <div id="hsQuizScreen" class="w-full max-w-2xl glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-purple-500/50 hidden">
        <div class="mb-6">
            <div class="flex justify-between items-center mb-2">
                <div id="hsQLabel" class="text-purple-400 font-bold uppercase tracking-widest text-sm"></div>
                <div id="hsTimerText" class="font-mono font-bold text-xl text-orange-400">0s</div>
            </div>
            <div class="w-full bg-gray-700 h-3 rounded-full overflow-hidden">
                <div id="hsTimerBar" class="bg-gradient-to-r from-orange-500 to-red-600 h-full w-full"></div>
            </div>
        </div>
        <div id="hsQuestionText" class="text-3xl font-semibold text-center mb-10 py-10 bg-white/10 rounded-2xl"></div>
        <input type="text" id="hsAnsInput" class="w-full p-5 rounded-2xl bg-white text-black text-3xl text-center font-bold mb-6 focus:ring-4 ring-purple-500 outline-none" placeholder="Enter answer">
        <div class="flex gap-4">
            <button id="hsSubmitBtn" class="flex-1 bg-purple-600 py-4 rounded-xl font-bold text-xl hover:bg-purple-500 transition">Submit Answer</button>
        </div>
    </div>

    <div id="difficultySelector" class="w-full max-w-md glass-card rounded-3xl p-8 shadow-2xl text-center hidden">
        <div class="bounce mb-8">
            <h1 class="text-4xl md:text-5xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mb-4 drop-shadow-lg">🎯 SAM Quiz Bee</h1>
            <p class="text-xl opacity-90 mb-8">Grade 2 Math Challenge</p>
        </div>
        <div class="space-y-4">
            <select id="difficulty" class="w-full p-4 rounded-2xl bg-slate-800/50 backdrop-blur-lg text-cyan-100 text-lg font-semibold border border-slate-500/50 focus:outline-none focus:ring-4 ring-cyan-400/50 focus:border-cyan-400">
                <option value="easy">🟢 Easy (60s per question)</option>
                <option value="medium" selected>🟡 Medium (2min per question)</option>
                <option value="hard">🔴 Hard (3min per question)</option>
            </select>
            <button id="startBtn" class="w-full bg-gradient-to-r from-cyan-500 to-purple-600 hover:from-cyan-600 hover:to-purple-700 text-xl font-bold py-5 px-8 rounded-2xl shadow-2xl shadow-cyan-500/25 hover:shadow-cyan-400/50 transform hover:scale-105 transition-all duration-300">🚀 Start Quiz</button>
            <button id="samBackBtn" class="w-full bg-slate-600/50 hover:bg-slate-500/50 text-sm py-3 px-6 rounded-xl transition-all duration-300 mt-4">← Back to Home</button>
        </div>
    </div>

    <div id="quizScreen" class="w-full max-w-2xl glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-slate-700/50 hidden">
        <div class="text-center mb-8">
            <h2 class="text-3xl font-bold mb-2">Question <span id="questionNum">1</span>/20</h2>
            <div class="flex flex-col items-center space-y-2 mb-4">
                <div class="flex justify-center items-center space-x-4 w-full">
                    <div id="timer" class="text-3xl font-bold bg-yellow-500 text-black px-8 py-3 rounded-xl w-24 text-center flex items-center justify-center fixed-width-timer">120</div>
                    <div class="flex-1 bg-white/20 rounded-xl h-3">
                        <div id="timerProgress" class="bg-gradient-to-r from-orange-400 to-red-500 h-3 rounded-xl transition-all duration-1000 ease-linear" style="width: 100%"></div>
                    </div>
                </div>
                <div class="w-full bg-white/20 rounded-xl h-4">
                    <div id="progress" class="progress-fill bg-gradient-to-r from-green-400 to-blue-500 h-4 rounded-xl" style="width: 5%"></div>
                </div>
            </div>
            <div id="streak" class="text-2xl font-semibold text-yellow-300 hidden">🔥 Streak: <span id="streakCount">0</span></div>
        </div>
        <div id="questionContainer" class="text-2xl md:text-3xl font-semibold text-center mb-8 min-h-[120px] bg-white/10 rounded-2xl p-6 relative">
            <div id="difficultyBadge" class="absolute top-2 right-2 px-3 py-1 rounded-full text-xs font-bold hidden"></div>
            <div id="question" class="flex items-center justify-center min-h-[80px]"></div>
        </div>
        <input type="text" id="answerInput" class="w-full p-6 text-xl md:text-2xl font-bold text-center rounded-3xl bg-white/30 backdrop-blur-lg border-2 border-white/50 focus:border-yellow-400 focus:outline-none focus:ring-4 ring-yellow-400/50 text-black placeholder:text-white/70" placeholder="Type your answer..." autocomplete="off">
        <div class="flex justify-center space-x-4 mt-8">
            <button id="submitBtn" class="flex-1 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-xl font-bold py-4 px-6 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300">✅ Submit</button>
            <button id="skipBtn" class="flex-1 bg-gradient-to-r from-gray-500 to-gray-600 hover:from-gray-600 hover:to-gray-700 text-xl font-bold py-4 px-6 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300">⏭️ Skip</button>
        </div>
    </div>

    <div id="endScreen" class="w-full max-w-md glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-slate-700/50 text-center hidden">
        <canvas id="confetti" class="w-full h-64 mx-auto mb-8"></canvas>
        <h2 id="finalScore" class="text-5xl font-bold bg-gradient-to-r from-yellow-400 to-pink-500 bg-clip-text text-transparent mb-4">20/20</h2>
        <div id="performance" class="text-2xl font-semibold mb-8"></div>
        <button id="replayBtn" class="w-full bg-gradient-to-r from-green-400 to-blue-500 hover:from-green-500 hover:to-blue-600 text-xl font-bold py-5 px-8 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300">🔄 Play Again</button>
    </div>

    <script>
        let questions = [], currentQuestion = 0, score = 0, streak = 0, timerVal = 0, timerInterval;
        const difficulties = { easy: 60, medium: 120, hard: 180 };

        document.getElementById('samQuizBtn').onclick = () => { document.getElementById('homeScreen').classList.add('hidden'); document.getElementById('difficultySelector').classList.remove('hidden'); };
        document.getElementById('samBackBtn').onclick = () => { document.getElementById('difficultySelector').classList.add('hidden'); document.getElementById('homeScreen').classList.remove('hidden'); };
        document.getElementById('startBtn').onclick = startQuiz;
        document.getElementById('submitBtn').onclick = submitAnswer;
        document.getElementById('skipBtn').onclick = () => skipQuestion('Skipped');
        document.getElementById('replayBtn').onclick = () => location.reload();
        document.getElementById('answerInput').onkeypress = (e) => { if (e.key === 'Enter') submitAnswer(); };

        async function startQuiz() {
            const diff = document.getElementById('difficulty').value;
            const res = await fetch(`/generate?difficulty=${diff}`);
            questions = await res.json();
            document.getElementById('difficultySelector').classList.add('hidden');
            document.getElementById('quizScreen').classList.remove('hidden');
            loadQuestion();
        }

        function loadQuestion() {
            if (currentQuestion >= questions.length) { endQuiz(); return; }
            const q = questions[currentQuestion];
            document.getElementById('question').innerHTML = q.question;
            const badge = document.getElementById('difficultyBadge');
            badge.textContent = q.type.toUpperCase();
            badge.className = `absolute top-2 right-2 px-3 py-1 rounded-full text-xs font-bold ${q.type === 'easy' ? 'bg-green-400' : q.type === 'medium' ? 'bg-yellow-400' : 'bg-red-400'}`;
            badge.classList.remove('hidden');
            document.getElementById('questionNum').textContent = currentQuestion + 1;
            document.getElementById('answerInput').value = '';
            document.getElementById('answerInput').focus();
            updateProgress();
            startTimer(difficulties[q.type]);
        }

        function startTimer(seconds) {
            const maxTime = seconds;
            timerVal = seconds;
            document.getElementById('timer').textContent = timerVal;
            clearInterval(timerInterval);
            timerInterval = setInterval(() => {
                timerVal--;
                document.getElementById('timer').textContent = timerVal;
                document.getElementById('timerProgress').style.width = (timerVal / maxTime * 100) + '%';
                if (timerVal <= 0) { skipQuestion('Time up!'); }
            }, 1000);
        }

        async function submitAnswer() {
            let user = document.getElementById('answerInput').value.trim().toLowerCase();
            let correct = questions[currentQuestion].answer.toLowerCase();
            if (user === correct) {
                score++; streak++;
                await Swal.fire({ icon: 'success', title: 'Correct!', timer: 800, showConfirmButton: false });
                document.getElementById('streakCount').textContent = streak;
                document.getElementById('streak').classList.remove('hidden');
            } else {
                streak = 0;
                document.getElementById('streak').classList.add('hidden');
                await Swal.fire({ icon: 'error', title: 'Wrong!', text: `Correct: ${questions[currentQuestion].answer}`, timer: 1200, showConfirmButton: false });
            }
            nextQuestion();
        }

        function skipQuestion(reason) {
            streak = 0; document.getElementById('streak').classList.add('hidden');
            nextQuestion();
        }

        function nextQuestion() {
            clearInterval(timerInterval);
            currentQuestion++;
            loadQuestion();
        }

        function updateProgress() {
            document.getElementById('progress').style.width = (currentQuestion / questions.length * 100) + '%';
        }

        function endQuiz() {
            document.getElementById('quizScreen').classList.add('hidden');
            document.getElementById('endScreen').classList.remove('hidden');
            document.getElementById('finalScore').textContent = `${score}/${questions.length}`;
            const perc = (score / questions.length) * 100;
            document.getElementById('performance').textContent = perc >= 80 ? '🏆 Quiz Master!' : '👍 Great Effort!';
            drawConfetti();
        }

        function drawConfetti() {
            const canvas = document.getElementById('confetti');
            const ctx = canvas.getContext('2d');
            canvas.width = 400; canvas.height = 250;
            const pieces = [];
            for(let i=0; i<50; i++) pieces.push({x:Math.random()*400, y:Math.random()*250, r:Math.random()*4+2, c:`hsl(${Math.random()*360},100%,50%)`});
            function anim() {
                ctx.clearRect(0,0,400,250);
                pieces.forEach(p => { p.y += 2; if(p.y > 250) p.y = 0; ctx.fillStyle=p.c; ctx.fillRect(p.x, p.y, p.r, p.r); });
                requestAnimationFrame(anim);
            }
            anim();
        }

        // --- HIGH SCHOOL QUIZ FUNCTIONS ---
        let hsQuestions = [], hsCurrentIndex = 0, hsScore = 0, hsTimerVal = 0, hsMaxTime = 0, hsTimerInterval;

        document.getElementById('hsBackBtn').onclick = () => { document.getElementById('hsDifficultySelector').classList.add('hidden'); document.getElementById('homeScreen').classList.remove('hidden'); };
        document.getElementById('hsStartBtn').onclick = startHS;

        function showHSDifficulty() {
            document.getElementById('homeScreen').classList.add('hidden');
            document.getElementById('hsDifficultySelector').classList.remove('hidden');
        }

        function showHome() {
            document.getElementById('homeScreen').classList.remove('hidden');
            document.getElementById('hsDifficultySelector').classList.add('hidden');
            document.getElementById('hsBoard').classList.add('hidden');
            document.getElementById('hsQuizScreen').classList.add('hidden');
        }

        async function startHS() {
            const diff = document.getElementById('hsDifficulty').value;
            const res = await fetch(`/generate_hs?difficulty=${diff}`);
            hsQuestions = await res.json();
            hsScore = 0;
            document.getElementById('hsDifficultySelector').classList.add('hidden');
            document.getElementById('hsBoard').classList.remove('hidden');
            renderHSGrid();
        }

        function renderHSGrid() {
            const grid = document.getElementById('cardGrid');
            grid.innerHTML = '';
            hsQuestions.forEach((q, i) => {
                const btn = document.createElement('button');
                let btnClass = 'h-20 rounded-xl font-bold border-2 transition-all ';
                if (q.solved && !q.wrong) {
                    // Correct answer - green with checkmark
                    btnClass += 'bg-green-600 border-green-500 opacity-50 cursor-not-allowed';
                    btn.innerText = '✓';
                } else if (q.solved && q.wrong) {
                    // Wrong answer - red with X
                    btnClass += 'bg-red-600 border-red-500 opacity-70 cursor-not-allowed';
                    btn.innerText = '✗';
                } else {
                    // Not solved yet
                    btnClass += 'border-purple-500/30 hover:border-purple-400 hover:bg-purple-500/20';
                    btn.innerText = i + 1;
                }
                btn.className = btnClass;
                btn.onclick = () => { if(!q.solved) openHSQuestion(i); };
                grid.appendChild(btn);
            });
            document.getElementById('hsScoreDisplay').innerText = hsScore;
        }

        function openHSQuestion(index) {
            hsCurrentIndex = index;
            const q = hsQuestions[hsCurrentIndex];
            document.getElementById('hsBoard').classList.add('hidden');
            document.getElementById('hsQuizScreen').classList.remove('hidden');
            
            document.getElementById('hsQuestionText').innerText = q.question;
            document.getElementById('hsQLabel').innerText = q.topic;
            document.getElementById('hsAnsInput').value = '';
            document.getElementById('hsAnsInput').focus();
            
            startHSTimer(q.timer);

            document.getElementById('hsSubmitBtn').onclick = checkHSAnswer;
            document.getElementById('hsAnsInput').onkeypress = (e) => { if(e.key === 'Enter') checkHSAnswer(); };
        }

        function startHSTimer(secs) {
            clearInterval(hsTimerInterval);
            hsTimerVal = secs;
            hsMaxTime = secs;
            updateHSTimerUI();
            
            hsTimerInterval = setInterval(() => {
                hsTimerVal--;
                updateHSTimerUI();
                
                if(hsTimerVal <= 0) {
                    clearInterval(hsTimerInterval);
                    handleHSResult(false, true);
                }
            }, 1000);
        }

        function updateHSTimerUI() {
            document.getElementById('hsTimerText').innerText = hsTimerVal + 's';
            const percentage = (hsTimerVal / hsMaxTime) * 100;
            document.getElementById('hsTimerBar').style.width = percentage + '%';
            
            if (percentage < 25) {
                document.getElementById('hsTimerBar').classList.replace('from-orange-500', 'from-red-600');
            }
        }

        function checkHSAnswer() {
            const userAns = document.getElementById('hsAnsInput').value.trim();
            const correctAns = hsQuestions[hsCurrentIndex].answer;
            handleHSResult(userAns === correctAns, false);
        }

        function handleHSResult(isCorrect, isTimeUp) {
            clearInterval(hsTimerInterval);
            hsQuestions[hsCurrentIndex].solved = true;
            hsQuestions[hsCurrentIndex].wrong = !isCorrect;  // Track wrong answers

            if (isCorrect) {
                hsScore++;
                Swal.fire({ icon: 'success', title: 'Correct!', timer: 1000, showConfirmButton: false }).then(closeHSQuiz);
            } else {
                const msg = isTimeUp ? "Time's up!" : "Incorrect answer.";
                Swal.fire({ 
                    icon: 'error', 
                    title: msg, 
                    text: `The correct answer was: ${hsQuestions[hsCurrentIndex].answer}`,
                    confirmButtonText: 'Next'
                }).then(closeHSQuiz);
            }
        }

        function closeHSQuiz() {
            document.getElementById('hsQuizScreen').classList.add('hidden');
            document.getElementById('hsBoard').classList.remove('hidden');
            renderHSGrid();
            
            if(hsQuestions.every(q => q.solved)) {
                Swal.fire({
                    title: 'Board Cleared!',
                    text: `Final High School Score: ${hsScore}/30`,
                    icon: 'success',
                    confirmButtonText: 'Finish'
                }).then(() => location.reload());
            }
        }
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True, port=5001)