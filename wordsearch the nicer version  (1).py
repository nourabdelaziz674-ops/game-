import random, time, tkinter as tk
# random -> مكتبة بتخليك تختار عشوائي سواء كانت من ليستاية او رقم واستعملناها في اللابات
# time -> بتحسب الوقت اللي بيعدي هنحتاجها في الواجهة 
# tkinter -> دي مكتبة بتاعت بايثون استخدمناها عشان نعمل الواجهة الاساسية لو محدش غيرها
N, TIME_LIMIT, NUM_WORDS, MAX_EFFORT = 8, 300, 10, 1000
# N -> grid size aka 8*8 , TIME_LIMIT -> literally time limit in seconds
# NUM_WORDS ->  عدد الكلام المستعمل في اللعبة انا شايف انو 10 احسن حاجة عشان هتوضح ليه بنفضل ستايلات على ستايلات تانية 
# MAX_EFFORT -> اعلى عدد من محاولات انك تحط كلمة في اماكن مختلفة 
HINT_COST = 5   # points taken off for each hint
HINT_LIMIT = 5  # max hints allowed per game
POOL = ["HOUSE", "WATER", "APPLE", "TABLE", "CHAIR", "MUSIC", "LIGHT", "PHONE", "BREAD",
        "GREEN", "SMILE", "RIVER", "CLOUD", "PLANT", "TRAIN", "SUGAR", "MONEY", "HAPPY",
        "SUMMER", "WINTER", "GARDEN", "FRIEND", "FAMILY", "SCHOOL", "WINDOW", "DOCTOR",
        "ORANGE", "KITCHEN", "MORNING", "COUNTRY", "BIRTHDAY", "MOUNTAIN", "ANIMAL"]
# هنا زود كلام براحتك في الليستاية دي اهم حاجة الكلمة متعديش ال 8 حروف
DIRS = [(0, 1), (1, 0), (1, 1), (-1, 1), (0, -1), (-1, 0), (-1, -1), (1, -1)]
# دي الاتجهات هنحتاجها في المعادلة تحت على طول

def placements(grid, word):
# هنا الفنكشن دي بتتاكد من كل الاماكن اللي كل حرف من الكلمة ينفع يتحط فيها لو المكان فيه نفس الحرف او فاضي هيعدي غير كدا هنروح للي بعدها
    out = []
    for r in range(N):
        for c in range(N):
            for dr, dc in DIRS:
# السطر اللي تحت ده من الاخر بيعمل ليستاية جواها كل الاماكن اللي الكلمة ينفع تتحط فيها بيجرب كل الاتجاهات وكل عمود في كل صف 
# CAT مثال على كلمة 
# cat is 3 letters so index 0 1 2 , cells is a list which will have three tuples of placements for each letter of the word cat 
#let's say the index row in the loop is 3 and column is 2 and the direction is (1,-1) the loop underneath will make the cells = [(3,2),(4,1),(5,0)]
#which if you look at the grid is a diagonal from right to left      
                cells = [(r + dr * i, c + dc * i) for i in range(len(word))]
                if all(0 <= y < N and 0 <= x < N and grid[y * N + x] in ".%s" % ch
                       for (y, x), ch in zip(cells, word)):
# all makes sure that every condition is true
# first zip(cells,word) makes it so that every placement is with it's character in the word like this ((3, 2), 'C'), ((4, 1), 'A'), ((5, 0), 'T') 
# so the if condition only makes sure that everything is true as in y "row index" is bigger or equal to 0 and smaller than the number of grid which is 8 so maximum index is 7
# column is same as row and that the cell number since our grid is literally a big string of N*N we calculate the index number using y * N + x we make sure that it's either a . which is empty or the character that we are iterating through and if allat is True we append the cells to out
                    out.append(cells)
    return out

# هنا الفنكشن دي حرفيا بتحط الحروف في مكانها في الجريد
def place(grid, word, cells):
#  بتاخد كوبي من الجريد وبتحطها في ليست عشان تعدل عليها  
    g = list(grid)
    for (y, x), ch in zip(cells, word):
        g[y * N + x] = ch
# هنا ال ريتيرن بترجع الليستاية كا سترينج تاني بعد ما اتعدل عليها
    return "".join(g)


# دي التلت ستايلات اللي عندنا كل واحدة بتاخد الجريد والسيلز وبتشتغل عليهم 
STYLES = {
    # overlap 
    # sort كل مكان في السيلز عبارة عن مكان على الجريد الفنكشن بترجع مجموع الاماكن اللي لقيتها مش فاضية وبتحط في الاخر سالب عشان فنشن ال 
    # تعتبرها اختيار افضل
    "overlap": lambda grid, cells: -sum(grid[y * N + x] != "." for y, x in cells),
    # بالنسبة لل edge
    #   هنا بتفضل لما تبقى اماكن السيلز بعيدة عن النص بتاع الجريد مثال لو حسبت مجموع السيلز دي
    # (0,0) , (0,1) , (0,2)
    # outcome : 18 and with the outside negative it becomes -18 وزي ما قولت السالب بيخليها افضل لما نستعمل عليها فنكشن السورت
    "edge":    lambda grid, cells: -sum(abs(y - (N - 1) / 2) + abs(x - (N - 1) / 2) for y, x in cells),
    # هنا حرفيا عشوائية وكل ما كان الرقم اصغر كل ما فنكشن السورت اعتمدته الاول
    "random":  lambda grid, cells: random.random(),
}
# هنا حرفيا ديكشنري لكل ستايل جواه ليست فاضية هتتملي بعدين بعدد المحاولات الستايل احتاجها عشان يعمل لعبة لما نستعملهم عشان نعرف اني واحدة اسهل واحسن 
history = {s: [] for s in STYLES} 


def pick_style():
#هنا هيشوفهم واحد واحد قبل اي حاجة هيشوف لو الستايل في الديكشنري عبارة عن ليستاية فاضية هيجربه عشان مجربهوش قبل كدا
    for s in STYLES:
        if not history[s]:
            return s
#    فيه نسبة انو يجرب ستايل عشوائي لو الرقم العشوائي طلع اقل من 0.2 او نسبة 20% يعني
    if random.random() < 0.2:                      
        return random.choice(list(STYLES))
#  لو عدا من كل حاجة من دي في العادي بيختار احسن ستايل بانه بيروح لكل واحد ويحسب عدد محاولاته على اشتغل كام مرة واقل رقم هيطلع احسن واحد فا هيختاره
# example : history = {
#    "overlap": [100, 200, 300],
#    "edge": [50, 60, 70],
#    "random": [400, 500, 600]
#}     
# (100 + 200 + 300) / 3 = 200 , (50 + 60 + 70) / 3 = 60 , (400 + 500 + 600) / 3 = 500
# edge اقل رقم ال
    return min(STYLES, key=lambda s: sum(history[s]) / len(history[s]))

# exception هنحتاج ال   
# عشان احنا في ال فنكشن اللي بعدها باكتراك هنقعد ننادي الفنكشن جوا نفسها كتير فا لما عدد المحاولات يعدي الماكس بتاعنا اللي هو كان 1000 عايزين نطلع من كل الفنكشنز اللي جوا بعض دي على طول
class TooHard(Exception):
    pass

# دي زي وكانك عملت كل واحدة لوحدها عادي هي هي
effort = backtracks = 0
chosen = []          # NEW: cells of every word placed so far, in order (same order as words)

# هنا بقى واحدة واحدة انا هشرحها كاملة من فوق هنا عشان مينفعش ادخل جواها هيبقى شكلها معقد
# grid -> N*N string of "." , words -> list of randomly selected words , i which is index which is 0 , style -> chosen style
# uses the same global variables that are outside the function
# if i == len(words) that means the function recurred till the end with no issues 
# we get this possible placements for the current grid and the current word inside a variable named options and we shuffle them so it lowers the chance of getting the same puzzle twice
# and then we sort them using the selected style and yes even if we sort them we still need the shuffle since if two placements have the same value the sort is gonna leave them as their original order
# again options are like this options = [  [(0, 0), (0, 1), (0, 2)], [(2, 1), (2, 2), (2, 3)], [(4, 3), (4, 4), (4, 5)]  ] so cells in options are a list of tuples 
# now for every time we try a cell the effort += 1 so we can measure if it's taking too many attempts and it's not worth it and if we go over the max effort we raise the exception toohard which interrupts every function in the recursion and stops them
# now for the bigger picture now let's say the first word is DOG the second is OWL now we go through every cell in options for DOG now let's say we go through the first one now the result awaits for another call of the function backtrack 
# but this time it's a new grid which is a copy of the original modified with the placement that we used for DOG and i + 1 so it goes to the next word which is OWL now again we see all the possible options for this word with the new grid which DOG is placed in already
# now we try the same thing with OWL we go through all of it's possible cells now let's say we go through the first one the same cycle repeats with the next words but if the next word doesn't have a valid placement we go back one cycle now let's say we chose a placement for OWL and then the next cycle was FOX but FOX doesn't have any valid placement 
# then it returns None for the previous cycle which was OWL now owl's loop tries another placement and i think you get the idea by now now let's say it all worked out and the final word found a valid placement the new word placement is placed in the new copied grid it made and the first condition becomes True which then returns the final grid of all placed words the final grid keeps returning to the previous cycles till it returns to the very first one and returns the final grid
# now again if the effort exceeds max effort we raise the too hard exception and all of this recursion is interrupted and it doesn't make any problems since every cycle edits it's own copied grid
# also everytime a cycle returns None to it's previous cycle and it makes it's loop try another placement (cells in options) we add + 1 to the backtracks 
def backtrack(grid, words, i, style):
    global effort, backtracks
    if i == len(words):
        return grid
    options = placements(grid, words[i])
    random.shuffle(options)
    options.sort(key=lambda cells: STYLES[style](grid, cells))
    for cells in options:
        effort += 1
        if effort > MAX_EFFORT:
            raise TooHard
        chosen.append(cells)                       # NEW: try this placement
        result = backtrack(place(grid, words[i], cells), words, i + 1, style)
        if result:
            return result
        chosen.pop()                               # NEW: it failed, undo it
        backtracks += 1
    return None


def make_puzzle():
    # uses the same global effort , backtracks variables
    global effort, backtracks
    while True:
    # using the pick_style function to pick a style
        style = pick_style()
    # picking random different words from the pool of words how many is indicated by the NUM_WORDS variable
        words = random.sample(POOL, NUM_WORDS)
    # long words first = fewer dead ends   
        words.sort(key=len, reverse=True)  
    # zeroing everything every loop
        effort = backtracks = 0
        chosen.clear()                              # NEW
        try:
    # here we try the backtrack function to make the grid of our game
            grid = backtrack("." * (N * N), words, 0, style)
        except TooHard:
    # and if we ever raise the toohard exception we catch it here and append to the list of the of the style key in the dictionary and we continue another round of the loop so in summary we try again
            history[style].append(MAX_EFFORT)       # punish the style, then try again
            continue
    # here if we actually succeed and get our final grid with all the valid placements 
        if grid:
    # we append the number of efforts it took to the list of the of the style key in the dictionary so that we can check if this is the most efficient when making another puzzle by it taking fewer attempts on average
            history[style].append(effort)   
            # here we just take the final grid and if there is an empty position which is indicated by "." we replace it with a random character and if not we leave the original character
            grid = "".join(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") if ch == "." else ch
                           for ch in grid)
            # NEW: also return where every word was placed {word: cells}
            return words, grid, style, effort, backtracks, dict(zip(words, chosen))


# ---------------- GAME / GUI PART ----------------

import math
import tkinter.font as tkfont
from tkinter import ttk

BG, CARD, INK, MUTED = "#d8f0ff", "#ffffff", "#2d3a6b", "#7a86b0"
EDGE, BOARD_EDGE = "#b5dcf5", "#6ec1f0"
TILE_A, TILE_B = "#fffdf5", "#f3f9ff"
GOOD, BAD, WARM = "#1f9d6b", "#e5484d", "#ff8c42"
PREVIEW, WRONG, MISSED = "#ffe066", "#ff9b9b", "#ffc9c9"
WORD_COLORS = ["#ffadad", "#ffd6a5", "#fdffb6", "#caffbf", "#9bf6ff",
               "#a0c4ff", "#bdb2ff", "#ffc6ff", "#b5ead7", "#ffdac1"]
CONFETTI = ["#ff595e", "#ffca3a", "#8ac926", "#1982c4", "#6a4c93", "#ff924c", "#ff7bd5"]
BALLOONS = ["#ff595e", "#ffca3a", "#8ac926", "#1982c4", "#9b5de5", "#ff924c", "#f15bb5", "#00bbf9"]
CHEERS = ["Great job!", "Awesome!", "You found it!", "Super!", "Wow, nice!", "Fantastic!", "Well done!"]
DIR8 = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]

root = tk.Tk()
root.title("Word Hunt - AI Word Search")
root.configure(bg=BG)
root.resizable(False, False)

PAD = 14
CELL = max(42, min(60, (root.winfo_screenheight() - 360 - 2 * PAD) // N))
BOARD_PX = N * CELL + 2 * PAD
families = set(tkfont.families())
FONT = next((f for f in ("Comic Sans MS", "Chalkboard SE", "Arial Rounded MT Bold", "Trebuchet MS",
                         "Verdana", "Helvetica") if f in families), "Helvetica")

state = dict(words=[], grid="", done=set(), paths={}, colors={}, missed={}, animating=set(),
             first=None, left=0, score=0, running=False, job=None, positions={},
             hint=None, hints_used=0, pulse=0, pulse_job=None, note_job=None, face_job=None,
             recorded=True, style="")
runs = []
wordlabels = {}
celeb = dict(job=None, frame=0, balloons=[], bits=[], count=0)


class Pill:
    def __init__(self, parent, bg, text, command, body, hover, shadow, fg="white", w=150, h=50):
        self.text, self.command, self.w, self.h = text, command, w, h
        self.colors = (body, hover, shadow, fg)
        self.enabled, self.over = True, False
        self.cv = tk.Canvas(parent, width=w, height=h, bg=bg, highlightthickness=0, cursor="hand2")
        self.cv.bind("<Enter>", lambda e: self.hover(True))
        self.cv.bind("<Leave>", lambda e: self.hover(False))
        self.cv.bind("<ButtonRelease-1>", lambda e: self.command())
        self.draw()

    def hover(self, on):
        self.over = on
        self.draw()

    def set_enabled(self, on):
        if on != self.enabled:
            self.enabled = on
            self.draw()

    def draw(self):
        body, hover, shadow, fg = self.colors
        if not self.enabled:
            body, shadow, fg = "#d5deec", "#bcc8dc", "#8e9ab8"
        elif self.over:
            body = hover
        c, w, hh = self.cv, self.w, self.h - 5
        r = hh / 2
        c.delete("all")
        for dy, col in ((5, shadow), (0, body)):
            c.create_oval(0, dy, hh, hh + dy, fill=col, outline="")
            c.create_oval(w - hh, dy, w, hh + dy, fill=col, outline="")
            c.create_rectangle(r, dy, w - r, hh + dy, fill=col, outline="")
        c.create_text(w / 2, hh / 2, text=self.text, fill=fg, font=(FONT, 13, "bold"))

    def pack(self, **kw):
        self.cv.pack(**kw)


ttkstyle = ttk.Style(root)
try:
    ttkstyle.theme_use("clam")
except tk.TclError:
    pass
ttkstyle.configure("Treeview", rowheight=26, font=(FONT, 10), background=CARD,
                   fieldbackground=CARD, borderwidth=0)
ttkstyle.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#e6f4ff", foreground=INK)

normal_font = tkfont.Font(family=FONT, size=12, weight="bold")
strike_font = tkfont.Font(family=FONT, size=12, weight="bold", overstrike=True)

header = tk.Frame(root, bg=BG)
header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(14, 4))
mascot = tk.Canvas(header, width=64, height=64, bg=BG, highlightthickness=0)
mascot.pack(side="left")
titles = tk.Frame(header, bg=BG)
titles.pack(side="left", padx=12)
tk.Label(titles, text="Word Hunt!", font=(FONT, 24, "bold"), fg=INK, bg=BG).pack(anchor="w")
tk.Label(titles, text="Find all the hidden words!", font=(FONT, 11), fg=MUTED, bg=BG).pack(anchor="w")
newbtn = Pill(header, BG, "New Game", lambda: new_game(), "#ff7a59", "#ff9071", "#d65a3c", w=150)
newbtn.pack(side="right")
hintbtn = Pill(header, BG, "Hint  (-%d)" % HINT_COST, lambda: hint(), "#ffc233", "#ffd05c", "#d59a0f",
               fg=INK, w=140)
hintbtn.pack(side="right", padx=10)

stats = tk.Frame(root, bg=BG)
stats.grid(row=1, column=0, sticky="ew", padx=(20, 10), pady=(6, 2))
timelabel = tk.Label(stats, font=(FONT, 16, "bold"), fg=INK, bg="#fff0b3", padx=14, pady=3)
timelabel.pack(side="left")
scorelabel = tk.Label(stats, font=(FONT, 16, "bold"), fg=INK, bg="#d4f5e0", padx=14, pady=3)
scorelabel.pack(side="left", padx=10)
foundlabel = tk.Label(stats, font=(FONT, 16, "bold"), fg=INK, bg="#e3dcff", padx=14, pady=3)
foundlabel.pack(side="right")

timebar = tk.Canvas(root, width=BOARD_PX, height=22, bg=BG, highlightthickness=0)
timebar.grid(row=2, column=0, padx=(20, 10), pady=(2, 6))

boardcard = tk.Frame(root, bg=BOARD_EDGE, padx=5, pady=5)
boardcard.grid(row=3, column=0, padx=(20, 10), pady=4, sticky="n")
canvas = tk.Canvas(boardcard, width=BOARD_PX, height=BOARD_PX, bg=CARD, highlightthickness=0, cursor="hand2")
canvas.pack()
banner = tk.Label(root, font=(FONT, 17, "bold"), fg=INK, bg=BG)
banner.grid(row=4, column=0, pady=(6, 0))
note = tk.Label(root, font=(FONT, 12, "bold"), fg=GOOD, bg=BG)
note.grid(row=5, column=0)
msg = tk.Label(root, font=(FONT, 9), fg=MUTED, bg=BG)
msg.grid(row=6, column=0, pady=(0, 10))

side = tk.Frame(root, bg=BG)
side.grid(row=1, column=1, rowspan=6, padx=(10, 20), pady=4, sticky="n")

wordcard = tk.Frame(side, bg=CARD, highlightbackground=EDGE, highlightthickness=3)
wordcard.pack(fill="x")
tk.Label(wordcard, text="Words to find", font=(FONT, 13, "bold"), fg=INK, bg=CARD).pack(anchor="w", padx=14, pady=(10, 2))
wordsframe = tk.Frame(wordcard, bg=CARD)
wordsframe.pack(padx=8, pady=(0, 10))

trackcard = tk.Frame(side, bg=CARD, highlightbackground=EDGE, highlightthickness=3)
trackcard.pack(fill="x", pady=(14, 0))
tk.Label(trackcard, text="Score Tracker", font=(FONT, 13, "bold"), fg=INK, bg=CARD).pack(anchor="w", padx=14, pady=(10, 4))
trackbody = tk.Frame(trackcard, bg=CARD)
trackbody.pack(padx=10)
tree = ttk.Treeview(trackbody, columns=("run", "result", "found", "score", "style"), show="headings", height=5)
for col, text, width in (("run", "Run", 44), ("result", "Result", 70), ("found", "Found", 64),
                         ("score", "Score", 64), ("style", "Style", 84)):
    tree.heading(col, text=text)
    tree.column(col, width=width, anchor="center")
tree.tag_configure("WIN", foreground=GOOD)
tree.tag_configure("LOSE", foreground=BAD)
tree.tag_configure("QUIT", foreground=MUTED)
trackscroll = ttk.Scrollbar(trackbody, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=trackscroll.set)
tree.pack(side="left")
trackscroll.pack(side="left", fill="y")
tracksummary = tk.Label(trackcard, font=(FONT, 10), fg=INK, bg=CARD)
tracksummary.pack(pady=(4, 10))

statlabel = tk.Label(side, font=(FONT, 9), fg=MUTED, bg=BG, wraplength=330, justify="left")
statlabel.pack(anchor="w", pady=(10, 0))


def set_face(kind="happy"):
    mascot.delete("all")
    mascot.create_oval(4, 4, 60, 60, fill="#ffd23f", outline="#f4a300", width=3)
    mascot.create_oval(18, 22, 26, 33, fill=INK, outline="")
    mascot.create_oval(38, 22, 46, 33, fill=INK, outline="")
    mascot.create_oval(10, 37, 20, 44, fill="#ff9eb5", outline="")
    mascot.create_oval(44, 37, 54, 44, fill="#ff9eb5", outline="")
    if kind == "wow":
        mascot.create_oval(26, 40, 38, 54, fill=INK, outline="")
    elif kind == "oops":
        mascot.create_arc(22, 46, 42, 62, start=30, extent=120, style="arc", outline=INK, width=3)
    else:
        mascot.create_arc(18, 32, 46, 54, start=200, extent=140, style="arc", outline=INK, width=3)


def temp_face(kind, ms=1500):
    set_face(kind)
    if state["face_job"]:
        root.after_cancel(state["face_job"])
    state["face_job"] = root.after(ms, lambda: set_face("happy") if state["running"] else None)


def say(text, color=GOOD, ms=1800):
    if state["note_job"]:
        root.after_cancel(state["note_job"])
    note.config(text=text, fg=color)
    state["note_job"] = root.after(ms, lambda: note.config(text="")) if ms else None


def center(r, c):
    return PAD + c * CELL + CELL / 2, PAD + r * CELL + CELL / 2


def star_points(cx, cy, r, inner=0.5):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * inner
        pts += [cx + rad * math.cos(a), cy + rad * math.sin(a)]
    return pts


def stars_for(left):
    frac = left / TIME_LIMIT
    return 3 if frac >= 0.5 else 2 if frac >= 0.25 else 1


def capsule(cells, color, tag, factor=0.8):
    (r0, c0), (r1, c1) = cells[0], cells[-1]
    x0, y0 = center(r0, c0)
    x1, y1 = center(r1, c1)
    w = CELL * factor
    if (r0, c0) == (r1, c1):
        canvas.create_oval(x0 - w / 2, y0 - w / 2, x0 + w / 2, y0 + w / 2, fill=color, outline="", tags=(tag,))
    else:
        canvas.create_line(x0, y0, x1, y1, width=w, fill=color, capstyle=tk.ROUND, tags=(tag,))
    canvas.tag_lower(tag, "letter")


def draw_board():
    canvas.delete("all")
    for r in range(N):
        for c in range(N):
            x, y = center(r, c)
            canvas.create_rectangle(x - CELL / 2 + 2, y - CELL / 2 + 2, x + CELL / 2 - 2, y + CELL / 2 - 2,
                                    fill=TILE_A if (r + c) % 2 == 0 else TILE_B, outline="", tags=("tile",))
    for k, ch in enumerate(state["grid"]):
        x, y = center(k // N, k % N)
        canvas.create_text(x, y, text=ch, font=(FONT, max(16, int(CELL * 0.36)), "bold"), fill=INK, tags=("letter",))


def redraw_caps():
    canvas.delete("cap")
    for cells in state["missed"].values():
        capsule(cells, MISSED, "cap")
    for w, cells in state["paths"].items():
        if w not in state["animating"]:
            capsule(cells, state["colors"][w], "cap")


def draw_preview(cells, color=PREVIEW, tag="pre"):
    canvas.delete(tag)
    if cells:
        capsule(cells, color, tag, 0.76)


def pop(word, step=0):
    tag = "anim_" + word
    canvas.delete(tag)
    if word not in state["animating"]:
        return
    steps = 7
    if step > steps:
        state["animating"].discard(word)
        redraw_caps()
        return
    t = step / steps
    capsule(state["paths"][word], state["colors"][word], tag, 0.8 * (0.45 + 0.55 * t) + 0.08 * math.sin(t * math.pi))
    root.after(22, lambda: pop(word, step + 1))


def sparkle(cells):
    x, y = center(*cells[len(cells) // 2])
    parts = []
    for i in range(10):
        a = i * math.pi / 5
        item = canvas.create_polygon(star_points(x, y, 8, 0.45), fill=("#ffb703", "#ff6b9d", "#4cc9f0")[i % 3],
                                     outline="", tags=("spark",))
        parts.append((item, math.cos(a) * 4.5, math.sin(a) * 4.5))

    def step(n=0):
        if n >= 11:
            for item, vx, vy in parts:
                canvas.delete(item)
            return
        for item, vx, vy in parts:
            canvas.move(item, vx, vy)
        root.after(28, lambda: step(n + 1))
    step()


def pulse():
    canvas.delete("hint")
    h = state["hint"]
    if state["running"] and h and h[0] not in state["done"]:
        state["pulse"] += 1
        x, y = center(*h[1])
        rad = CELL * (0.36 + 0.12 * (1 + math.sin(state["pulse"] / 3)) / 2)
        canvas.create_oval(x - rad, y - rad, x + rad, y + rad, outline="#ff9f1c", width=5, tags=("hint",))
        state["pulse_job"] = root.after(50, pulse)
    else:
        state["pulse_job"] = None


def stop_celebration():
    if celeb["job"]:
        root.after_cancel(celeb["job"])
    celeb.update(job=None, frame=0, balloons=[], bits=[], count=0)
    canvas.delete("celeb")


def add_confetti():
    celeb["count"] += 1
    x = random.uniform(10, BOARD_PX - 10)
    item = canvas.create_rectangle(x, -10, x + random.randint(6, 10), -10 + random.randint(4, 7),
                                   fill=random.choice(CONFETTI), outline="", tags=("celeb",))
    celeb["bits"].append(dict(id=item, y=-10.0, vy=random.uniform(2.5, 5.0), vx=random.uniform(-1.2, 1.2)))


def add_balloon(i):
    rx = random.randint(22, 30)
    ry = rx * 1.25
    x = random.uniform(rx + 6, BOARD_PX - rx - 6)
    y = BOARD_PX + ry + random.randint(10, 260)
    color = BALLOONS[i % len(BALLOONS)]
    tag = "balloon%d" % i
    canvas.create_line(x, y + ry, x, y + ry + 52, fill="#5c6b8a", width=2, tags=("celeb", tag))
    canvas.create_polygon(x - 5, y + ry + 8, x + 5, y + ry + 8, x, y + ry - 1, fill=color, outline="", tags=("celeb", tag))
    canvas.create_oval(x - rx, y - ry, x + rx, y + ry, fill=color, outline="", tags=("celeb", tag))
    canvas.create_oval(x - rx * 0.5, y - ry * 0.65, x - rx * 0.15, y - ry * 0.3, fill="#ffffff",
                       outline="", stipple="gray50", tags=("celeb", tag))
    celeb["balloons"].append(dict(tag=tag, y=y, speed=random.uniform(4.0, 6.5), phase=random.uniform(0, 6.28)))


def start_celebration(bonus):
    stop_celebration()
    s = BOARD_PX
    canvas.create_rectangle(0, 0, s, s, fill="#ffffff", stipple="gray50", outline="", tags=("celeb",))
    for i in range(14):
        add_balloon(i)
    x0, y0, x1, y1 = s * 0.08, s * 0.27, s * 0.92, s * 0.73
    canvas.create_rectangle(x0, y0, x1, y1, fill="#fffbe8", outline="#ffb703", width=5, tags=("celeb",))
    canvas.create_text(s / 2, y0 + (y1 - y0) * 0.2, text="YOU WIN!", font=(FONT, int(s * 0.085), "bold"),
                       fill="#ff6b6b", tags=("celeb",))
    earned = stars_for(state["left"])
    for k in range(3):
        canvas.create_polygon(star_points(s / 2 + (k - 1) * s * 0.17, y0 + (y1 - y0) * 0.5, s * 0.065, 0.5),
                              fill="#ffc233" if k < earned else "#e3e8f2",
                              outline="#e09f00" if k < earned else "#c9d1e3", width=2, tags=("celeb",))
    canvas.create_text(s / 2, y0 + (y1 - y0) * 0.76, text="Score: %d" % state["score"],
                       font=(FONT, int(s * 0.05), "bold"), fill=INK, tags=("celeb",))
    canvas.create_text(s / 2, y0 + (y1 - y0) * 0.9, text="Time bonus: +%d" % bonus,
                       font=(FONT, int(s * 0.03)), fill=MUTED, tags=("celeb",))
    celeb["job"] = root.after(33, celebrate_step)


def celebrate_step():
    celeb["frame"] += 1
    if celeb["frame"] <= 100:
        for _ in range(5):
            add_confetti()
    for b in celeb["balloons"][:]:
        b["phase"] += 0.07
        canvas.move(b["tag"], math.sin(b["phase"]) * 1.3, -b["speed"])
        b["y"] -= b["speed"]
        if b["y"] < -160:
            canvas.delete(b["tag"])
            celeb["balloons"].remove(b)
    for p in celeb["bits"][:]:
        p["y"] += p["vy"]
        canvas.move(p["id"], p["vx"], p["vy"])
        if p["y"] > BOARD_PX + 20:
            canvas.delete(p["id"])
            celeb["bits"].remove(p)
    if celeb["frame"] > 100 and not celeb["balloons"] and not celeb["bits"]:
        celeb["job"] = None
        return
    celeb["job"] = root.after(33, celebrate_step)


def draw_timebar():
    timebar.delete("all")
    w = BOARD_PX
    timebar.create_line(11, 11, w - 11, 11, width=16, capstyle=tk.ROUND, fill="#bfe3fa")
    frac = max(0, state["left"]) / TIME_LIMIT
    if frac > 0:
        timebar.create_line(11, 11, 11 + (w - 22) * frac, 11, width=16, capstyle=tk.ROUND,
                            fill="#ff6b6b" if state["left"] <= 30 else "#3ddc97")


def build_words():
    for lab in wordlabels.values():
        lab.destroy()
    wordlabels.clear()
    for i, w in enumerate(sorted(state["words"])):
        lab = tk.Label(wordsframe, text=w, font=normal_font, fg=INK, bg="#eef3fb", width=10, pady=4)
        lab.grid(row=i // 2, column=i % 2, padx=4, pady=3)
        wordlabels[w] = lab


def refresh_ui():
    left = state["left"]
    timelabel.config(text="Time  %d:%02d" % (left // 60, left % 60))
    scorelabel.config(text="Score  %d" % state["score"])
    foundlabel.config(text="Found  %d / %d" % (len(state["done"]), len(state["words"])))
    draw_timebar()
    hints_left = HINT_LIMIT - state["hints_used"]
    hintbtn.text = "Hint  (%d left)" % hints_left
    hintbtn.draw()
    hintbtn.set_enabled(state["running"] and state["score"] >= HINT_COST and hints_left > 0)
    for w, lab in wordlabels.items():
        if w in state["done"]:
            lab.config(font=strike_font, fg=MUTED, bg=state["colors"][w])
        else:
            lab.config(font=normal_font, fg=INK, bg="#eef3fb")


def refresh_tracker():
    tree.delete(*tree.get_children())
    for n, run in enumerate(runs, 1):
        tree.insert("", "end", values=(n, run["result"], "%d/%d" % (run["found"], run["total"]),
                                       run["score"], run["style"]), tags=(run["result"],))
    if runs:
        tree.yview_moveto(1)
        scores = [r["score"] for r in runs]
        wins = sum(r["result"] == "WIN" for r in runs)
        tracksummary.config(text="Runs: %d   Wins: %d   Best: %d   Average: %.1f"
                            % (len(runs), wins, max(scores), sum(scores) / len(scores)))
    else:
        tracksummary.config(text="No runs yet")


def record_run(result):
    if state["recorded"]:
        return
    state["recorded"] = True
    runs.append(dict(result=result, found=len(state["done"]), total=len(state["words"]),
                     score=state["score"], style=state["style"]))
    refresh_tracker()


def new_game():
    if state["running"]:
        record_run("QUIT")
    if state["job"]:
        root.after_cancel(state["job"])
    stop_celebration()
    say("", ms=0)
    banner.config(text="Find all the hidden words!", fg=INK)
    t = time.time()
    words, grid, style_name, tries, undone, positions = make_puzzle()
    colors = {w: WORD_COLORS[i % len(WORD_COLORS)] for i, w in enumerate(sorted(words))}
    state.update(words=words, grid=grid, done=set(), paths={}, colors=colors, missed={},
                 animating=set(), first=None, left=TIME_LIMIT, running=True,
                 positions=positions, hint=None, hints_used=0, score=0, recorded=False, style=style_name)
    msg.config(text="AI used '%s': %d attempts, %d backtracks, %.2fs"
               % (style_name, tries, undone, time.time() - t))
    statlabel.config(text="AI's avg attempts (lower = better):  " + "   ".join(
        "%s %.0f" % (s, sum(v) / len(v)) for s, v in history.items() if v))
    set_face("happy")
    draw_board()
    build_words()
    refresh_ui()
    tick()


def tick():
    if not state["running"]:
        return
    if state["left"] <= 0:
        state["running"] = False
        for w in state["words"]:
            if w not in state["done"]:
                state["missed"][w] = state["positions"][w]
        state["hint"] = None
        banner.config(text="Time's up! Great try!", fg=WARM)
        say("The words you missed are shown in pink. Press New Game to try again!", WARM, ms=0)
        set_face("oops")
        record_run("LOSE")
        redraw_caps()
        refresh_ui()
        return
    state["left"] -= 1
    refresh_ui()
    state["job"] = root.after(1000, tick)


def hint():
    if not state["running"]:
        return
    if state["hints_used"] >= HINT_LIMIT:
        say("No hints left for this game!", WARM)
        return
    if state["score"] < HINT_COST:
        say("Find a word first to earn points for a hint!", WARM)
        return
    left = [w for w in state["words"] if w not in state["done"]]
    if not left:
        return
    w = random.choice(left)
    state["hint"] = (w, state["positions"][w][0])
    state["score"] -= HINT_COST
    state["hints_used"] += 1
    say("Hint: a %d-letter word starts at the glowing ring" % len(w), "#c77d00", ms=3000)
    if state["pulse_job"]:
        root.after_cancel(state["pulse_job"])
    pulse()
    refresh_ui()


def cell_at(e):
    c, r = int((e.x - PAD) // CELL), int((e.y - PAD) // CELL)
    return (r, c) if 0 <= r < N and 0 <= c < N else None


def snap(start, e):
    x0, y0 = center(*start)
    vx, vy = e.x - x0, e.y - y0
    dist = math.hypot(vx, vy)
    if dist < CELL * 0.4:
        return [start]
    dr, dc = DIR8[int(round(math.atan2(vy, vx) / (math.pi / 4))) % 8]
    step = CELL * (math.sqrt(2) if dr and dc else 1)
    cells = [start]
    for i in range(1, int(round(dist / step)) + 1):
        r, c = start[0] + dr * i, start[1] + dc * i
        if not (0 <= r < N and 0 <= c < N):
            break
        cells.append((r, c))
    return cells


def press(e):
    if state["running"]:
        start = cell_at(e)
        if start:
            state["first"] = start
            draw_preview([start])


def motion(e):
    if state["running"] and state["first"] is not None:
        draw_preview(snap(state["first"], e))


def release(e):
    if state["running"] and state["first"] is not None:
        cells = snap(state["first"], e)
        canvas.delete("pre")
        if len(cells) > 1 and not check_line(cells):
            draw_preview(cells, WRONG, "wrong")
            root.after(250, lambda: canvas.delete("wrong"))
            say("Oops, not a hidden word. Try again!", WARM, ms=1500)
    state["first"] = None
    refresh_ui()


def check_line(cells):
    text = "".join(state["grid"][y * N + x] for y, x in cells)
    found = False
    for w in state["words"]:
        if w not in state["done"] and text in (w, w[::-1]):
            state["done"].add(w)
            state["paths"][w] = cells
            state["animating"].add(w)
            state["score"] += 10 * len(w)
            found = True
            pop(w)
            sparkle(cells)
    if found:
        say(random.choice(CHEERS), GOOD, ms=1400)
        temp_face("wow")
    if len(state["done"]) == len(state["words"]):
        state["running"] = False
        bonus = state["left"]
        state["score"] += bonus
        banner.config(text="Hooray! You found them all!", fg=GOOD)
        say("Press New Game to play again!", GOOD, ms=0)
        set_face("wow")
        record_run("WIN")
        start_celebration(bonus)
    return found


canvas.bind("<ButtonPress-1>", press)
canvas.bind("<B1-Motion>", motion)
canvas.bind("<ButtonRelease-1>", release)

refresh_tracker()
new_game()
root.mainloop()