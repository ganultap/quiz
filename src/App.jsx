import { useState, useEffect, useRef } from 'react'
import Swal from 'sweetalert2'
import confetti from 'canvas-confetti'

// --- QUESTION GENERATORS ---

const DIFFICULTY_LIMITS = {
  easy: 20,
  medium: 50,
  hard: 100
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min
}

function shuffleArray(array) {
  const arr = [...array]
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]]
  }
  return arr
}

// SAM Quiz Bee - Grade 2
function generateAdditionQuestions(difficulty, count) {
  const ranges = { easy: [1, 20], medium: [10, 50], hard: [20, 100] }
  const [minVal, maxVal] = ranges[difficulty]
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    const a = randomInt(minVal, maxVal)
    const b = randomInt(minVal, maxVal)
    const q = `What is ${a} + ${b}?`
    const ans = String(a + b)
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generateSubtractionQuestions(difficulty, count) {
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    let a, b
    if (difficulty === 'easy') {
      a = randomInt(5, 20)
      b = randomInt(1, a)
    } else if (difficulty === 'medium') {
      a = randomInt(20, 50)
      b = randomInt(5, a - 5)
    } else {
      a = randomInt(50, 100)
      b = randomInt(10, a - 10)
      while (a % 10 >= b % 10) {
        b = randomInt(10, a - 10)
      }
    }
    const q = `What is ${a} - ${b}?`
    const ans = String(a - b)
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generateMultiplicationQuestions(difficulty, count) {
  const ranges = { easy: [1, 5], medium: [2, 10], hard: [5, 12] }
  const [minVal, maxVal] = ranges[difficulty]
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    const a = randomInt(minVal, maxVal)
    const b = randomInt(minVal, maxVal)
    const q = `${a} × ${b} = ?`
    const ans = String(a * b)
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generateDivisionQuestions(difficulty, count) {
  const ranges = { easy: [1, 5], medium: [2, 10], hard: [5, 12] }
  const [minVal, maxVal] = ranges[difficulty]
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    const divisor = randomInt(minVal, maxVal)
    const quotient = randomInt(minVal, maxVal)
    const num = divisor * quotient
    const q = `${num} ÷ ${divisor} = ?`
    const ans = String(quotient)
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generateWordProblemQuestions(difficulty, count) {
  const templates = {
    easy: [
      (a, b) => ({ q: `Sam has ${a} pencils. He finds ${b} more. How many pencils does he have now?`, ans: String(a + b) }),
      (a, b) => ({ q: `There are ${a} apples. ${b} are eaten. How many apples are left?`, ans: String(a - b) })
    ],
    medium: [
      (a, b) => ({ q: `There are ${a} boxes. Each box has ${b} candies. How many candies are there in all?`, ans: String(a * b) }),
      (a, b) => ({ q: `A shop has ${a} toys. It sells ${b} toys. How many toys are left?`, ans: String(a - b) })
    ],
    hard: [
      (a, b, c) => ({ q: `Sam has ${a} candies. He gives ${b} candies to each of ${c} children. How many candies are left?`, ans: String(a - (b * c)) }),
      (a, b) => ({ q: `There are ${a} candies shared equally among ${b} children. How many candies does each child get?`, ans: String(Math.floor(a / b)) })
    ]
  }
  
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    let params
    if (difficulty === 'hard') {
      const a = randomInt(20, 100)
      const b = randomInt(2, 10)
      const c = randomInt(2, 5)
      if (a > b * c + 5) {
        params = [a, b, c]
      } else {
        continue
      }
    } else if (difficulty === 'medium') {
      params = [randomInt(5, 20), randomInt(2, 10)]
    } else {
      params = [randomInt(1, 20), randomInt(1, 20)]
    }
    
    const templateIdx = questions.length % templates[difficulty].length
    const { q, ans } = templates[difficulty][templateIdx](...params)
    
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generatePlaceValueQuestions(difficulty, count) {
  const ranges = {
    easy: [10, 99, ['tens', 'ones']],
    medium: [100, 999, ['hundreds', 'tens', 'ones']],
    hard: [1000, 5000, ['thousands', 'hundreds']]
  }
  
  const [minNum, maxNum, places] = ranges[difficulty]
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    const num = randomInt(minNum, maxNum)
    const place = places[randomInt(0, places.length - 1)]
    let q, ans
    
    if (place === 'tens') {
      q = `What digit is in the tens place of ${num}?`
      ans = String(Math.floor(num / 10) % 10)
    } else if (place === 'ones') {
      q = `What digit is in the ones place of ${num}?`
      ans = String(num % 10)
    } else if (place === 'hundreds') {
      const digit = Math.floor(num / 100) % 10
      q = `What is the value of the hundreds place in ${num}?`
      ans = String(digit * 100)
    } else if (place === 'thousands') {
      const digit = Math.floor(num / 1000) % 10
      q = `What is the value of the thousands place in ${num}?`
      ans = String(digit * 1000)
    }
    
    if (q && !used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generatePatternsQuestions(difficulty, count) {
  const patterns = {
    easy: [
      () => ({ q: "2, 4, 6, ?", ans: "8" }),
      () => ({ q: "5, 10, 15, ?", ans: "20" })
    ],
    medium: [
      () => ({ q: "3, 6, 9, ?", ans: "12" }),
      () => ({ q: "7, 14, 21, ?", ans: "28" })
    ],
    hard: [
      () => ({ q: "Squares: 4, 9, 16, ?", ans: "25" }),
      () => ({ q: "2, 6, 18, ?", ans: "54" })
    ]
  }
  
  const questions = []
  const used = new Set()
  
  while (questions.length < count) {
    const { q, ans } = patterns[difficulty][randomInt(0, patterns[difficulty].length - 1)]()
    if (!used.has(q)) {
      used.add(q)
      questions.push({ question: q, answer: ans })
    }
  }
  return questions
}

function generateSAMQuestions(difficulty = 'medium', numQuestions = 20) {
  const allQuestions = [
    ...generateAdditionQuestions(difficulty, 3),
    ...generateSubtractionQuestions(difficulty, 3),
    ...generateMultiplicationQuestions(difficulty, 3),
    ...generateDivisionQuestions(difficulty, 3),
    ...generateWordProblemQuestions(difficulty, 3),
    ...generatePlaceValueQuestions(difficulty, 3),
    ...generatePatternsQuestions(difficulty, 2)
  ]
  
  return shuffleArray(allQuestions).slice(0, numQuestions).map((q, i) => ({
    ...q,
    type: difficulty,
    solved: false,
    index: i
  }))
}

// High School Math Quiz
function generateHSMathQuestions(difficulty = 'medium') {
  const questions = []
  
  if (difficulty === 'easy') {
    // Same as SAM Quiz Bee Hard
    const topicGens = [
      { gen: () => generateAdditionQuestions('hard', 3), topic: 'Addition', timer: 20 },
      { gen: () => generateSubtractionQuestions('hard', 3), topic: 'Subtraction', timer: 20 },
      { gen: () => generateMultiplicationQuestions('hard', 3), topic: 'Multiplication', timer: 20 },
      { gen: () => generateDivisionQuestions('hard', 3), topic: 'Division', timer: 20 },
      { gen: () => generateWordProblemQuestions('hard', 3), topic: 'Word Problems', timer: 60 },
      { gen: () => generatePlaceValueQuestions('hard', 3), topic: 'Place Value', timer: 20 },
      { gen: () => generatePatternsQuestions('hard', 2), topic: 'Patterns', timer: 20 }
    ]
    
    for (const { gen, topic, timer } of topicGens) {
      for (const q of gen()) {
        questions.push({ ...q, topic, timer, solved: false })
      }
    }
    
    // Add more mixed questions
    for (let i = 0; i < 13; i++) {
      const qtype = randomInt(1, 4)
      if (qtype === 1) {
        const a = randomInt(10, 100)
        const b = randomInt(10, 100)
        questions.push({ question: `What is ${a} + ${b}?`, answer: String(a + b), topic: 'Addition', timer: 20, solved: false })
      } else if (qtype === 2) {
        const a = randomInt(20, 100)
        const b = randomInt(10, a - 10)
        questions.push({ question: `What is ${a} - ${b}?`, answer: String(a - b), topic: 'Subtraction', timer: 20, solved: false })
      } else if (qtype === 3) {
        const a = randomInt(5, 12)
        const b = randomInt(5, 12)
        questions.push({ question: `${a} × ${b} = ?`, answer: String(a * b), topic: 'Multiplication', timer: 20, solved: false })
      } else {
        const b = randomInt(5, 12)
        const a = b * randomInt(3, 10)
        questions.push({ question: `${a} ÷ ${b} = ?`, answer: String(Math.floor(a / b)), topic: 'Division', timer: 20, solved: false })
      }
    }
  } else if (difficulty === 'medium') {
    // Algebra - Linear equations (10 questions)
    for (let i = 0; i < 10; i++) {
      const a = randomInt(2, 12)
      const b = randomInt(5, 30)
      const x = randomInt(2, 10)
      const c = a * x + b
      questions.push({
        question: `Solve for x: ${a}x + ${b} = ${c}`,
        answer: String(x),
        topic: 'Algebra',
        timer: 60,
        solved: false
      })
    }
    // Geometry - Area & Perimeter (10 questions)
    for (let i = 0; i < 10; i++) {
      const side = randomInt(3, 12)
      if (Math.random() > 0.5) {
        questions.push({
          question: `What is the area of a square with side ${side}?`,
          answer: String(side * side),
          topic: 'Geometry',
          timer: 60,
          solved: false
        })
      } else {
        questions.push({
          question: `What is the perimeter of a square with side ${side}?`,
          answer: String(side * 4),
          topic: 'Geometry',
          timer: 60,
          solved: false
        })
      }
    }
    // Integers & Operations (10 questions)
    for (let i = 0; i < 10; i++) {
      const a = randomInt(-10, 10)
      const b = randomInt(-10, 10)
      if (a >= 0 && b >= 0) {
        questions.push({
          question: `What is (${a}) + (${b})?`,
          answer: String(a + b),
          topic: 'Integers',
          timer: 60,
          solved: false
        })
      } else {
        questions.push({
          question: `What is (${a}) × (${b})?`,
          answer: String(a * b),
          topic: 'Integers',
          timer: 60,
          solved: false
        })
      }
    }
  } else { // hard
    // Linear equations with larger numbers (10 questions)
    for (let i = 0; i < 10; i++) {
      const a = randomInt(3, 15)
      const b = randomInt(10, 50)
      const x = randomInt(5, 20)
      const c = a * x + b
      questions.push({
        question: `Solve for x: ${a}x + ${b} = ${c}`,
        answer: String(x),
        topic: 'Algebra',
        timer: 120,
        solved: false
      })
    }
    // Exponents & Powers (10 questions)
    for (let i = 0; i < 10; i++) {
      const base = randomInt(2, 8)
      const exp = randomInt(2, 5)
      questions.push({
        question: `Evaluate: ${base}^${exp}`,
        answer: String(Math.pow(base, exp)),
        topic: 'Exponents',
        timer: 120,
        solved: false
      })
    }
    // Geometry - Triangles only (10 questions) - removed circle
    for (let i = 0; i < 10; i++) {
      const base = randomInt(4, 15)
      const height = randomInt(3, 12)
      questions.push({
        question: `Area of triangle with base ${base} and height ${height}?`,
        answer: String(Math.round((base * height) / 2)),
        topic: 'Geometry',
        timer: 120,
        solved: false
      })
    }
  }
  
  return shuffleArray(questions).slice(0, 30)
}

// --- COMPONENTS ---

function HomeScreen({ onStartSAM, onStartHS }) {
  return (
    <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-8 p-8 glass-card rounded-3xl shadow-2xl text-center">
      <div className="group">
        <button 
          onClick={onStartSAM}
          className="w-full h-64 bg-gradient-to-br from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 rounded-2xl shadow-2xl shadow-emerald-500/30 hover:shadow-emerald-400/50 transform hover:scale-105 transition-all duration-500 p-8 text-2xl font-bold flex flex-col items-center justify-center"
        >
          <div className="text-5xl mb-4">🎯</div>
          <div>SAM Quiz Bee</div>
          <div className="text-sm opacity-90 mt-2">(Grade 2 • Sequential)</div>
        </button>
      </div>
      <div className="group">
        <button 
          onClick={onStartHS}
          className="w-full h-64 bg-gradient-to-br from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 rounded-2xl shadow-2xl shadow-purple-500/30 hover:shadow-purple-400/50 transform hover:scale-105 transition-all duration-500 p-8 text-2xl font-bold flex flex-col items-center justify-center"
        >
          <div className="text-5xl mb-4">🎓</div>
          <div>High School Quiz</div>
          <div className="text-sm opacity-90 mt-2">(30-Card Grid Mode)</div>
        </button>
      </div>
    </div>
  )
}

function DifficultySelector({ title, onStart, onBack, options, defaultValue = 'medium' }) {
  const [difficulty, setDifficulty] = useState(defaultValue)
  
  return (
    <div className="w-full max-w-md glass-card rounded-3xl p-8 shadow-2xl text-center">
      <div className="bounce mb-8">
        <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-cyan-400 bg-clip-text text-transparent mb-4 drop-shadow-lg">🎓 {title}</h1>
        <p className="text-xl opacity-90 mb-8">Select Difficulty</p>
      </div>
      <div className="space-y-4">
        <select 
          value={difficulty} 
          onChange={(e) => setDifficulty(e.target.value)}
          className="w-full p-4 rounded-2xl bg-slate-800/50 backdrop-blur-lg text-purple-100 text-lg font-semibold border border-slate-500/50 focus:outline-none focus:ring-4 ring-purple-400/50 focus:border-purple-400"
        >
          {options.map(opt => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
        <button 
          onClick={() => onStart(difficulty)}
          className="w-full bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-600 hover:to-indigo-700 text-xl font-bold py-5 px-8 rounded-2xl shadow-2xl shadow-purple-500/25 hover:shadow-purple-400/50 transform hover:scale-105 transition-all duration-300"
        >
          🚀 Start Quiz
        </button>
        <button 
          onClick={onBack}
          className="w-full bg-slate-600/50 hover:bg-slate-500/50 text-sm py-3 px-6 rounded-xl transition-all duration-300 mt-4"
        >
          ← Back to Home
        </button>
      </div>
    </div>
  )
}

function HSBoard({ questions, onSelectQuestion, onBack }) {
  const solvedCount = questions.filter(q => q.solved).length
  
  return (
    <div className="w-full max-w-6xl">
      <div className="flex justify-between items-center mb-6">
        <button onClick={onBack} className="bg-slate-600 hover:bg-slate-500 px-4 py-2 rounded-xl font-bold">← Back</button>
        <h2 className="text-3xl font-bold text-purple-400">Question Grid</h2>
        <div className="bg-purple-900/50 px-6 py-2 rounded-full border border-purple-500">
          Score: <span className="font-bold">{solvedCount}</span>/30
        </div>
      </div>
      <div className="grid grid-cols-5 md:grid-cols-6 gap-3">
        {questions.map((q, i) => (
          <button
            key={i}
            onClick={() => !q.solved && !q.wrong && onSelectQuestion(i)}
            className={`
              p-4 rounded-xl font-bold text-lg transition-all duration-300 relative
              ${q.solved 
                ? 'bg-green-600/50 text-green-200 cursor-default' 
                : q.wrong
                  ? 'bg-red-600/70 text-red-200 cursor-default'
                  : 'bg-purple-700/50 hover:bg-purple-600 text-white hover:scale-105'
              }
            `}
          >
            {i + 1}
            {q.wrong && (
              <span className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-3xl">✕</span>
            )}
          </button>
        ))}
      </div>
    </div>
  )
}

function HSQuizScreen({ question, onSubmit, onBack, timeLimit }) {
  const [answer, setAnswer] = useState('')
  const [timeLeft, setTimeLeft] = useState(timeLimit)
  const inputRef = useRef(null)
  const timerRef = useRef(null)
  
  useEffect(() => {
    inputRef.current?.focus()
  }, [])
  
  useEffect(() => {
    setTimeLeft(timeLimit)
    if (timerRef.current) clearInterval(timerRef.current)
    
    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          clearInterval(timerRef.current)
          return 0
        }
        return prev - 1
      })
    }, 1000)
    
    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [question, timeLimit])
  
  const handleSubmit = () => {
    const correct = answer.trim() === question.answer
    onSubmit(correct)
    setAnswer('')
    setTimeLeft(timeLimit)
  }
  
  const progress = (timeLeft / timeLimit) * 100
  
  return (
    <div className="w-full max-w-2xl glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-purple-500/50">
      <div className="mb-6">
        <div className="flex justify-between items-center mb-2">
          <div className="text-purple-400 font-bold uppercase tracking-widest text-sm">{question.topic}</div>
          <div className="font-mono font-bold text-xl text-orange-400">{timeLeft}s</div>
        </div>
        <div className="w-full bg-gray-700 h-3 rounded-full overflow-hidden">
          <div 
            className="bg-gradient-to-r from-orange-500 to-red-600 h-full transition-all duration-1000"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>
      
      <div className="text-3xl font-semibold text-center mb-10 py-10 bg-white/10 rounded-2xl">
        {question.question}
      </div>
      
      <input
        ref={inputRef}
        type="text"
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
        className="w-full p-5 rounded-2xl bg-white text-black text-3xl text-center font-bold mb-6 focus:ring-4 ring-purple-500 outline-none"
        placeholder="Enter answer"
      />
      
      <div className="flex gap-4">
        <button 
          onClick={handleSubmit}
          className="flex-1 bg-purple-600 py-4 rounded-xl font-bold text-xl hover:bg-purple-500 transition"
        >
          Submit Answer
        </button>
        <button 
          onClick={onBack}
          className="bg-slate-600 py-4 px-6 rounded-xl font-bold hover:bg-slate-500 transition"
        >
          ← Back
        </button>
      </div>
    </div>
  )
}

function QuizScreen({ 
  question, 
  questionNum, 
  totalQuestions, 
  timeLimit, 
  onSubmit, 
  onSkip, 
  onBack,
  streak = 0,
  showStreak = false
}) {
  const [answer, setAnswer] = useState('')
  const [timeLeft, setTimeLeft] = useState(timeLimit)
  const inputRef = useRef(null)
  const timerRef = useRef(null)
  
  useEffect(() => {
    inputRef.current?.focus()
  }, [])
  
  useEffect(() => {
    setTimeLeft(timeLimit)
    if (timerRef.current) clearInterval(timerRef.current)
    
    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          clearInterval(timerRef.current)
          return 0
        }
        return prev - 1
      })
    }, 1000)
    
    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [questionNum, timeLimit])
  
  const progress = (timeLeft / timeLimit) * 100
  const overallProgress = ((questionNum) / totalQuestions) * 100
  
  const handleSubmit = () => {
    const correct = answer.trim().toLowerCase() === question.answer.toLowerCase()
    onSubmit(correct)
    setAnswer('')
    setTimeLeft(timeLimit)
  }
  
  const handleSkip = () => {
    onSkip()
    setAnswer('')
    setTimeLeft(timeLimit)
  }
  
  return (
    <div className="w-full max-w-2xl glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-slate-700/50">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold mb-2">Question {questionNum}/{totalQuestions}</h2>
        <div className="flex flex-col items-center space-y-2 mb-4">
          <div className="flex justify-center items-center space-x-4 w-full">
            <div className="text-3xl font-bold bg-yellow-500 text-black px-8 py-3 rounded-xl w-24 text-center flex items-center justify-center fixed-width-timer">
              {timeLeft}
            </div>
            <div className="flex-1 bg-white/20 rounded-xl h-3">
              <div 
                className="bg-gradient-to-r from-orange-400 to-red-500 h-3 rounded-xl transition-all duration-1000 ease-linear"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
          <div className="w-full bg-white/20 rounded-xl h-4">
            <div 
              className="progress-fill bg-gradient-to-r from-green-400 to-blue-500 h-4 rounded-xl"
              style={{ width: `${overallProgress}%` }}
            />
          </div>
        </div>
        {showStreak && (
          <div className="text-2xl font-semibold text-yellow-300">🔥 Streak: {streak}</div>
        )}
      </div>
      
      <div className="text-2xl md:text-3xl font-semibold text-center mb-8 min-h-[120px] bg-white/10 rounded-2xl p-6 flex items-center justify-center">
        {question.question}
      </div>
      
      <input
        ref={inputRef}
        type="text"
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
        className="w-full p-6 text-xl md:text-2xl font-bold text-center rounded-3xl bg-white/30 backdrop-blur-lg border-2 border-white/50 focus:border-yellow-400 focus:outline-none focus:ring-4 ring-yellow-400/50 text-black placeholder:text-white/70 mb-8"
        placeholder="Type your answer..."
        autoComplete="off"
      />
      
      <div className="flex justify-center space-x-4">
        <button 
          onClick={handleSubmit}
          className="flex-1 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-xl font-bold py-4 px-6 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300"
        >
          ✅ Submit
        </button>
        <button 
          onClick={handleSkip}
          className="flex-1 bg-gradient-to-r from-gray-500 to-gray-600 hover:from-gray-600 hover:to-gray-700 text-xl font-bold py-4 px-6 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300"
        >
          ⏭️ Skip
        </button>
      </div>
    </div>
  )
}

function EndScreen({ score, total, onPlayAgain, onHome, mode }) {
  const canvasRef = useRef(null)
  
  useEffect(() => {
    if (score >= total * 0.7) {
      confetti({
        particleCount: 150,
        spread: 70,
        origin: { y: 0.6 },
        colors: ['#10b981', '#3b82f6', '#f59e0b', '#ec4899', '#8b5cf6']
      })
    }
  }, [])
  
  const percentage = Math.round((score / total) * 100)
  let message = ''
  if (percentage >= 90) message = '🌟 Perfect Score!'
  else if (percentage >= 70) message = '🎉 Great Job!'
  else if (percentage >= 50) message = '👍 Good Effort!'
  else message = '💪 Keep Practicing!'
  
  return (
    <div className="w-full max-w-md glass-card rounded-3xl p-8 shadow-2xl ring-2 ring-slate-700/50 text-center">
      <canvas ref={canvasRef} className="w-full h-64 mx-auto mb-8" />
      <h2 className="text-5xl font-bold bg-gradient-to-r from-yellow-400 to-pink-500 bg-clip-text text-transparent mb-4">
        {score}/{total}
      </h2>
      <p className="text-2xl font-semibold mb-8">{message}</p>
      <div className="space-y-4">
        <button 
          onClick={onPlayAgain}
          className="w-full bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-600 hover:to-emerald-700 text-xl font-bold py-4 px-6 rounded-2xl shadow-xl transform hover:scale-105 transition-all duration-300"
        >
          🔄 Play Again
        </button>
        <button 
          onClick={onHome}
          className="w-full bg-slate-600/50 hover:bg-slate-500/50 text-lg font-bold py-3 px-6 rounded-xl transition-all duration-300"
        >
          🏠 Back to Home
        </button>
      </div>
    </div>
  )
}

// --- MAIN APP ---

function App() {
  const [screen, setScreen] = useState('home') // home, samDifficulty, hsDifficulty, samQuiz, hsBoard, hsQuiz, end
  const [mode, setMode] = useState('sam') // sam or hs
  const [difficulty, setDifficulty] = useState('medium')
  const [questions, setQuestions] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [score, setScore] = useState(0)
  const [streak, setStreak] = useState(0)
  const [maxStreak, setMaxStreak] = useState(0)
  
  const timeLimits = {
    easy: 60,
    medium: 120,
    hard: 180
  }
  
  const hsTimeLimits = {
    easy: 20,
    medium: 60,
    hard: 120
  }
  
  // SAM Quiz Handlers
  const handleStartSAM = () => {
    setMode('sam')
    setScreen('samDifficulty')
  }
  
  const handleStartSAMQuiz = (diff) => {
    setDifficulty(diff)
    setQuestions(generateSAMQuestions(diff, 20))
    setCurrentQuestion(0)
    setScore(0)
    setStreak(0)
    setMaxStreak(0)
    setScreen('samQuiz')
  }
  
  const handleSAMSubmit = async (correct) => {
    if (correct) {
      setScore(prev => prev + 1)
      const newStreak = streak + 1
      setStreak(newStreak)
      setMaxStreak(prev => Math.max(prev, newStreak))
      await Swal.fire({
        title: '✅ Correct!',
        text: 'Great job! Keep going!',
        icon: 'success',
        timer: 1000,
        showConfirmButton: false,
        background: '#1a1a2e',
        color: '#fff'
      })
    } else {
      setStreak(0)
      await Swal.fire({
        title: '❌ Wrong!',
        text: `The correct answer is: ${questions[currentQuestion].answer}`,
        icon: 'error',
        timer: 1500,
        showConfirmButton: false,
        background: '#1a1a2e',
        color: '#fff'
      })
    }
    
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(prev => prev + 1)
    } else {
      setScreen('end')
    }
  }
  
  const handleSAMSkip = () => {
    setStreak(0)
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(prev => prev + 1)
    } else {
      setScreen('end')
    }
  }
  
  // High School Quiz Handlers
  const handleStartHS = () => {
    setMode('hs')
    setScreen('hsDifficulty')
  }
  
  const handleStartHSQuiz = (diff) => {
    setDifficulty(diff)
    setQuestions(generateHSMathQuestions(diff))
    setScreen('hsBoard')
  }
  
  const handleHSSelectQuestion = (index) => {
    setCurrentQuestion(index)
    setScreen('hsQuiz')
  }
  
  const handleHSSubmit = async (correct) => {
    // Mark as wrong if incorrect (so we can show red with X on the board)
    setQuestions(prev => {
      const newQuestions = [...prev]
      newQuestions[currentQuestion] = { 
        ...newQuestions[currentQuestion], 
        solved: correct,
        wrong: !correct 
      }
      return newQuestions
    })
    
    if (correct) {
      setScore(prev => prev + 1)
      await Swal.fire({
        title: '✅ Correct!',
        text: 'Great job!',
        icon: 'success',
        timer: 1000,
        showConfirmButton: false,
        background: '#1a1a2e',
        color: '#fff'
      })
    } else {
      await Swal.fire({
        title: '❌ Wrong!',
        text: `The correct answer is: ${questions[currentQuestion].answer}`,
        icon: 'error',
        timer: 1500,
        showConfirmButton: false,
        background: '#1a1a2e',
        color: '#fff'
      })
    }
    
    // Check if all questions are answered (correct or wrong)
    const remaining = questions.filter((q, i) => !q.solved && !q.wrong && i !== currentQuestion).length
    if (remaining === 0) {
      setScreen('end')
    } else {
      setScreen('hsBoard')
    }
  }
  
  const handlePlayAgain = () => {
    if (mode === 'sam') {
      handleStartSAMQuiz(difficulty)
    } else {
      handleStartHSQuiz(difficulty)
    }
  }
  
  const handleHome = () => {
    setScreen('home')
    setQuestions([])
    setCurrentQuestion(0)
    setScore(0)
  }
  
  const handleBack = () => {
    if (screen === 'samDifficulty' || screen === 'hsDifficulty') {
      setScreen('home')
    } else if (screen === 'samQuiz') {
      setScreen('samDifficulty')
    } else if (screen === 'hsBoard' || screen === 'hsQuiz') {
      setScreen('hsDifficulty')
    } else {
      setScreen('home')
    }
  }
  
  return (
    <div className="gradient-bg min-h-screen text-white flex flex-col items-center justify-center p-4 pb-16">
      {screen === 'home' && (
        <HomeScreen onStartSAM={handleStartSAM} onStartHS={handleStartHS} />
      )}
      
      {screen === 'samDifficulty' && (
        <DifficultySelector 
          title="SAM Quiz Bee"
          onStart={handleStartSAMQuiz}
          onBack={handleBack}
          options={[
            { value: 'easy', label: '🟢 Easy (60s per question)' },
            { value: 'medium', label: '🟡 Medium (2min per question)' },
            { value: 'hard', label: '🔴 Hard (3min per question)' }
          ]}
          defaultValue="medium"
        />
      )}
      
      {screen === 'hsDifficulty' && (
        <DifficultySelector 
          title="High School Quiz"
          onStart={handleStartHSQuiz}
          onBack={handleBack}
          options={[
            { value: 'easy', label: '🟢 Easy' },
            { value: 'medium', label: '🟡 Medium' },
            { value: 'hard', label: '🔴 Hard' }
          ]}
          defaultValue="medium"
        />
      )}
      
      {screen === 'samQuiz' && questions[currentQuestion] && (
        <QuizScreen 
          question={questions[currentQuestion]}
          questionNum={currentQuestion + 1}
          totalQuestions={questions.length}
          timeLimit={timeLimits[difficulty]}
          onSubmit={handleSAMSubmit}
          onSkip={handleSAMSkip}
          onBack={handleBack}
          streak={streak}
          showStreak={true}
        />
      )}
      
      {screen === 'hsBoard' && (
        <HSBoard 
          questions={questions}
          onSelectQuestion={handleHSSelectQuestion}
          onBack={handleBack}
        />
      )}
      
      {screen === 'hsQuiz' && questions[currentQuestion] && (
        <HSQuizScreen 
          question={questions[currentQuestion]}
          onSubmit={handleHSSubmit}
          onBack={() => setScreen('hsBoard')}
          timeLimit={hsTimeLimits[difficulty]}
        />
      )}
      
      {screen === 'end' && (
        <EndScreen 
          score={score}
          total={mode === 'sam' ? questions.length : 30}
          onPlayAgain={handlePlayAgain}
          onHome={handleHome}
          mode={mode}
        />
      )}
      <footer className="absolute bottom-0 left-0 right-0 text-center py-3 text-sm text-gray-400 bg-black/30">
        Created by: Lovely Ann Patlunag
      </footer>
    </div>
  )
}

export default App
