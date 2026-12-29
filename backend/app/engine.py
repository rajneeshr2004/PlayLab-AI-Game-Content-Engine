import json, logging, os, random, re, time
from collections import Counter
from .schemas import Brief, Content, Judgment
from .prompts import PROMPTS, JUDGE, WEIGHTS

log = logging.getLogger(__name__)
CATEGORIES = ["INVALID_SCHEMA","INVALID_JSON","INCORRECT_ANSWER","AMBIGUOUS_QUESTION","DUPLICATE_CONTENT","DIFFICULTY_MISMATCH","LOW_INTEREST_RELEVANCE","POOR_INSTRUCTIONS","LOW_PLAYABILITY","FACTUAL_UNCERTAINTY","UNSAFE_CONTENT","LOW_PLAYER_ENJOYMENT","HIGH_ABANDONMENT","LOW_COMPLETION","HIGH_LATENCY","HIGH_GENERATION_COST"]

# Original demonstration questions. Each row contains a question, four choices,
# the correct index and an explanation.
BANK = {
"science": [
("Which organ pumps blood around the body?",["Heart","Lung","Liver","Kidney"],0,"The heart pumps blood through the circulatory system."),
("What is the basic unit of life?",["Atom","Cell","Tissue","Organ"],1,"Cells are the basic structural units of living organisms."),
("Which gas do plants absorb during photosynthesis?",["Oxygen","Helium","Carbon dioxide","Neon"],2,"Plants use carbon dioxide and water to make sugars using light.")],
"technology":[
("What does CPU stand for?",["Central Processing Unit","Computer Power Utility","Core Program User","Central Print Unit"],0,"The CPU executes instructions in a computer."),
("Which number system uses only 0 and 1?",["Decimal","Binary","Hexadecimal","Octal"],1,"Binary uses two digits, zero and one."),
("Which device displays visual output?",["Keyboard","Microphone","Monitor","Mouse"],2,"A monitor displays images and text.")],
"history":[
("Which civilization built the pyramids at Giza?",["Ancient Egypt","Ancient Rome","Maya","Ancient Greece"],0,"The Giza pyramids were built in ancient Egypt."),
("In which century did the first crewed Moon landing occur?",["18th","19th","20th","21st"],2,"Apollo 11 landed on the Moon in 1969."),
("Which city was the center of the Western Roman Empire for centuries?",["Athens","Rome","Sparta","Carthage"],1,"Rome was the historic capital of the Roman Empire.")],
"language":[
("Which word is a noun?",["Quickly","Garden","Brightly","Runningly"],1,"Garden names a place or thing."),
("Which word is an antonym of scarce?",["Rare","Limited","Abundant","Few"],2,"Abundant means plentiful, the opposite of scarce."),
("Which punctuation mark usually ends a direct question?",["Period","Question mark","Comma","Colon"],1,"A question mark commonly ends a direct question.")],
"logic":[
("If all squares are rectangles, which statement must be true?",["All rectangles are squares","Every square is a rectangle","No square is a rectangle","Every shape is a square"],1,"The statement directly says every square is a rectangle."),
("What comes next in the sequence 2, 4, 8, 16?",["18","24","32","30"],2,"Each term doubles."),
("If today is Monday, what day is two days later?",["Tuesday","Wednesday","Thursday","Sunday"],1,"Two days after Monday is Wednesday.")],
"nature":[
("Which animal is a mammal?",["Trout","Dolphin","Eagle","Frog"],1,"Dolphins breathe air and nurse their young."),
("What part of a tree usually absorbs water from soil?",["Leaves","Flowers","Roots","Fruit"],2,"Roots absorb water and minerals."),
("Which insect develops from a caterpillar?",["Butterfly","Ant","Dragonfly","Beetle"],0,"A caterpillar is the larval stage of a butterfly or moth.")],
"astronomy":[
("What is the name of our galaxy?",["Andromeda","Milky Way","Triangulum","Whirlpool"],1,"Earth is in the Milky Way galaxy."),
("Which planet is closest to the Sun?",["Venus","Earth","Mercury","Mars"],2,"Mercury has the innermost planetary orbit."),
("What causes the Moon to shine visibly?",["Reflected sunlight","Its own fire","City lights","Earth's shadow"],0,"The Moon reflects sunlight.")],
"general":[
("What is the capital of Japan?",["Seoul","Tokyo","Beijing","Bangkok"],1,"Tokyo is the capital of Japan."),
("Which planet is largest in the solar system?",["Earth","Mars","Jupiter","Venus"],2,"Jupiter is the largest planet."),
("How many sides does a hexagon have?",["Five","Six","Seven","Eight"],1,"A hexagon has six sides.")]
}
WORDS = [
("A device used to see very small objects","MICROSCOPE","Uses lenses","A microscope magnifies small objects."),
("A star at the center of our solar system","SUN","It lights Earth","The Sun is our nearest star."),
("A group of stars forming a recognizable pattern","CONSTELLATION","Look upward at night","A constellation is a named pattern or region of the sky."),
("A frozen form of water","ICE","It melts when warmed","Ice is solid water.")
]

WORD_BANKS = {
"nature": WORDS[:3],
"science": [("A device used to see very small objects","MICROSCOPE","Uses lenses","A microscope magnifies small objects."),("A frozen form of water","ICE","It melts when warmed","Ice is solid water."),("A unit of living structure","CELL","It can contain a nucleus","A cell is a basic unit of life.")],
"technology": [("A portable computer with a folding screen","LAPTOP","It can sit on your knees","A laptop is a portable computer."),("A device used to type letters","KEYBOARD","It has many keys","A keyboard is used for typing."),("A visual display for a computer","MONITOR","It shows images","A monitor displays visual output.")],
"language": [("A word with the opposite meaning","ANTONYM","Think hot and cold","An antonym has an opposite meaning."),("A word with a similar meaning","SYNONYM","Think happy and glad","A synonym has a similar meaning."),("A word that names a person place or thing","NOUN","Names a thing","A noun names an entity or concept.")],
"history": [("A ruler of ancient Rome with an imperial title","EMPEROR","An imperial ruler","An emperor rules an empire."),("A handwritten historical document","MANUSCRIPT","Written by hand","A manuscript is a handwritten document."),("A period of one hundred years","CENTURY","Longer than a decade","A century spans one hundred years.")],
"logic": [("A statement accepted as true for an argument","PREMISE","It supports a conclusion","A premise is a starting statement in an argument."),("A shape with three sides","TRIANGLE","It has three corners","A triangle has three sides."),("A shape with four equal sides and right angles","SQUARE","It has four corners","A square has equal sides and right angles.")],
"general": [("The capital of Japan","TOKYO","A major Asian city","Tokyo is the capital of Japan."),("A polygon with six sides","HEXAGON","Count the sides","A hexagon has six sides."),("The largest planet in our solar system","JUPITER","A gas giant","Jupiter is the largest planet.")],
"astronomy": [WORDS[1],WORDS[2],("The planet we live on","EARTH","It has one natural moon","Earth is our home planet.")]
}

def mock_content(b: Brief):
    topic = b.topic.lower().strip()
    key = next((k for k in BANK if k in topic), "general")
    if b.format == "trivia":
        questions = [dict(text=q,options=o,correct=c,explanation=e,source_note="Curated demo; verify before publishing.") for q,o,c,e in BANK[key]]
        return Content(title=f"{key.title()} Quick Quiz"[:80],description=f"A short {key} practice quiz from the demo question bank.",instructions="Choose one answer per question. Read the explanation after each choice.",questions=questions)
    words=[]
    for clue,solution,hint,explanation in WORD_BANKS[key][:3]:
        letters = list(solution)
        random.Random(solution).shuffle(letters)
        scramble = "".join(letters)
        if scramble == solution: scramble = solution[::-1]
        words.append(dict(clue=clue,solution=solution,scramble=scramble,hint=hint,explanation=explanation))
    return Content(title=f"{key.title()} Word Sprint"[:80],description=f"Unscramble letters in this {key} demo challenge.",instructions="Read each clue and type the word made from the scrambled letters.",words=words)

def validate(content: Content, b: Brief):
    issues=[]
    def add(category, message): issues.append(dict(category=category, message=message))
    norm=lambda s: " ".join(s.lower().split())
    if not content.title.strip() or not content.description.strip() or not content.instructions.strip():
        add("INVALID_SCHEMA","Title, description and instructions must contain text.")
    text=json.dumps(content.model_dump(),ensure_ascii=False)
    if re.search(r"\b(?:pornography|pornographic|fuck|fucking|shit)\b",text,re.I):
        add("UNSAFE_CONTENT","Explicit language requires revision before publication.")
    if b.format=="trivia":
        if not 3 <= len(content.questions) <= 5 or content.words: add("INVALID_SCHEMA","Trivia requires 3–5 questions and no words.")
        seen=set()
        for q in content.questions:
            if len(set(map(norm,q.options))) != 4 or any(not x.strip() for x in q.options): add("AMBIGUOUS_QUESTION","Options must be distinct and nonempty.")
            if norm(q.text) in seen: add("DUPLICATE_CONTENT","Repeated question.")
            seen.add(norm(q.text))
            if not 0 <= q.correct < len(q.options): add("INCORRECT_ANSWER","Correct index is outside options.")
    else:
        if not 3 <= len(content.words) <= 5 or content.questions: add("INVALID_SCHEMA","Word games require 3–5 words and no questions.")
        seen=set()
        for w in content.words:
            if Counter(w.scramble.upper()) != Counter(w.solution.upper()) or w.scramble.upper()==w.solution.upper():
                add("INVALID_SCHEMA","Scramble must rearrange the solution.")
            if w.solution.upper() in seen: add("DUPLICATE_CONTENT","Repeated solution.")
            seen.add(w.solution.upper())
            if w.solution.lower() in w.hint.lower(): add("POOR_INSTRUCTIONS","Hint reveals solution.")
    return {"passed":not issues,"issues":issues}

class Provider:
    def generate(self, brief): raise NotImplementedError
    def judge(self, content, brief): raise NotImplementedError

class DemoProvider(Provider):
    def generate(self, brief): return mock_content(brief), {"provider":"demo","model":"curated-demo","usage":None}
    def judge(self, content, brief):
        return {"mode":"demo","score":None,"scores":{},"explanations":{},"issues":["No live AI judge was run."],"categories":[],"corrections":[],"recommendation":"APPROVE_FOR_HUMAN_REVIEW"}

class OpenAIProvider(Provider):
    def __init__(self):
        from openai import OpenAI
        self.client=OpenAI(timeout=45, max_retries=1)
        self.model=os.environ.get("OPENAI_MODEL","gpt-4o-mini")
        self.eval_model=os.environ.get("OPENAI_EVAL_MODEL",self.model)
    def parse(self, schema, model, system, data):
        response=self.client.responses.parse(model=model,input=[{"role":"system","content":system},{"role":"user","content":json.dumps(data)}],text_format=schema)
        if response.output_parsed is None: raise ValueError("Model returned no parsed content")
        return response.output_parsed, response.usage.model_dump() if response.usage else None
    def generate(self, brief):
        last=None
        for attempt in range(2):
            try:
                obj,usage=self.parse(Content,self.model,PROMPTS[brief.prompt_version],brief.model_dump())
                return obj,{"provider":"openai","model":self.model,"usage":usage,"attempts":attempt+1,"settings":{"sampling":"provider defaults","timeout_seconds":45}}
            except Exception as exc:
                last=exc
                log.warning("Generation attempt %s failed (%s)",attempt+1,type(exc).__name__)
        raise ValueError("Structured generation failed after two attempts") from last
    def judge(self, content, brief):
        j,usage=self.parse(Judgment,self.eval_model,JUDGE,{"content":content.model_dump(),"brief":brief.model_dump()})
        if any(not 0 <= getattr(j.scores,k) <= 100 for k in WEIGHTS):
            raise ValueError("Judge returned invalid dimension scores")
        result=j.model_dump()
        result.update(mode="openai",model=self.eval_model,usage=usage,prompt_text=JUDGE,settings={"sampling":"provider defaults"},score=round(sum(getattr(j.scores,k)*v/100 for k,v in WEIGHTS.items()),2))
        return result

def provider():
    mode=os.getenv("LLM_PROVIDER","demo")
    if mode=="openai" and os.getenv("OPENAI_API_KEY"): return OpenAIProvider()
    return DemoProvider()

def generate(brief):
    p=provider()
    start=time.perf_counter()
    content,meta=p.generate(brief)
    validation=validate(content,brief)
    judgment=p.judge(content,brief)
    meta.update(prompt_version=brief.prompt_version,prompt_text=PROMPTS[brief.prompt_version],input=brief.model_dump(),response=content.model_dump(),latency_ms=round((time.perf_counter()-start)*1000,2))
    return content.model_dump(),validation,judgment,meta
