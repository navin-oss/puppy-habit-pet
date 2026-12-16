#!/usr/bin/env python3
"""
Puppy Habit Pet v4 - AI Dev Dost Pack
=====================================
Puppy tumhare laptop screen par rehta hai, habits yaad dilata hai,
games khelta hai, costumes pehenta hai, evolve hota hai - aur ab
tumse Hinglish mein chat bhi karta hai, copy kiye hue errors ko
samjhata hai (Error Detective, sab kuch local), GitHub streak ki
raksha karta hai, focus mode mein distraction par ghoorta hai,
roz DSA question + reel idea deta hai, aur tumhare todos yaad
dilata hai. Pretty pink bubble aur typing animation ke saath.

Controls:
  - Drag            : puppy ko kahin bhi le jao
  - Click           : pet karo (hearts aayenge)
  - Double-click    : treat feed karo
  - Right-click     : bada menu (game, focus, walk, naam, size, voice...)

Sirf Python standard library - kuch install nahi karna.
Windows par best (transparent background + idle detection + voice).

Run:  python puppy_pet.py          (normal)
      python puppy_pet.py --demo   (har 25 second reminder, testing ke liye)
"""

import argparse
import datetime
import hashlib
import json
import math
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
import urllib.request
import tkinter as tk
from tkinter import messagebox, simpledialog

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "data.json")
# Soft pink key colour: bubble ke rounded kinaron par pink fringe ki
# jagah ye halka pink blend hota hai, jo theme se match karta hai.
# (Ye exact colour puppy/costume art mein kahin nahi hai.)
TRANSPARENT = "#fff0f5"
IS_WINDOWS = sys.platform.startswith("win")

SIZES = {  # naam: (width, height)
    "s": (150, 170),
    "m": (190, 215),
    "l": (240, 272),
}

# costume id, label, unlock level (demo mode mein sab unlocked)
COSTUMES = [
    ("none", "🐶 Normal look", 1),
    ("sunglasses", "🕶️ Sunglasses", 1),
    ("party", "🎉 Party cap", 3),
    ("hoodie", "💻 Probably Compiling hoodie", 4),
    ("grad", "🎓 Graduation cap", 6),
    ("raincoat", "🌧️ Raincoat", 7),
    ("santa", "🎅 Santa cap", 8),
    ("hero", "🦸 Hero cape + mask", 10),
]
COSTUME_LINES = {
    "none": "Normal look, classic cute. 🐶",
    "sunglasses": "Swag mode ON. 😎 Ab main cool puppy hoon.",
    "party": "Party time! Cake kahan hai? 🎂",
    "hoodie": "Probably Compiling hoodie! >_ Ab main official coder puppy hoon.",
    "grad": "Graduate ho gaya main! 🎓 Ab job dilao bhai.",
    "raincoat": "Baarish ready! 🌧️ Chai aur pakode bhi chahiye.",
    "santa": "Ho ho ho! 🎅 Gifts mein treats chahiye bas.",
    "hero": "HERO PUPPY IS HERE! 🦸 Bugs, daro mujhse!",
}
ROAST_LINES = [
    "Bhai, code tum likhte ho, bug main pakadta hoon. Teamwork. 😏",
    "Tumhara code compile ho gaya? Aaj toh party banti hai. 🎉",
    "Screen ko ghoorne se bug nahi bhagta, bhai. Maine try kiya hai.",
    "Tum 'bas 5 minute' bolke 2 ghante code karte ho. Main sab dekhta hoon. 👀",
    "Probably Compiling? Bhai, definitely debugging. 😂",
]
JOKES = [
    "Programmer ki biwi boli: 'Doodh le aao, aur agar ande hon toh 6 le aana.' Wo 6 doodh le aaya. 🥛",
    "Bug aur feature mein fark? Feature documented hota hai. 😂",
    "Main code kyun nahi likhta? Kyunki main pehle se hi 'Puppy' class ka object hoon. 🐶",
    "Java developer ko glasses kyun chahiye? Kyunki wo C# nahi dekh sakta. 🤓",
    "Tumhara code itna slow hai, mera fetch game usse tez hai. 🎾",
    "Ek SQL query bar mein gaya, do tables ko dekh ke bola: 'Mind if I JOIN you?' 🍻",
    "Debugging matlab: detective banna us crime ke liye jo tumne khud kiya. 🕵️",
]
MOTIVATION_LINES = [
    "Bhai, tum DKTE se AI Engineer banne nikle ho. Ek din ka mood poori kahani nahi hota. Lage raho. 🚀",
    "Chhota step lo: sirf 25 minute focus. Main guard kar raha hoon. 🎯",
    "Yaad karo, tumne Hackathon Factory banayi thi. Ye problem usse chhoti hai. 💪",
    "Thak gaye ho toh rest lo, haar mat maano. Main yahin hoon. 🐶",
    "Consistency hi superpower hai. Aaj ek commit, ek question, ek reel — bas itna.",
]
# (topic, question, hint)
DSA_BANK = [
    ("Arrays", "Two Sum: array mein do numbers dhoondho jinka sum target ho.",
     "HashMap mein value -> index rakho, O(n) ho jayega."),
    ("Binary Search", "Rotated sorted array mein minimum element dhoondho.",
     "Mid ko right se compare karo, aadha hissa hamesha sorted hota hai."),
    ("Strings", "String ka sabse lamba palindromic substring nikalo.",
     "Har center se expand karo — odd aur even dono."),
    ("Linked List", "Linked list ko reverse karo, bina extra space ke.",
     "Teen pointer: prev, curr, next. Bas order sambhalo."),
    ("Stack", "Valid Parentheses check karo: ()[]{} sahi order mein hain?",
     "Opening push, closing par top match karo."),
    ("Sliding Window", "Bina repeat hue sabse lambi substring ki length nikalo.",
     "Window badhao, repeat aaye toh left se shrink karo."),
    ("Trees", "Binary tree ki maximum depth nikalo.",
     "Recursion: 1 + max(left, right). Base case null = 0."),
    ("Graphs", "Grid mein islands count karo (1 = zameen).",
     "DFS/BFS se poora island visit karke mark kar do."),
    ("DP", "Climbing Stairs: n seedhiyan, 1 ya 2 step — kitne tareeke?",
     "Fibonacci hi hai: dp[i] = dp[i-1] + dp[i-2]."),
    ("Hashing", "Array mein sabse zyada baar aane wala element (majority) dhoondho.",
     "Boyer-Moore voting: count badhao/ghatao."),
    ("Two Pointers", "Sorted array se duplicates hatao in-place.",
     "Slow pointer unique jagah, fast pointer scan kare."),
    ("Heap", "Stream mein Kth largest element hamesha ready rakho.",
     "Size-K ka min-heap rakho, top hi jawab hai."),
    ("Backtracking", "N-Queens: n queens ko board par bina takraye rakho.",
     "Row by row rakho, column/diagonal sets se check karo."),
    ("Greedy", "Minimum coins se amount banao (coin change greedy kab fail hota hai?)",
     "Greedy har coin system par nahi chalta — DP safe hai."),
    ("Bit Magic", "Array mein akela number dhoondho, baaki sab do baar aaye hain.",
     "Sabka XOR kar do, jode cancel ho jayenge."),
    ("Sorting", "0, 1, 2 ko sort karo bina sort() ke (Dutch flag).",
     "Teen pointer: low, mid, high."),
    ("Queue", "Binary tree ka level-order traversal karo.",
     "Queue mein level by level daalo."),
    ("Recursion", "Power(x, n) ko O(log n) mein calculate karo.",
     "n aadha karo, result square karo."),
    ("Intervals", "Overlapping intervals ko merge karo.",
     "Start se sort karo, phir ek-ek karke merge."),
    ("Matrix", "Matrix ko 90 degree rotate karo in-place.",
     "Pehle transpose, phir har row reverse."),
]
REEL_IDEAS = [
    "Hook: 'Maine apne doodle ko desktop puppy bana diya' — fetch game dikhao 🎾",
    "DSA ko anime style mein: Binary Search = Naruto ka clone search 🍥",
    "'3 AI tools jo student ko free milte hain' — screen recording ke saath",
    "Mad Scientist ML: 'Neural network matlab dimaag ki copy?' whiteboard par",
    "Pencil sketch mein samjhao: API kya hoti hai, waiter wali kahani se",
    "'Mera code 3 AM par kyun chalta hai, subah kyun nahi?' — relatable roast",
    "Hackathon Factory ka 30-second demo: clone, brief, ek prompt, project ready",
    "'ChatGPT ko prompt aise do, jawab aisa milega' — before/after dikhao",
    "Git commit streak challenge: Day 1 se shuru karo, audience ko jodo",
    "'Java vs Python: kaunsi seekhun?' — dono mein same program dikhao",
    "Error Detective demo: error copy karo, puppy samjhata hai 🕵️",
    "'5 VS Code shortcuts jo tumhe pro banayenge'",
    "Apne puppy pet ke costumes dikhao — level unlock wala drama 🎩",
    "'AI agent kya hota hai?' — chai-tapri style mein samjhao",
    "Portfolio website ka before/after, 20 second mein",
    "'Internship ke liye resume mein ye galti mat karo'",
    "Token kya hota hai — pizza slices wali analogy se 🍕",
    "'Maine 7 din mein kya seekha' — weekly recap series shuru karo",
    "Claude Code / AI coding tool se live chhota app banao, timer ke saath",
    "'Placement season aa raha hai' — apni taiyaari ki checklist dikhao",
]

# Error Detective ka gyaan: (pattern, title, Hinglish samjhaya hua)
ERROR_KNOWLEDGE = [
    (r"NullPointerException", "NullPointerException (Java)",
     "Kisi null object par method/field use karne ki koshish hui.\n"
     "Fix: stack trace ki pehli line par jao, dekho kaunsi cheez null hai. "
     "Use pehle initialize karo ya null-check lagao: if (x != null)."),
    (r"ArrayIndexOutOfBounds|IndexError", "Index out of bounds",
     "Array/list ke size se bahar ka index maang liya.\n"
     "Fix: index 0 se length-1 ke beech rakho. Loop ki condition check karo, "
     "khaas karke <= ki jagah < hona chahiye tha shayad."),
    (r"TypeError", "TypeError",
     "Galat type ki value par operation hua — jaise number + string, ya "
     "jo function nahi hai use call kar diya.\n"
     "Fix: error wali line par har variable ka type print karke dekho."),
    (r"SyntaxError|IndentationError", "Syntax / Indentation error",
     "Code likhne ke rules toote hain — bracket, colon ya spaces ki gadbad.\n"
     "Fix: error jis line ko dikhaye, usse ek line upar bhi dekho. "
     "Python mein indentation (spaces) sabse bada culprit hai."),
    (r"ModuleNotFoundError|ImportError|Cannot find module",
     "Module nahi mila",
     "Jo library import ki, wo installed nahi hai ya naam galat hai.\n"
     "Fix: pip install <module> (Python) ya npm install <package> (JS). "
     "Virtual environment active hai ya nahi, ye bhi check karo."),
    (r"NameError|cannot find symbol", "Naam nahi mila",
     "Variable/function use kiya jo define hi nahi hua, ya spelling alag hai.\n"
     "Fix: naam ki spelling aur scope check karo — kahin dusre function ke "
     "andar toh define nahi kar diya?"),
    (r"KeyError", "KeyError (dictionary)",
     "Dictionary mein wo key hai hi nahi jo tum maang rahe ho.\n"
     "Fix: dict.get(key, default) use karo, ya pehle 'if key in dict' check karo."),
    (r"AttributeError", "AttributeError",
     "Object ke paas wo method/attribute hai hi nahi jo tum bula rahe ho.\n"
     "Fix: object ka type check karo — kahin None toh nahi aa gaya? "
     "Method ke naam ki spelling bhi dekho."),
    (r"ValueError", "ValueError",
     "Type sahi hai par value galat hai — jaise int('abc') kar diya.\n"
     "Fix: conversion se pehle value print karo, try-except lagao."),
    (r"ZeroDivisionError|ArithmeticException", "Zero se divide",
     "Kisi number ko 0 se divide kar diya. Maths bhi mana karta hai.\n"
     "Fix: divide karne se pehle denominator != 0 check karo."),
    (r"FileNotFoundError|No such file", "File nahi mili",
     "Jo file kholne gaye, wo us path par hai hi nahi.\n"
     "Fix: path print karo, current working directory check karo. "
     "Relative path aksar yahin dhokha deta hai."),
    (r"EADDRINUSE|Address already in use", "Port pehle se busy hai",
     "Wo port (jaise 3000/8080) par pehle se koi server chal raha hai.\n"
     "Fix: purana server band karo, ya dusra port use karo."),
    (r"Connection refused|ECONNREFUSED", "Connection refused",
     "Jis server/database se connect kar rahe ho, wo chal hi nahi raha.\n"
     "Fix: pehle server/DB start karo, phir port aur URL check karo."),
    (r"CORS", "CORS error",
     "Browser ne dusre origin ki request rok di — server ne permission nahi di.\n"
     "Fix: backend mein CORS allow karo (Spring: @CrossOrigin, "
     "Express: cors middleware)."),
    (r"StackOverflowError|RecursionError|maximum recursion",
     "Stack overflow / infinite recursion",
     "Function khud ko bina ruke bulata raha.\n"
     "Fix: base case check karo — recursion rukne ki shart sahi hai? "
     "Har call mein problem chhoti ho rahi hai?"),
    (r"ClassCastException", "ClassCastException (Java)",
     "Ek type ke object ko zabardasti dusre type mein badalne ki koshish.\n"
     "Fix: cast se pehle instanceof se check karo."),
    (r"OutOfMemoryError|JavaScript heap out of memory", "Memory khatm",
     "Program ne RAM se zyada memory maang li — aksar infinite loop/list.\n"
     "Fix: loop aur badi list check karo, data chunks mein process karo."),
    (r"merge conflict|CONFLICT", "Git merge conflict",
     "Do branches ne ek hi line badal di, Git confuse ho gaya.\n"
     "Fix: file kholo, <<<<<<< aur >>>>>>> ke beech ka sahi code rakho, "
     "markers hatao, phir add + commit karo."),
    (r"Permission denied|Access is denied", "Permission denied",
     "File/folder use karne ki permission nahi hai, ya file kahin khuli hai.\n"
     "Fix: file band karo, sahi folder mein ho ya nahi dekho, "
     "zaroorat pade toh admin terminal use karo."),
    (r"\b404\b|Not Found", "404 — nahi mila",
     "Jo URL/resource maanga, server par hai hi nahi.\n"
     "Fix: URL ki spelling aur route mapping check karo."),
    (r"\b500\b|Internal Server Error", "500 — server error",
     "Galti server ke code mein hai, tumhari request mein nahi.\n"
     "Fix: server ke logs dekho, asli exception wahi milega."),
    (r"ReferenceError", "ReferenceError — naam hi nahi mila",
     "Jo variable/function use kiya, wo define hi nahi hua ya spelling "
     "galat hai. Pehle declare karo, phir use karo."),
    (r"[Ss]egmentation fault|SIGSEGV", "Segmentation Fault",
     "C/C++ mein pointer aisi jagah gaya jahan jaana mana tha. Array ke "
     "bahar index ya NULL pointer check karo."),
    (r"syntax error at or near|ORA-\d+|error in your SQL",
     "SQL Syntax Error",
     "Query ki likhaai galat hai — comma, quote ya keyword miss ho raha "
     "hai. Query chhota karke ek-ek hissa test karo."),
    (r"Cannot connect to the Docker daemon", "Docker chal nahi raha",
     "Docker Desktop kholo, ready hone do, phir command dobara chalao."),
    (r"npm ERR|ERESOLVE", "npm ki gadbad",
     "Package versions lad rahe hain. node_modules aur package-lock.json "
     "delete karke npm install dobara karo."),
    (r"No matching distribution|Could not find a version",
     "pip ko package nahi mila",
     "Naam/version galat hai ya Python version se match nahi karta."),
    (r"BeanCreationException|No qualifying bean", "Spring Bean nahi bana",
     "@Component/@Service annotation aur package scan check karo."),
    (r"Invalid hook call", "React Hook galat jagah",
     "Hooks sirf component ke sabse upar, bina condition ke chalte hain."),
    (r"JSONDecodeError|not valid JSON", "JSON kharab hai",
     "Data sahi JSON nahi hai — raw response print karke dekho."),
    (r"\b401\b|Unauthorized", "401 — pehchan nahi hui",
     "Login/token missing ya expire. Naya token sahi header mein bhejo."),
    (r"\b403\b|Forbidden", "403 — permission nahi hai",
     "Login hai, lekin is kaam ki ijazat nahi. Role check karo."),
]
ERROR_HINTS = re.compile(
    r"Traceback|Exception|Error|error|FAILED|failed|npm ERR|panic:|"
    r"at [\w.$]+\([\w.]+\.java:\d+\)|segmentation fault|"
    r"BUILD FAILURE|Compilation failed|cannot find|not defined|"
    r"is not a function|undefined|exit code|syntax", re.IGNORECASE)


def explain_error(text):
    """Error text se (title, Hinglish explanation) ya None."""
    if not text or len(text) < 8:
        return None
    for pattern, title, explanation in ERROR_KNOWLEDGE:
        if re.search(pattern, text):
            return title, explanation
    if ERROR_HINTS.search(text):
        first = next((ln.strip() for ln in text.splitlines()
                      if ERROR_HINTS.search(ln)), "Error")
        return ("Kuch error dikha hai",
                f"Ye line mili: {first[:110]}\n"
                "Pehle error ki sabse upar wali line padho — wahi asli wajah "
                "batati hai. Phir file aur line number par jao. "
                "Samajh na aaye toh error ko chat mein paste karke mujhse poochho!")
    return None


DISTRACTION_WORDS = ("youtube", "instagram", "facebook", "netflix",
                     "prime video", "hotstar", "reddit", "twitter",
                     "snapchat", "twitch")


def is_distraction_title(title):
    low = (title or "").lower()
    return any(word in low for word in DISTRACTION_WORDS)


def daily_pick(bank, day=None):
    """Date ke hisaab se roz ka ek item — poora din wahi rehta hai."""
    day = day or datetime.date.today()
    return bank[day.toordinal() % len(bank)]


def contributions_today(html, today=None):
    """GitHub contributions page se aaj contribution hua ya nahi.

    Page mein har din ka cell hota hai:
    <td ... data-date="2026-12-16" data-level="2" ...>
    level 0 = koi contribution nahi, 1-4 = contribution hua.
    Return: True/False, ya None agar page samajh na aaye.
    """
    if not html:
        return None
    today = today or datetime.date.today()
    date_str = today.isoformat()
    for tag in re.findall(r"<td[^>]*>", html):
        if f'data-date="{date_str}"' in tag:
            level = re.search(r'data-level="(\d+)"', tag)
            if level:
                return int(level.group(1)) > 0
            count = re.search(r'data-count="(\d+)"', tag)
            if count:
                return int(count.group(1)) > 0
            return None
    return None


def github_commit_today(events, today=None):
    """GitHub public events mein aaj ka PushEvent hai?"""
    today = today or datetime.date.today()
    for event in events or []:
        if event.get("type") != "PushEvent":
            continue
        created = event.get("created_at", "")
        try:
            when = datetime.datetime.strptime(
                created, "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=datetime.timezone.utc).astimezone()
        except ValueError:
            continue
        if when.date() == today:
            return True
    return False


# ---------------------------------------------------------- advanced chat
ABUSE_WORDS = (
    "madarchod", "bhenchod", "behenchod", "chutiya", "chutiye", "harami",
    "kamina", "kamine", "saala", "sala kutta", "fuck", "fucking", "shit",
    "bitch", "bastard", "asshole", "dickhead", "motherfucker",
)
WRONG_REQUESTS = (
    "exam mein cheating", "cheating karna hai", "password chura",
    "account hack", "hack karna hai", "kisi ka phone hack",
    "otp bata", "otp chahiye", "fake certificate", "jhootha resume",
)

# topic -> (samjhaya hua, example)
CONCEPTS = {
    "binary search": (
        "Binary Search sorted array mein beech wala element dekh kar "
        "aadha hissa kaat deta hai. Har step mein search aadha — isliye "
        "O(log n), matlab 10 lakh items mein bhi sirf ~20 steps.",
        "Array [2,5,8,12,16], target 12: mid=8 chhota hai, right half "
        "[12,16] mein dekho, mil gaya. Java mein lo/hi/mid teen pointer rakho."),
    "recursion": (
        "Recursion matlab function ka khud ko chhoti problem ke saath "
        "bulana. Do cheezein zaroori: base case (rukne ki shart) aur "
        "har call mein problem chhoti hona.",
        "Factorial: fact(5) = 5 * fact(4), fact(1) = 1 base case. "
        "Base case bhool gaye toh StackOverflow pakka."),
    "dynamic programming": (
        "DP matlab badi problem ko chhoti overlapping problems mein todna "
        "aur unke jawab yaad rakhna, taaki dobara calculate na karna pade.",
        "Fibonacci mein fib(40) bina DP ke crores calls, DP ke saath sirf 40. "
        "Pehle recursion likho, phir memoization, phir table."),
    "dp": (
        "DP matlab badi problem ko chhoti overlapping problems mein todna "
        "aur jawab yaad rakhna. Pehle recursion, phir memo, phir table.",
        "Climbing stairs: dp[i] = dp[i-1] + dp[i-2]. Bas yahi pattern hai."),
    "linked list": (
        "Linked List mein har node ke paas data aur agle node ka address "
        "hota hai. Insert/delete O(1) agar node pata ho, lekin kisi index "
        "tak jaana O(n) hai — array ka ulta.",
        "Train ke dabbe samjho: har dabba agle se juda hai. Beech mein "
        "dabba jodna easy, 50th dabba dhoondhna paidal chalna padega."),
    "stack": (
        "Stack LIFO hai — Last In First Out. Upar rakha, upar se uthaya. "
        "Push, pop, peek teen operation.",
        "Browser ka back button, undo, bracket matching — sab stack hai. "
        "Thali-on ka dher samjho."),
    "queue": (
        "Queue FIFO hai — First In First Out. Pehle aaya, pehle gaya. "
        "Enqueue peeche se, dequeue aage se.",
        "Ticket ki line samjho. BFS traversal mein queue hi kaam aati hai."),
    "hashmap": (
        "HashMap key ko hash karke seedha uski jagah par value rakhta hai, "
        "isliye search/insert average O(1). Collision ho toh bucket mein list.",
        "Dictionary samjho: shabd (key) se matlab (value) turant. "
        "Two Sum isi se O(n) hota hai."),
    "tree": (
        "Tree ek hierarchy hai: root se branches, leaves tak. Binary tree "
        "mein har node ke max 2 bachche. BST mein left chhota, right bada, "
        "isliye search O(log n).",
        "Family tree ya folder structure. Traversal teen: inorder (sorted "
        "milta hai BST mein), preorder, postorder."),
    "graph": (
        "Graph nodes aur edges ka jaal hai — doston ka network, map ke "
        "sheher. BFS queue se level-by-level, DFS recursion se gehraai mein.",
        "Google Maps ka shortest path Dijkstra se, doston ke connection "
        "BFS se. Adjacency list mein store karte hain."),
    "sorting": (
        "Sorting mein Merge Sort aur Quick Sort O(n log n) wale raja hain. "
        "Bubble/Selection sirf seekhne ke liye, O(n²) slow hain.",
        "Java mein Arrays.sort() dual-pivot quicksort hai. Interview mein "
        "merge sort ka divide-and-conquer samjhana padta hai."),
    "oop": (
        "OOP ke 4 stambh: Encapsulation (data chhupana), Inheritance "
        "(parent se गुण lena), Polymorphism (ek naam, kai roop), "
        "Abstraction (andar ka jhanjhat chhupana).",
        "Car class: engine andar chhupa (encapsulation), ElectricCar usi "
        "se bani (inheritance), start() dono ka alag (polymorphism)."),
    "api": (
        "API do software ke beech ka waiter hai — tum order (request) dete "
        "ho, kitchen (server) se khana (response) laata hai. REST API mein "
        "GET/POST/PUT/DELETE aur JSON chalta hai.",
        "Weather app API se data maangti hai: GET /weather?city=Sangli, "
        "jawab JSON mein temperature. Bas yahi hai API."),
    "database": (
        "Database data ko table mein rakhta hai taaki search, update aur "
        "relation easy ho. SQL mein SELECT, INSERT, JOIN chalta hai. "
        "Index lagao toh search tez, bina index poori table scan.",
        "Student table aur Marks table ko JOIN karke topper nikalo — "
        "ek query, kaam khatm."),
    "sql": (
        "SQL database se baat karne ki bhasha hai: SELECT padho, INSERT "
        "daalo, UPDATE badlo, DELETE hatao, JOIN tables jodo.",
        "SELECT name FROM students WHERE marks > 90 ORDER BY marks DESC; "
        "— 90 se upar wale, bade se chhote."),
    "git": (
        "Git code ka time machine hai: commit matlab snapshot, branch "
        "matlab alag line par kaam, merge matlab wapas jodna. GitHub usi "
        "ka online ghar hai.",
        "Roz chhota commit karo, message saaf likho: 'fix: login bug'. "
        "Streak bhi banegi, history bhi."),
    "docker": (
        "Docker app ko uske saare samaan ke saath ek dabbe (container) "
        "mein band kar deta hai — 'mere laptop par chalta tha' wali "
        "problem khatm, har jagah waisa hi chalega.",
        "Dockerfile mein likho kya chahiye, image banti hai, container "
        "chalta hai. Tiffin samjho — khana har jagah garam."),
    "machine learning": (
        "Machine Learning mein computer ko rules nahi dete, examples dete "
        "hain — wo khud pattern seekhta hai. Data, model, training, "
        "prediction yahi cycle hai.",
        "1000 billi-kutte ki photo dikhao, model seekh jayega kaun billi "
        "hai. Tumhara FinBehaviour AI bhi yahi karta hai."),
    "neural network": (
        "Neural Network dimaag ke neurons ki nakal hai: layers mein chhote "
        "units, har connection ka weight. Galti par weights adjust hote "
        "hain — isi ko training kehte hain.",
        "Input photo -> hidden layers features pehchanti hain -> output "
        "'billi 92%'. Mad Scientist series mein yahi samjhaya tha tumne."),
    "llm": (
        "LLM (Large Language Model) arabon shabdon par trained model hai "
        "jo agla shabd predict karke jawab banata hai. ChatGPT, Claude, "
        "Gemini sab LLM hain.",
        "Tum 'Probably' likho, model 'Compiling' guess kare — bas yahi "
        "khel bade scale par hai."),
    "token": (
        "Token text ke chhote tukde hain jinme LLM padhta hai — kabhi "
        "poora shabd, kabhi aadha. 'Compiling' ke 2 token ho sakte hain. "
        "API ka paisa tokens par lagta hai.",
        "Pizza ke slices samjho: poori pizza ek baar mein nahi, tukdon "
        "mein khayi jati hai."),
    "java vs python": (
        "Java tez, strict aur bade backend systems ke liye best hai. "
        "Python easy aur AI/ML ka raja hai. Tum dono jaante ho — ye "
        "combination placement mein sona hai.",
        "Backend job: Java + Spring Boot. AI project: Python + FastAPI. "
        "Tumhara plan bilkul sahi hai bhai."),
    "spring boot": (
        "Spring Boot Java mein backend banane ka shortcut hai — server, "
        "database, security sab ready-made milta hai, tum sirf apna logic "
        "likhte ho.",
        "@RestController likho, API taiyaar. @Autowired se dependency "
        "khud aa jati hai. Yahi magic hai."),
    "placement": (
        "Placement ke teen stambh: DSA (roz 1-2 question), ek strong "
        "project jo samjha sako, aur core subjects (OOP, DBMS, OS, CN). "
        "Resume mein wahi likho jo bol sakte ho.",
        "Tumhare paas projects hain, GitHub hai, content hai. Ab bas DSA "
        "consistency aur mock interview chahiye."),
    "resume": (
        "Resume ek page, saaf headings: skills, projects (link ke saath), "
        "experience, achievements. Har bullet mein number daalo — "
        "'accuracy badhayi' nahi, '87% accuracy' likho.",
        "Project ke neeche tech stack aur GitHub link zaroor do. "
        "Recruiter 10 second dekhta hai, wahi 10 second jeeto."),
    "internship": (
        "Internship ke liye: LinkedIn active rakho, roz 5 jagah apply "
        "karo, projects ke demo ready rakho. Paid genuine hi lena, "
        "pay-to-join wale scam se door rehna.",
        "Referral sabse tez raasta hai — seniors aur community se "
        "connect karo, kaam dikhao, maango mat pehle."),
}

CONCEPTS.update({
    "java": (
        "Java ek powerful programming language hai jo bade backend "
        "systems, Android apps aur enterprise software mein use hoti hai. "
        "Iska motto hai 'Write Once, Run Anywhere' — code ek baar likho, "
        "JVM ki wajah se har computer par chalta hai. OOP iski jaan hai.",
        "public class Main { public static void main(String[] args) { "
        "System.out.println(\"Hello\"); } } — ye Java ka pehla program hai. "
        "Tumhari primary language bhi yahi hai bhai."),
    "python": (
        "Python easy aur readable language hai — English jaise padhi jati "
        "hai. AI/ML, data science, automation aur web backend (FastAPI, "
        "Django) mein raja hai.",
        "print('Hello') bas ek line. Java ke 5 line wala kaam Python mein "
        "1 line mein — isliye AI wale ise pasand karte hain."),
    "javascript": (
        "JavaScript web ki language hai — website ko zinda karti hai. "
        "Button click, animation, form check sab JS se hota hai. Node.js "
        "se backend bhi banta hai.",
        "console.log('Hello') browser console mein chalao. React, "
        "Angular sab isi par bane hain."),
    "c++": (
        "C++ tez aur powerful language hai — games, operating system aur "
        "competitive programming mein use hoti hai. Memory par seedha "
        "control milta hai, isliye speed zyada, zimmedari bhi zyada.",
        "cout << \"Hello\"; — DSA ke bahut se topper C++ use karte hain "
        "kyunki STL ready-made milta hai."),
    "html": (
        "HTML website ka dhancha (skeleton) hai — heading, paragraph, "
        "button, image kahan hoga ye HTML batata hai. Ye programming "
        "language nahi, markup language hai.",
        "<h1>Hello</h1> likho, badi heading taiyaar. CSS rang deta hai, "
        "JavaScript harkat."),
    "css": (
        "CSS website ko sundar banata hai — rang, font, layout, animation. "
        "HTML dhancha hai toh CSS uska kapda aur makeup hai.",
        "color: pink; likho, text gulabi. Tumhare puppy ka bubble bhi "
        "gulabi hai, dekha?"),
    "react": (
        "React Facebook ki banayi JavaScript library hai jisse website ke "
        "tukde (components) bana kar jodte hain. Ek baar component banao, "
        "baar-baar use karo.",
        "Button component ek baar, poori site par wahi button. Instagram "
        "web React par hai."),
    "array": (
        "Array ek hi type ki cheezon ki kataar hai, har cheez ka number "
        "(index) 0 se shuru. Index se seedha pahunchna O(1), beech mein "
        "ghusana O(n).",
        "marks[0] pehla number. Almari ke khaane samjho — number batao, "
        "cheez turant."),
    "string": (
        "String aksharon ki mala hai — naam, message, text sab string. "
        "Java mein String badli nahi ja sakti (immutable), badalna ho toh "
        "StringBuilder use karo.",
        "\"Probably Compiling\" ek string hai. length() se lambai, "
        "charAt(0) se pehla akshar."),
    "operating system": (
        "Operating System computer ka manager hai — Windows, Linux, "
        "Android. Ye apps ko memory, CPU aur file deta hai aur sabko "
        "line mein rakhta hai.",
        "Tum puppy chala rahe ho, browser bhi, music bhi — OS sabko "
        "baari-baari CPU deta hai, tumhe lagta hai sab saath chal raha hai."),
    "computer network": (
        "Computer Network matlab computeron ka aapas mein baat karna — "
        "internet iska sabse bada roop hai. Data chhote packets mein "
        "toot kar jata hai, TCP unhe sahi order mein jodta hai.",
        "Website khulti hai toh tumhara browser server se HTML maangta "
        "hai — yahi network hai. Tumhari notebook series Part 2 yahi tha."),
    "dbms": (
        "DBMS database ko sambhalne wala software hai — MySQL, PostgreSQL, "
        "MongoDB. Data surakshit rakhna, tez dhoondhna, ek saath kai "
        "logon ko dena iska kaam hai.",
        "Bank ka paisa DBMS mein rehta hai — galti ki gunjaish nahi, "
        "isliye ACID rules chalte hain."),
    "data structure": (
        "Data Structure data ko rakhne ka tareeka hai — array, linked "
        "list, stack, queue, tree, graph, hashmap. Sahi structure chuno "
        "toh program tez, galat chuno toh slow.",
        "Naam dhoondhna hai toh hashmap, line lagani hai toh queue, "
        "hierarchy hai toh tree. Bas yahi kala hai."),
    "algorithm": (
        "Algorithm kisi kaam ko karne ke step-by-step nirdesh hain — "
        "chai banane ki recipe bhi algorithm hai. Achha algorithm matlab "
        "kam steps mein sahi jawab.",
        "Binary search ek algorithm hai: beech dekho, aadha kaato, "
        "dohrao. Recipe saaf, kaam tez."),
    "compiler": (
        "Compiler tumhare code ko machine ki bhasha mein badalta hai. "
        "Java ka compiler bytecode banata hai, JVM use chalata hai. "
        "Galti ho toh compiler pehle hi rok deta hai.",
        "Probably Compiling naam hi yahan se aaya hai bhai — code compile "
        "ho ya na ho, tum hero ho."),
    "internet": (
        "Internet duniya bhar ke computeron ka jaal hai. Website ke naam "
        "(DNS) se address milta hai, phir data packets mein safar karke "
        "tum tak aata hai — sekandon mein.",
        "navinai.xyz kholte hi DNS address dhoondhta hai, server page "
        "bhejta hai, browser dikhata hai."),
    "website": (
        "Website server par rakhe pages hain jo browser mein khulte hain. "
        "HTML dhancha, CSS sajawat, JavaScript harkat, backend dimaag.",
        "Tumhari portfolio navinai.xyz ek website hai — Probably "
        "Compiling ka ghar."),
    "chatgpt": (
        "ChatGPT OpenAI ka LLM chatbot hai — arabon shabdon par trained, "
        "agla shabd predict karke jawab banata hai. Claude aur Gemini "
        "iske bhai-bandhu hain.",
        "Tum sawal likhte ho, model pattern se jawab bunta hai. Jaadu "
        "nahi, maths hai — bahut badi maths."),
})

CONCEPTS.update({
    "code": (
        "Code computer ko diye gaye nirdesh hain, kisi programming "
        "language mein likhe hue. Jaise recipe padh kar khana banta hai, "
        "code padh kar computer kaam karta hai — app, website, game sab "
        "code se bane hain.",
        "print('Hello') ek line ka code hai. Lakhon aisi lines milkar "
        "Instagram banta hai."),
    "coding": (
        "Coding matlab computer ke liye code likhna — problem ko chhote "
        "steps mein todna aur language mein samjhana. Seekhne ka best "
        "tareeka: roz thoda likho, galti karo, sudharo.",
        "Pehla program 'Hello World', phir calculator, phir apna project. "
        "Tum toh bahut aage nikal chuke ho bhai."),
    "programming": (
        "Programming sochne ki kala hai: problem samjho, steps banao, "
        "code likho, test karo. Language badalti rehti hai, soch hamesha "
        "kaam aati hai.",
        "Java ho ya Python, loop aur condition wahi rehte hain. Isliye "
        "DSA seekhna sabse badi investment hai."),
    "computer": (
        "Computer ek machine hai jo data leti hai (input), uspar kaam "
        "karti hai (processing), aur jawab deti hai (output). CPU dimaag, "
        "RAM chhoti yaad, storage badi yaad hai.",
        "Keyboard se likha, CPU ne socha, screen par dikha — yahi cycle "
        "har second crores baar chalti hai."),
    "software": (
        "Software computer ke program hain — app, website, game. Hardware "
        "shareer hai toh software uski jaan hai, bina software computer "
        "ek dabba hai.",
        "Tumhara puppy ek software hai bhai, aur main usi mein rehta hoon."),
    "hardware": (
        "Hardware computer ke woh hisse hain jinhe chhoo sakte ho — CPU, "
        "RAM, keyboard, screen. Software unhe chalata hai.",
        "Phone ka camera hardware, camera app software. Dono milkar "
        "photo khinchti hai."),
    "variable": (
        "Variable ek dabba hai jisme value rakhi jati hai — number, naam, "
        "kuch bhi. Naam se dabba milta hai, value badal sakti hai.",
        "int marks = 90; — marks naam ke dabbe mein 90 rakha. Baad mein "
        "marks = 95 kar sakte ho."),
    "function": (
        "Function kaam ka ek packet hai — naam do, andar steps likho, "
        "jab chahiye bula lo. Ek baar likho, baar-baar use karo, code "
        "saaf rehta hai.",
        "chaiBanao() function: paani, patti, doodh, cheeni. Har baar "
        "poora likhne ki zaroorat nahi, bas bulao."),
    "loop": (
        "Loop ek kaam ko baar-baar karata hai jab tak shart poori na ho. "
        "For loop gin kar, while loop shart dekh kar chalta hai.",
        "1 se 100 tak number print karne ke 100 line nahi, ek loop. "
        "Yahi programming ki taakat hai."),
    "class": (
        "Class ek naksha (blueprint) hai, object us nakse se bani asli "
        "cheez. Class mein data aur kaam dono hote hain.",
        "Car class naksha hai, tumhari car object. Ek nakse se hazaaron "
        "car ban sakti hain."),
    "object": (
        "Object class se bani asli cheez hai, jiska apna data hota hai. "
        "OOP mein sab kuch object ke aas-paas ghoomta hai.",
        "Student class se Navin object bana — naam, marks sab uske apne."),
    "bug": (
        "Bug code ki galti hai jisse program galat chalta hai ya ruk jata "
        "hai. Naam purani kahani se aaya jab asal keeda computer mein "
        "ghus gaya tha.",
        "Bug mile toh ghabrao mat — error padho, line dekho, value print "
        "karo. Main Error Detective hoon, copy kar do."),
    "frontend": (
        "Frontend website ka woh hissa hai jo user dekhta hai — button, "
        "rang, layout. HTML, CSS, JavaScript, React se banta hai.",
        "Restaurant ka dining area frontend hai, kitchen backend. "
        "Tumhe backend zyada pasand hai, pata hai mujhe."),
    "backend": (
        "Backend parde ke peeche ka dimaag hai — database, login, "
        "calculation, API. Java Spring Boot, Node, FastAPI se banta hai. "
        "Tumhari pasand yahi hai bhai.",
        "Login dabate hi backend check karta hai password sahi hai ya "
        "nahi. User ko sirf 'Welcome' dikhta hai."),
    "full stack": (
        "Full Stack developer frontend bhi banata hai, backend bhi — "
        "poori website akela khadi kar sakta hai.",
        "React + Spring Boot + MySQL jaanne wala full stack hai. Tum "
        "usi raaste par ho."),
    "cloud": (
        "Cloud matlab dusre ke computer (server) internet par kiraye par "
        "lena — AWS, Google Cloud, Azure. Apna server kharidne ki "
        "zaroorat nahi.",
        "Google Drive cloud hai — photo tumhare phone mein nahi, Google "
        "ke server par hai, kahin se bhi mil jati hai."),
    "devops": (
        "DevOps code ko banane se lekar live karne tak ka safar automatic "
        "karta hai — Docker, CI/CD, Kubernetes iske auzaar hain.",
        "Code push karo, test khud chale, deploy khud ho jaye — yahi "
        "DevOps ka jaadu hai."),
    "cyber security": (
        "Cyber Security computer aur data ko choron (hackers) se bachana "
        "hai — password, encryption, firewall iske hathiyaar hain.",
        "OTP kisi ko mat do, yahi pehli security hai. Baaki sab uske "
        "baad aata hai."),
    "data": (
        "Data jaankari hai — number, naam, photo, video sab data hai. "
        "Data ko samajh kar faisla lena hi aaj ki sabse badi taakat hai.",
        "Tumhare reel ke views data hain — unhe dekh kar tum seekhte ho "
        "kya chalta hai."),
    "app": (
        "App (application) kisi kaam ke liye bana program hai — phone par "
        "WhatsApp, laptop par browser. Har app ke peeche code, design "
        "aur database hota hai.",
        "Tumhara puppy bhi ek chhoti si desktop app hai bhai."),
    "artificial intelligence": (
        "Artificial Intelligence matlab machine ko insaan jaise sochna "
        "sikhana — samajhna, seekhna, jawab dena. ML aur LLM iske hisse "
        "hain. Tumhari degree bhi yahi hai bhai.",
        "ChatGPT, photo pehchan, gaana sujhana — sab AI hai. Aur tum "
        "AI Engineer banne wale ho."),
    "machine": (
        "Machine koi bhi auzaar hai jo kaam asaan kare — computer sabse "
        "samajhdaar machine hai kyunki use program karke kuch bhi karaya "
        "ja sakta hai.",
        "Calculator ek kaam ki machine, computer hazaar kaam ki."),
})

CONCEPTS.update({
    "cpu": ("CPU computer ka dimaag hai — saari calculation aur faisle "
            "yahi karta hai. Zyada cores matlab ek saath zyada kaam, "
            "zyada GHz matlab tez kaam.",
            "Intel i5, AMD Ryzen CPU hain. Tum code chalate ho, CPU use "
            "execute karta hai."),
    "ram": ("RAM computer ki chhoti, tez yaad hai — jo app khula hai wo "
            "RAM mein rehta hai. Band karte hi RAM khaali. Zyada RAM "
            "matlab zyada apps ek saath bina atke.",
            "8GB RAM mein Chrome ke 20 tab + VS Code chal jayega. "
            "16GB aur smooth."),
    "gpu": ("GPU graphics ka dimaag hai — game, video, 3D aur AI training "
            "mein hazaaron chhoti calculation ek saath karta hai.",
            "NVIDIA RTX GPU hai. ML model train karna GPU par CPU se "
            "kai guna tez hota hai."),
    "ssd": ("SSD tez storage hai jisme Windows, apps aur files rehti hain. "
            "Purani HDD se 5-10 guna tez — laptop seconds mein khulta hai.",
            "512GB SSD aaj kal standard hai. NVMe SSD sabse tez hoti hai."),
    "hdd": ("HDD purani ghumne wali disk wali storage hai — sasti aur badi, "
            "lekin SSD se slow. Badi files rakhne ke kaam aati hai.",
            "1TB HDD mein movies/photos rakho, Windows SSD par rakho."),
    "motherboard": ("Motherboard computer ki main plate hai jisse CPU, RAM, "
                    "SSD sab judte hain — sabko jodne wala board.",
                    "Shareer mein reedh ki haddi jaise, sab usi se juda hai."),
    "keyboard": ("Keyboard se hum computer ko likh kar nirdesh dete hain. "
                 "Mechanical keyboard mein har key ke neeche switch hota hai, "
                 "typing ka maza alag.",
                 "Coder ke liye achha keyboard aadha kaam asaan kar deta hai."),
    "mouse": ("Mouse screen par pointer ghumata hai — click, drag, scroll. "
              "Gaming mouse zyada tez aur sahi hota hai.",
              "Trackpad bhi wahi kaam karta hai, mouse zyada aaramdayak hai."),
    "monitor": ("Monitor computer ki screen hai. Zyada Hz matlab smooth "
                "motion, zyada resolution matlab saaf tasveer.",
                "24 inch Full HD monitor coding ke liye badhiya hai."),
    "wifi": ("WiFi bina taar ke internet hai — router radio waves se data "
             "bhejta hai. 5GHz tez lekin kam door, 2.4GHz door tak lekin slow.",
             "Router ke paas baitho toh speed zyada milti hai."),
    "bluetooth": ("Bluetooth paas ki cheezon ko bina taar jodta hai — "
                  "earbuds, mouse, speaker. Kam battery khata hai, range chhoti.",
                  "Earbuds phone se bluetooth se judte hain."),
    "battery": ("Battery bijli store karti hai. mAh zyada matlab zyada der "
                "chalegi. 20-80% ke beech charge rakhne se battery lambi chalti hai.",
                "5000mAh phone battery aaj kal aam hai."),
    "processor": ("Processor CPU ko hi kehte hain — computer ka dimaag jo "
                  "saare nirdesh chalata hai.",
                  "Snapdragon phone ka processor hai, Intel laptop ka."),
    "memory": ("Memory data rakhne ki jagah hai — RAM chhoti tez yaad, "
               "storage (SSD) badi permanent yaad.",
               "RAM almari ke upar ki mez, SSD band almari samjho."),
    "storage": ("Storage files ko permanent rakhta hai — SSD tez, HDD sasti "
                "badi. GB/TB mein naapi jati hai.",
                "Photo, video, code sab storage mein rehte hain."),
    "windows": ("Windows Microsoft ka operating system hai — duniya ke "
                "zyadatar laptop isi par chalte hain. Tumhara puppy bhi "
                "Windows par hi rehta hai bhai.",
                "Windows 11 aaj ka latest hai."),
    "linux": ("Linux free aur open-source operating system hai — server, "
              "Android aur developers ki pasand. Terminal iski taakat hai.",
              "Ubuntu Linux ka sabse mashhoor roop hai."),
    "android": ("Android Google ka mobile operating system hai — duniya ke "
                "sabse zyada phone isi par chalte hain, Linux par bana hai.",
                "Samsung, Xiaomi, OnePlus sab Android phone hain."),
    "laptop": ("Laptop le jaane wala computer hai — screen, keyboard, "
               "battery sab ek mein. Coder ke liye RAM aur SSD sabse "
               "zaroori hain.",
               "Tumhara kaam ka saathi, aur mera ghar bhi yahi hai."),
    "mobile": ("Mobile phone jeb wala computer hai — call, camera, internet, "
               "apps sab ek mein. Usme bhi CPU, RAM, storage hota hai.",
               "Aaj ka phone 20 saal purane computer se tez hai."),
    "camera": ("Camera roshni ko photo mein badalta hai — sensor jitna bada, "
               "photo utni achhi, khaaskar andhere mein. Megapixel hi sab nahi.",
               "Phone camera mein AI bhi photo sudharta hai."),
    "binary": ("Binary computer ki bhasha hai — sirf 0 aur 1. Har photo, "
               "gaana, code andar se 0-1 ki kataar hai.",
               "5 ko binary mein 101 likhte hain."),
    "byte": ("Byte data ki ikai hai — 8 bit = 1 byte. 1024 byte = 1 KB, "
             "1024 KB = 1 MB, 1024 MB = 1 GB.",
             "Ek English akshar lagbhag 1 byte ka hota hai."),
    "server": ("Server woh computer hai jo dusron ko service deta hai — "
               "website, app ka data yahi rakhta hai, 24 ghante chalta hai.",
               "Instagram ke photo server par hain, tumhare phone par nahi."),
    "browser": ("Browser website kholne wala app hai — Chrome, Edge, "
                "Firefox. Ye HTML/CSS/JavaScript ko padh kar page banata hai.",
                "Tum abhi browser mein hi mujhse baat kar rahe ho shayad."),
    "router": ("Router ghar mein internet baantta hai — WiFi yahi deta hai "
               "aur saare device ko jodta hai.",
               "Router band toh WiFi band, simple."),
    "usb": ("USB device jodne ka standard hai — pendrive, mouse, charging. "
            "USB-C naya aur tez hai, ulta-seedha dono lagta hai.",
            "Pendrive USB se hi lagti hai."),
    "chip": ("Chip chhoti si silicon plate hai jisme crores transistor hote "
             "hain — CPU, RAM sab chip hi hain.",
             "Nakhun jitni chip mein poora dimaag sama jata hai."),
    "sensor": ("Sensor aas-paas ki jaankari naapta hai — roshni, garam, "
               "harkat. Phone mein kai sensor hote hain.",
               "Phone ulta karne par screen ghoomti hai, gyroscope sensor se."),
    "google": ("Google duniya ki sabse badi tech companyon mein hai — Search, "
               "YouTube, Android, Gemini AI sab iske hain.",
               "Tum Gemini Student Ambassador bhi ho bhai, yaad hai?"),
    "youtube": ("YouTube video dekhne ka sabse bada platform hai. Probably "
                "Compiling ko yahan bhi le jaana chahiye ek din bhai.",
                "Reel ke saath long video bhi socho kabhi."),
    "instagram": ("Instagram photo/reel ka platform hai — tumhara Probably "
                  "Compiling yahi badh raha hai. Saves aur shares hi asli "
                  "taakat hain.",
                  "@probablycompiling ko 1000 follower tak le jaana hai."),
    "whatsapp": ("WhatsApp message/call ka app hai, Meta ka hai. End-to-end "
                 "encryption se chat surakshit rehti hai.",
                 "Excuse Keyboard ka idea yahi se aaya tha tumhara."),
    "coding language": ("Coding language computer se baat karne ki bhasha hai "
                        "— Java, Python, JavaScript. Har kaam ke liye alag "
                        "best hoti hai.",
                        "Backend Java, AI Python, web JavaScript."),
})

LANGUAGE_HINTS = [
    ("Python", r"Traceback|def \w+\(|import \w+|print\(|IndentationError|ModuleNotFoundError"),
    ("Java", r"public class|System\.out|NullPointerException|\.java:\d+|import java"),
    ("JavaScript", r"console\.log|ReferenceError|TypeError: .* is not a function|const \w+ =|=>"),
    ("C/C++", r"#include|segmentation fault|std::|printf\(|cout <<"),
    ("SQL", r"SELECT .+ FROM|INSERT INTO|syntax error at or near|ORA-\d+"),
    ("HTML/CSS", r"<div|<html|CSS|stylesheet"),
    ("Docker", r"docker|Dockerfile|container|daemon"),
    ("Git", r"git |merge conflict|fatal:|CONFLICT"),
]


def detect_language(text):
    for lang, pattern in LANGUAGE_HINTS:
        if re.search(pattern, text or "", re.IGNORECASE):
            return lang
    return None


def generic_error_help(text):
    """Kisi bhi error par kuch na kuch kaam ki baat."""
    low = (text or "").lower()
    checks = [
        (("undefined", "not defined", "cannot find", "no such"),
         "Jo cheez maang rahe ho wo mili hi nahi — naam ki spelling, "
         "import, ya file ka path check karo."),
        (("null", "none", "nil"),
         "Koi value khaali (null) aa gayi aur uspar kaam karne ki koshish "
         "hui. Pehle print karke dekho value aa bhi rahi hai ya nahi."),
        (("syntax", "expected", "unexpected token", "parse"),
         "Likhaai mein gadbad hai — bracket, semicolon, colon ya comma "
         "miss ho raha hai. Error wali line aur usse upar wali line dekho."),
        (("permission", "access denied", "unauthorized", "403"),
         "Permission ki problem hai — file band hai, login nahi hai, ya "
         "admin rights chahiye. Pehle ye teeno check karo."),
        (("timeout", "timed out", "connection", "network", "refused"),
         "Server/database se baat nahi ho pa rahi. Server chal raha hai? "
         "Port aur URL sahi hai? Internet hai?"),
        (("duplicate", "already exists", "unique constraint"),
         "Wahi cheez dobara daalne ki koshish hui jo pehle se hai. "
         "Pehle check karo, phir insert karo."),
        (("invalid", "not valid", "format"),
         "Value ka format galat hai — date, number ya email jaisi cheez "
         "expected format mein nahi gayi."),
        (("memory", "heap", "out of"),
         "Memory bhar gayi — aksar infinite loop ya bahut badi list. "
         "Loop ki rukne wali shart check karo."),
        (("version", "deprecated", "incompatible"),
         "Version ka jhagda hai — library ka version code se match nahi "
         "kar raha. requirements/package.json check karo."),
    ]
    for words, advice in checks:
        if any(w in low for w in words):
            return advice
    return ("Error ki sabse pehli line padho — wahi asli wajah hoti hai. "
            "Phir file aur line number par jao, us line ki har value print "
            "karke dekho. 90% bug wahi pakda jata hai.")


def explain_code(text):
    """Paste kiye code ko Hinglish mein samjhao."""
    lang = detect_language(text) or "code"
    lines = [ln for ln in text.splitlines() if ln.strip()]
    features = []
    if re.search(r"def \w+|function \w+|void \w+\(|public .* \w+\(", text):
        features.append("function/method banaya gaya hai")
    if re.search(r"class \w+", text):
        features.append("ek class hai (OOP wala kaam)")
    if re.search(r"\bfor\b|\bwhile\b", text):
        features.append("loop chal raha hai — koi kaam baar-baar ho raha hai")
    if re.search(r"\bif\b", text):
        features.append("condition check ho rahi hai (if-else wala faisla)")
    if re.search(r"print|console\.log|System\.out|cout", text):
        features.append("output print ho raha hai")
    if re.search(r"import|#include|require\(", text):
        features.append("bahar ki library use ho rahi hai")
    if re.search(r"return", text):
        features.append("function kuch wapas (return) de raha hai")
    what = ", ".join(features) if features else "kuch statements hain"
    return (f"Ye {lang} code lag raha hai, kul {len(lines)} lines. "
            f"Isme {what}.\n"
            "Samajhne ka tareeka: upar se neeche ek-ek line padho, har "
            "variable ki value kagaz par likho. Jahan atko, wahi line "
            "mujhe bhejo — main wahi samjha dunga.")


def safe_math(text):
    """'25*4+10 kitna' jaise sawal ka jawab."""
    match = re.search(r"(\d[\d\s\.\+\-\*/\(\)%]*\d|\d+)", text or "")
    if not match:
        return None
    expr = match.group(1).strip()
    if not any(op in expr for op in "+-*/%") or len(expr) > 60:
        return None
    if not re.fullmatch(r"[\d\s\.\+\-\*/\(\)%]+", expr):
        return None
    try:
        import ast
        tree = ast.parse(expr, mode="eval")

        def ev(node):
            if isinstance(node, ast.Expression):
                return ev(node.body)
            if isinstance(node, ast.Constant) and isinstance(
                    node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp):
                left, right = ev(node.left), ev(node.right)
                ops = {ast.Add: left + right, ast.Sub: left - right,
                       ast.Mult: left * right,
                       ast.Div: left / right if right else None,
                       ast.Mod: left % right if right else None}
                return ops[type(node.op)]
            if isinstance(node, ast.UnaryOp) and isinstance(
                    node.op, ast.USub):
                return -ev(node.operand)
            raise ValueError

        result = ev(tree)
        if result is None:
            return "Zero se divide? Bhai, maths bhi mana karta hai. 😄"
        shown = int(result) if float(result).is_integer() else round(result, 4)
        return f"{expr} = {shown} 🧮 Aur kuch calculate karun?"
    except Exception:
        return None


def puppy_reply(text, name="Puppy", level=1, context=None):
    """Puppy ka advanced Hinglish dimaag — har sawal ka kuch jawab."""
    t = (text or "").lower().strip()
    if not t:
        return "Kuch bolo bhai, main sun raha hoon. 🐶"
    context = context if context is not None else {}

    # Galat baat par pyaar se toko
    if any(w in t for w in ABUSE_WORDS):
        return ("Bhai, ye achhi baat nahi hai. 🐶 Gaali se code nahi "
                "chalta, aur main tumhara dost hoon. Thanda paani piyo, "
                "phir pyaar se baat karte hain. Kya help chahiye bolo?")
    if any(w in t for w in WRONG_REQUESTS):
        return ("Bhai, ye achhi baat nahi hai — isme main help nahi kar "
                "sakta. 🐶 Lekin sahi tareeke se seekhne mein poori help "
                "karunga. Topic batao, samjhata hoon!")

    # Follow-up sawal
    if any(w in t for w in ("example do", "example batao", "udaharan",
                            "aur batao", "aur samjhao", "detail mein")):
        topic = context.get("topic")
        if topic in CONCEPTS:
            return f"Example suno bhai:\n{CONCEPTS[topic][1]}"
        return ("Pehle topic batao bhai — DSA, API, Git, kuch bhi. "
                "Phir example ke saath samjhaunga.")

    # Error paste kiya?
    explained = explain_error(text)
    if explained and (len(text) > 25 or "error" in t or "exception" in t
                      or "fault" in t):
        lang = detect_language(text)
        context["topic"] = "error"
        head = f"🕵️ {explained[0]}"
        if lang and lang not in head:
            head += f" ({lang})"
        return f"{head}\n{explained[1]}"

    # Code paste kiya?
    if len(text.splitlines()) >= 3 and re.search(
            r"[;{}()=]|def |class |import ", text):
        return explain_code(text)

    # Maths
    math_reply = safe_math(text)
    if math_reply and any(w in t for w in
                          ("kitna", "calculate", "solve", "=", "jod",
                           "ghata", "guna", "bhaag")):
        return math_reply

    # Date / time
    if any(w in t for w in ("time kya", "kitne baje", "samay")):
        return (f"Abhi {datetime.datetime.now().strftime('%I:%M %p')} "
                "baje hain bhai. ⏰ Paani piya?")
    if any(w in t for w in ("date kya", "aaj kya hai", "kaunsa din")):
        return (f"Aaj {datetime.date.today().strftime('%d %B %Y, %A')} hai. "
                "DSA aur commit ka plan hai na?")

    if re.search(r"\bai\b", t):
        context["topic"] = "artificial intelligence"
        return CONCEPTS["artificial intelligence"][0] + \
            "\n\nExample chahiye toh 'example do' bolo."
    # Concepts — sabse lamba match pehle (java vs python > java)
    for topic in sorted(CONCEPTS, key=len, reverse=True):
        if topic in t:
            context["topic"] = topic
            explain, _example = CONCEPTS[topic]
            return f"{explain}\n\nExample chahiye toh 'example do' bolo."

    if any(w in t for w in ("joke", "hasao", "funny")):
        return random.choice(JOKES)
    if any(w in t for w in ("roast", "beizzati")):
        return random.choice(ROAST_LINES)
    if any(w in t for w in ("motivate", "sad", "udaas", "thak", "haar",
                            "give up", "demotivat", "bore", "tension",
                            "stress", "pareshan")):
        return random.choice(MOTIVATION_LINES)
    if "dsa" in t or "question" in t:
        topic, q, hint = daily_pick(DSA_BANK)
        context["topic"] = "dsa"
        return f"🧠 Aaj ka DSA ({topic}): {q}\nHint: {hint}"
    if "reel" in t or "content" in t or "idea" in t:
        return f"🎬 Reel idea: {daily_pick(REEL_IDEAS)}"
    if any(w in t for w in ("bug", "error", "code nahi chal",
                            "nahi chal raha", "compile", "fix")):
        return ("Bug hai? Poora error yahin paste kar do ya copy kar do — "
                "main Error Detective banke Hinglish mein samjha dunga. 🕵️")
    if any(w in t for w in ("paani", "water", "pyaas")):
        return "Paani piyo bhai! 💧 Ek glass abhi, main dekh raha hoon."
    if any(w in t for w in ("focus", "padhai", "study", "pomodoro",
                            "dhyaan")):
        return ("Focus mode lagao — right-click menu se 25 minute. "
                "Main guard karunga, YouTube khula toh ghoorunga. 👀")
    if any(w in t for w in ("todo", "kaam", "task")):
        return ("Todo menu se add karo, main ek-ek karke yaad dilaunga. "
                "Kaam pura hone par mujhe khana milega. 🍪")
    if any(w in t for w in ("commit", "github", "streak")):
        return ("Commit karna achhi aadat hai bhai. Chhota sa commit "
                "roz karo, streak banti rahegi. 🟩")
    if any(w in t for w in ("treat", "khana", "bhookh", "feed")):
        return "Treat chahiye! 🍪 Mujhe double-click karo, pet bhar jayega."
    if any(w in t for w in ("naam", "name", "kaun ho", "tum kaun")):
        return (f"Main {name} hoon, Level {level} ka desktop puppy. 🐶 "
                "Tumhara dost, guard, error detective aur roast partner.")
    if any(w in t for w in ("thank", "shukriya", "dhanyavaad")):
        return "Arre bhai, doston mein thank you nahi hota. Ek treat chalegi bas. 🍪"
    if any(w in t for w in ("love", "cute", "best", "pyaar", "acha hai",
                            "achha hai", "badhi")):
        return "Hehe, tum bhi best ho bhai. ❤️ Ab ek habit complete karke dikhao!"
    if any(w in t for w in ("bye", "alvida", "so raha", "good night",
                            "sona hai")):
        return "Bye bhai! Paani peeke sona. Kal phir milenge. 🌙"
    if any(w in t for w in ("hi", "hello", "hey", "namaste", "kaise ho",
                            "kaisa hai", "sup", "hii")):
        return random.choice([
            f"Hi bhai! Main {name}, full energy mein hoon. Joke, DSA, "
            "reel idea — ya koi error paste kar do! 🐶",
            "Hello hello! Aaj ka plan kya hai — code, reel, ya dono? 🚀",
            "Namaste bhai! Paani piya? Pehle ye batao. 💧",
        ])
    if any(w in t for w in ("kya", "kaise", "kyun", "kyu", "how", "what",
                            "why", "kab", "kahan", "kaun")):
        return ("Bhai, ye meri capability ke bahar hai. 🐶 Main tech "
                "dost hoon — computer, coding, DSA, Java, Python, "
                "hardware (CPU, RAM), placement, error samjhana, ye sab "
                "mujhse poochho, pakka jawab dunga. Tech ke bahar ke "
                "sawal ke liye LLM key set kar do, phir main sab "
                "bataunga.")
    return random.choice([
        "Samajh gaya bhai. Waise main inme expert hoon: joke, roast, "
        "DSA, reel idea, error samjhana, concepts. Kuch try karo? 🐶",
        "Interesting baat hai. Tab tak ek glass paani piyo, aur batao "
        "aaj DSA/commit ka kya plan hai? 💧",
        "Hmm! Ye sunke khushi hui. Kuch seekhna hai toh topic batao — "
        "binary search, API, Git, kuch bhi.",
    ])




DEFAULT_HABITS = [
    {"id": "water", "emoji": "💧", "title": "Paani piyo, bhai!",
     "message": "Ek glass paani piyo. Main bhi pyaasa ho gaya tumhe dekh ke. 🐶",
     "interval_min": 45, "first_min": 45},
    {"id": "eyes", "emoji": "👀", "title": "Aankhein rest karo!",
     "message": "20-20-20 rule: 20 second ke liye door dekho. Screen ko thoda chhodo.",
     "interval_min": 20, "first_min": 20},
    {"id": "posture", "emoji": "🪑", "title": "Seedha baitho!",
     "message": "Jhuk ke code karne se bug fix nahi hota. Back straight, shoulders relax.",
     "interval_min": 30, "first_min": 32},
    {"id": "stretch", "emoji": "🙆", "title": "Utho, stretch karo!",
     "message": "Bahut der se laptop par ho. 1 minute uth ke chal ke aao, main yahin wait karta hoon.",
     "interval_min": 60, "first_min": 60},
    {"id": "breath", "emoji": "🌿", "title": "Deep breath lo",
     "message": "3 gehri saansein lo... ab fresh mind se wapas kaam par.",
     "interval_min": 90, "first_min": 75},
]

PET_LINES = [
    "Hehe, gudgudi ho rahi hai! 🐾",
    "Tum best ho, bhai! ❤️",
    "Aur pet karo, aur! 🐶",
    "Main tumhara coding partner hoon. Bug aaye toh mujhe batao.",
    "Probably Compiling... definitely cute. 😎",
    "Code compile ho ya na ho, tum hero ho. ⭐",
]
FEED_LINES = [
    "Yum yum! Thank you bhai! 🍪",
    "Best treat ever! Ab main full energy mein hoon! ⚡",
    "Nom nom nom... aur milega? 🥺",
]
PRAISE_LINES = [
    "Shabash bhai! Habit complete! ⭐",
    "Dekha, kitna easy tha? Proud of you! 🐶",
    "Ek aur habit done. Streak ban raha hai! 🔥",
]
CHATTER_LINES = [
    "Bhai, aaj Probably Compiling ki reel ka kya plan hai? 🎬",
    "Ek commit kar do, GitHub graph hara-bhara lagega. 🟩",
    "DSA ka ek question ho jaye? Main moral support dunga. 💪",
    "Chai break? Main toh paani peeta hoon, tum chai piyo. ☕",
    "Yaad hai na, tum AI Engineer banne wale ho. Lage raho! 🚀",
    "Bug nahi mil raha? 5 minute walk karke aao, khud dikh jayega.",
]

# achievement id -> (label, check function data par)
ACHIEVEMENTS = [
    ("first_treat", "🍪 Pehla Treat", lambda d: d["treats_fed"] >= 1),
    ("treat_10", "🍪🍪 Treat Master (10)", lambda d: d["treats_fed"] >= 10),
    ("habit_1", "⭐ Pehli Habit", lambda d: d["habits_done"] >= 1),
    ("habit_10", "🔥 Habit Hero (10)", lambda d: d["habits_done"] >= 10),
    ("habit_50", "👑 Habit Legend (50)", lambda d: d["habits_done"] >= 50),
    ("water_8", "💧 Hydration Hero (8 glass)", lambda d: d["water_today"] >= 8),
    ("focus_1", "🎯 Pehla Focus Session", lambda d: d["focus_done"] >= 1),
    ("game_15", "🎮 Treat Catcher (15 score)", lambda d: d["game_best"] >= 15),
    ("level_5", "🚀 Level 5 Puppy", lambda d: level_of(d["xp"]) >= 5),
    ("streak_3", "📅 3 Din ki Streak", lambda d: d["streak"] >= 3),
]



def level_of(xp):
    return 1 + xp // 100


def today_str():
    return datetime.date.today().isoformat()


def load_data():
    data = {
        "name": "Puppy",
        "treats_fed": 0, "habits_done": 0, "habits_today": 0,
        "water_today": 0, "focus_done": 0, "game_best": 0,
        "xp": 0, "happiness": 70, "hunger": 30,
        "streak": 1, "date": today_str(),
        "achievements": [], "custom_habits": [],
        "size": "m", "voice": False, "sound": True, "chatter": True,
        "costume": "none", "festival": "none",
        "birthday": "", "birthday_celebrated": "",
        "todos": [], "error_detective": True,
        "github_user": "navin-oss", "git_repo_path": "",
        "commit_today_date": "",
        "commit_reminded_date": "", "last_daily_card": "",
        "last_night_checkin": "",
        "chat_xp_date": "", "chat_xp_today": 0,
        "habit_intervals": {}, "snooze_min": 5,
        "last_saved": time.time(),
    }
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data.update(json.load(f))
        elapsed_min = (time.time() - data.get("last_saved", time.time())) / 60
        data["hunger"] = min(100, data["hunger"] + int(elapsed_min // 10))
    except (OSError, ValueError):
        pass
    # Naya din? Streak aur aaj ke counters sambhalo
    if data["date"] != today_str():
        try:
            last = datetime.date.fromisoformat(data["date"])
            gap = (datetime.date.today() - last).days
        except ValueError:
            gap = 99
        data["streak"] = data["streak"] + 1 if gap == 1 else 1
        data["date"] = today_str()
        data["habits_today"] = 0
        data["water_today"] = 0
    if data["size"] not in SIZES:
        data["size"] = "m"
    return data


def save_data(data):
    data["last_saved"] = time.time()
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def idle_seconds():
    """Windows par user kitni der se inactive hai (seconds). Warna 0."""
    if not IS_WINDOWS:
        return 0
    try:
        import ctypes

        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(info)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
            millis = ctypes.windll.kernel32.GetTickCount() - info.dwTime
            return max(0, millis // 1000)
    except Exception:
        pass
    return 0



LLM_LAST_ERROR = ""


def llm_reply(text, name="Puppy"):
    """Agar user ne GROQ_API_KEY / GEMINI_API_KEY / OPENAI_API_KEY set kiya ho toh
    asli LLM se jawab, warna None (offline dimaag chalega)."""
    import os
    prompt = (
        f"Tum {name} ho, Navin ke desktop puppy dost. Hinglish mein, "
        "dost jaise, chhota aur kaam ka jawab do. Galat/gaali wali baat "
        "par pyaar se bolo ki ye achhi baat nahi hai.\n"
        f"Navin: {text}")
    try:
        groq_key = os.environ.get("GROQ_API_KEY")
        if groq_key:
            for model in ("llama-3.3-70b-versatile",
                          "llama-3.1-8b-instant",
                          "openai/gpt-oss-120b"):
                try:
                    body = json.dumps({
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 400}).encode()
                    req = urllib.request.Request(
                        "https://api.groq.com/openai/v1/chat/completions",
                        data=body,
                        headers={"Content-Type": "application/json",
                                 "Authorization": f"Bearer {groq_key}",
                                 "User-Agent": "Mozilla/5.0 PuppyHabitPet"})
                    with urllib.request.urlopen(req, timeout=25) as resp:
                        data = json.load(resp)
                    return data["choices"][0]["message"]["content"]
                except Exception as exc:
                    globals()["LLM_LAST_ERROR"] = f"{model}: {exc}"
                    continue
            return None
        gemini_key = os.environ.get("GEMINI_API_KEY")
        if gemini_key:
            url = ("https://generativelanguage.googleapis.com/v1beta/"
                   "models/gemini-2.0-flash:generateContent?key="
                   + gemini_key)
            body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}
                              ).encode()
            req = urllib.request.Request(
                url, data=body,
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            return data["candidates"][0]["content"]["parts"][0]["text"]
        openai_key = os.environ.get("OPENAI_API_KEY")
        if openai_key:
            body = json.dumps({
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 300}).encode()
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions", data=body,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {openai_key}"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            return data["choices"][0]["message"]["content"]
    except Exception as exc:
        globals()["LLM_LAST_ERROR"] = str(exc)
        return None
    return None



def parse_interval(text):
    """'30s', '5m', '2h', '90' -> seconds. User jo chahe wahi."""
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*([smh]?)\s*",
                         (text or "").lower())
    if not match:
        return None
    value = float(match.group(1))
    unit = match.group(2) or "m"
    seconds = value * {"s": 1, "m": 60, "h": 3600}[unit]
    return max(20, int(seconds))


def format_interval(seconds):
    if seconds < 60:
        return f"{seconds} second"
    if seconds % 3600 == 0:
        return f"{seconds // 3600} ghante"
    if seconds % 60 == 0:
        return f"{seconds // 60} minute"
    return f"{seconds // 60} minute {seconds % 60} second"


# Mind-blowing concepts bank: (title, category, samjhaav, example)
CONCEPT_BANK = [
    ('Binary Search', 'DSA', 'Sorted array mein beech dekh kar aadha kaat do. 10 lakh items mein sirf 20 steps — O(log n).', 'Phone book mein naam dhoondhna bhi yahi hai.'),
    ('Two Pointers', 'DSA', 'Do ungliyaan dono sire se chalao, beech mein milo. Pair sum O(n) mein.', 'Sorted array mein do number jinka jod target ho.'),
    ('Sliding Window', 'DSA', 'Ek khidki array par sarakti hai, andar ka hisaab update hota rehta hai. Subarray problems ka raja.', '7 din ki sabse zyada baarish wala hafta.'),
    ('Prefix Sum', 'DSA', 'Pehle se jod kar rakho, phir kisi bhi hisse ka sum ek ghataav mein.', 'Bijli bill: mahine ka kharcha cumulative meter se.'),
    ('Kadane Algorithm', 'DSA', 'Maximum subarray sum ek hi pass mein — negative hua toh nayi shuruaat.', 'Share bazaar mein sabse achha munafa wala daur.'),
    ('Dutch National Flag', 'DSA', 'Teen rangon ko ek pass mein alag karo — 0,1,2 sort O(n) mein.', 'Laal, safed, neeli gendein teen dheron mein.'),
    ('Moore Voting', 'DSA', 'Majority element bina count rakhe — vote katauti se jeetne wala bachta hai.', 'Election mein aadhe se zyada vote wala neta.'),
    ('Floyd Cycle Detection', 'DSA', 'Kachhua aur khargosh linked list mein daudao, cycle hai toh milenge.', 'Gol ghumti gali mein tez dost peeche se aa milega.'),
    ('Reverse Linked List', 'DSA', 'Teen pointer — prev, curr, next — list ulti ho jati hai O(n) mein.', 'Train ke dabbon ka order ulta karna.'),
    ('Fast & Slow Pointer', 'DSA', 'Ek tez, ek dheere — beech wala node bina length jaane mil jata hai.', 'Race mein tez wala do guna, jab wo khatm kare dheere wala beech mein.'),
    ('Stack — Bracket Matching', 'DSA', 'Khula bracket push, band aaye toh pop. Galat order turant pakda jata hai.', 'Code editor laal nishan yahi se lagata hai.'),
    ('Monotonic Stack', 'DSA', 'Stack hamesha badhta ya ghatta rakho — next greater element O(n) mein.', 'Har building ke liye usse unchi agli building.'),
    ('Queue — BFS', 'DSA', 'Level by level phailna. Sabse chhota raasta bina weight ke graph mein.', 'Pani mein lehar har disha mein barabar phailti hai.'),
    ('Deque', 'DSA', 'Dono sire se daalo-nikalo. Sliding window maximum ka hathiyaar.', 'Dono darwaze wali bus.'),
    ('HashMap', 'DSA', 'Key se seedha value, average O(1). Two Sum isi se tez hota hai.', 'Dictionary mein shabd se matlab turant.'),
    ('HashSet', 'DSA', 'Duplicate pakadne ka sabse tez tareeka — hai ya nahi, O(1).', 'Party mein bina bulaye mehmaan pakadna.'),
    ('Heap / Priority Queue', 'DSA', 'Sabse chhota ya bada hamesha upar. Top-K problems ka dost.', 'Hospital emergency — sabse gambhir pehle.'),
    ('Trie', 'DSA', 'Shabdon ka ped — prefix search bijli ki tez. Autocomplete yahi hai.', 'Google search ke sujhaav trie se aate hain.'),
    ('Binary Tree Traversal', 'DSA', 'Inorder, preorder, postorder — ped ko padhne ke teen tareeke.', 'Family tree ko alag-alag order mein bulana.'),
    ('BST', 'DSA', 'Left chhota, right bada — search O(log n), inorder matlab sorted.', 'Almari mein number ke hisaab se filein.'),
    ('AVL / Balanced Tree', 'DSA', 'Ped khud santulan rakhta hai taaki search kabhi slow na ho.', 'Ek taraf jhuka ped gir jata hai, santulan zaroori.'),
    ('Heap Sort', 'DSA', 'Heap bana kar ek-ek bada nikalo — O(n log n), extra jagah nahi.', 'Sabse bada aam baar-baar chunna.'),
    ('Merge Sort', 'DSA', 'Todo, sort karo, jodo. Hamesha O(n log n), stable bhi.', 'Taash ke patte do dheron mein baant kar jodna.'),
    ('Quick Sort', 'DSA', 'Pivot chuno, chhote-bade alag karo, dohrao. Average sabse tez.', 'Ek vidyarthi se chhote left, bade right khade karo.'),
    ('Counting Sort', 'DSA', 'Range chhoti ho toh gin kar sort karo — O(n), comparison hi nahi.', 'Exam ke marks 0-100 gin kar list banao.'),
    ('Radix Sort', 'DSA', 'Ank-dar-ank sort karo, lakhon number bhi tez.', 'Pin code ke ankon se chitthiyan baantna.'),
    ('Recursion', 'DSA', 'Function khud ko chhoti problem ke saath bulata hai. Base case jaan hai.', 'Russian gudiya ke andar gudiya.'),
    ('Backtracking', 'DSA', 'Raasta try karo, band gali toh peeche hato. Sudoku, N-Queens yahi hai.', 'Bhool-bhulaiya mein nishan laga kar chalna.'),
    ('Dynamic Programming', 'DSA', 'Chhoti problems ke jawab yaad rakho, dobara mat ginno.', 'Fibonacci DP se 40 steps, bina DP crores.'),
    ('Memoization', 'DSA', 'Recursion + yaadash — ek baar ginna, hamesha yaad.', 'Ek baar raasta yaad, phir kabhi bhatakna nahi.'),
    ('Knapsack', 'DSA', 'Bag mein seemit jagah, zyada se zyada keemat — DP ka classic.', 'Yatra bag mein zaroori samaan chunna.'),
    ('LCS', 'DSA', 'Do shabdon ki sabse lambi common kataar — diff tool yahi hai.', 'Do draft mein kya badla, LCS batata hai.'),
    ('Edit Distance', 'DSA', 'Ek shabd ko dusra banane ke kam se kam badlav.', "Spell checker 'teh' ko 'the' yahi se sujhata hai."),
    ('Graph — DFS', 'DSA', 'Gehraai mein ghuso, phir peeche hato. Cycle aur component pakdo.', 'Gufa ki har gali ek-ek karke dekhna.'),
    ('Dijkstra', 'DSA', 'Sabse sasta raasta, heap ke saath. Maps ka dil.', 'Sheher se sheher sabse kam petrol wala raasta.'),
    ('Bellman-Ford', 'DSA', 'Negative weight bhi chalega, dheere lekin pakka.', 'Jahan kuch raaston par paisa milta bhi hai.'),
    ('Floyd-Warshall', 'DSA', 'Har jodi ke beech sabse chhota raasta, ek saath.', 'Saare shehron ke beech ki doori ki table.'),
    ('Topological Sort', 'DSA', 'Kaam ka sahi order — pehle ye, phir woh. DAG par chalta hai.', 'Pehle moje, phir joote. Ulta nahi chalega.'),
    ('Union-Find', 'DSA', 'Doston ke group jodo aur poochho — ek hi group mein hain kya?', 'Social network mein connection check.'),
    ('Kruskal MST', 'DSA', 'Sabse sasti taaron se saare sheher jodo, cycle mat banao.', 'Gaon-gaon bijli ki line sabse kam kharche mein.'),
    ('Prim MST', 'DSA', 'Ek sheher se shuru, sabse sasta padosi jodte jao.', 'Ped ki tehniyaan phailti hain.'),
    ('Bit Manipulation', 'DSA', '0-1 ke khel se tez hisaab — XOR se duplicate gayab.', 'Light switch on-off se ganit.'),
    ('XOR Trick', 'DSA', 'a XOR a = 0. Ek akela number bheed mein turant milta hai.', 'Jode gayab, akela bacha.'),
    ('Power of Two Check', 'DSA', 'n & (n-1) == 0 matlab power of two. Ek line ka jaadu.', '16, 32, 64 — sab par kaam karega.'),
    ('Segment Tree', 'DSA', 'Range query aur update dono O(log n).', 'Scoreboard par kisi bhi hisse ka total turant.'),
    ('Fenwick Tree', 'DSA', 'Prefix sum update ke saath, segment tree se halka.', 'Roz ke kharche ka chalta total.'),
    ('KMP Pattern Matching', 'DSA', 'Pattern mein khud ki jaankari se peeche hatna band — O(n) search.', 'Ctrl+F ka tez raaz.'),
    ('Rabin-Karp', 'DSA', 'Hash se pattern dhoondho, plagiarism checker yahi hai.', 'Copy-paste pakadne wala teacher.'),
    ('Greedy Algorithm', 'DSA', 'Har step par sabse achha faisla — kabhi-kabhi poora jawab sahi.', 'Sikke se khulle paise kam se kam sikkon mein.'),
    ('Activity Selection', 'DSA', 'Jo kaam pehle khatm, use pehle chuno — zyada se zyada kaam.', 'Ek hall mein zyada se zyada meeting.'),
    ('Huffman Coding', 'DSA', 'Zyada use hone wale akshar ko chhota code — file chhoti.', 'ZIP file ka ek raaz.'),
    ('Divide & Conquer', 'DSA', 'Badi problem todo, chhoti jeeto, jodo. Merge sort yahi hai.', 'Badi roti tukdon mein khana.'),
    ('Meet in the Middle', 'DSA', 'Aadha-aadha gin kar jodo — 2^n ko 2^(n/2) kar do.', 'Do dost aadha-aadha kaam karke milte hain.'),
    ('Reservoir Sampling', 'DSA', 'Behti nadi se barabar chance wala namuna, bina poora rakhe.', 'Live stream se random comment chunna.'),
    ('Bloom Filter', 'DSA', "'Pakka nahi hai' ya 'shayad hai' — bahut kam jagah mein.", 'Username liya gaya hai ya nahi, pehli jaanch.'),
    ('LRU Cache', 'DSA', 'Jo sabse purana use hua, use bahar karo. HashMap + linked list.', 'Mez par wahi kitaabein jo roz padhte ho.'),
    ('Consistent Hashing', 'DSA', 'Server badle toh bhi zyada data na hile.', 'Gol mez par kursi badalna.'),
    ('Big-O Notation', 'DSA', 'Input badhne par samay kitna badhega — algorithm ki report card.', 'O(n) seedhi line, O(n²) pahad.'),
    ('Amortized Analysis', 'DSA', 'Kabhi-kabhi mehenga, average mein sasta — ArrayList doubling.', 'Ek baar badi almari, phir saalon aaram.'),
    ('Tail Recursion', 'DSA', 'Aakhri kaam recursion ho toh stack bacha sakte ho.', 'Seedhi ke aakhri kadam par bojh nahi.'),
    ('Graph Coloring', 'DSA', 'Padosi ka rang alag — map, timetable, register allocation.', 'Exam timetable mein takraav rokna.'),
    ('How Internet Works', 'Tech', 'DNS naam ko address banata hai, packets safar karte hain, browser page banata hai.', 'Website khulna ek second ka safar hai.'),
    ('HTTP vs HTTPS', 'Tech', 'HTTPS mein data band lifafe mein jata hai, HTTP khule postcard jaisa.', 'Bank site par taala ka nishan dekho.'),
    ('DNS', 'Tech', 'Internet ki phone book — naam se number (IP) milta hai.', 'navinai.xyz ka address DNS dhoondhta hai.'),
    ('IP Address', 'Tech', 'Har device ka pata, jaise ghar ka number. IPv4 aur IPv6 do roop.', '192.168.1.1 tumhare router ka pata.'),
    ('TCP vs UDP', 'Tech', 'TCP pakka pahunchata hai, UDP tez lekin guarantee nahi.', 'Video call UDP, bank transfer TCP.'),
    ('REST API', 'Tech', 'GET, POST, PUT, DELETE se server se baat — waiter wala model.', 'Weather app API se mausam maangti hai.'),
    ('JSON', 'Tech', 'Data bhejne ka halka format — key-value jodiyan.', '{name: Navin, level: 5} bas itna sa.'),
    ('Database Index', 'Tech', 'Kitaab ke peeche wala index — search scan se sau guna tez.', 'Bina index poori kitaab palatna padta hai.'),
    ('ACID', 'Tech', 'Bank jaise kaam ke chaar niyam — aadha kaam kabhi save nahi.', 'Paisa kata toh jama bhi hoga, beech mein nahi atkega.'),
    ('SQL JOIN', 'Tech', 'Do tables ko common column se jodna.', 'Student aur marks jod kar topper nikalo.'),
    ('NoSQL', 'Tech', 'Table nahi, document — badalte data ke liye lachila.', 'MongoDB mein JSON jaise document.'),
    ('Caching', 'Tech', 'Baar-baar maangi cheez paas rakho — tez jawab, kam bojh.', 'Chai ki ketli mez par, kitchen door hai.'),
    ('CDN', 'Tech', 'Website ki copy duniya bhar mein — paas wale server se tez load.', 'Video paas ke sheher se aata hai.'),
    ('Load Balancer', 'Tech', 'Bheed ko kai serveron mein baanto — koi ek na doobe.', 'Bank mein kai counter, line baant di.'),
    ('Microservices', 'Tech', 'Ek badi app ke chhote-chhote hisse, har ek alag chale.', 'Restaurant mein alag-alag counter.'),
    ('Monolith', 'Tech', 'Sab kuch ek hi app mein — shuruaat ke liye simple aur sahi.', 'Chhoti dukaan ek hi kamre mein.'),
    ('Docker', 'Tech', 'App ko samaan samet dabbe mein band karo — har jagah waisa hi chalega.', 'Tiffin har jagah garam khana deta hai.'),
    ('Kubernetes', 'Tech', 'Hazaaron dabbon (container) ka manager — khud sambhalta hai.', 'Bheed mein traffic police.'),
    ('CI/CD', 'Tech', 'Code push, test khud, deploy khud — pipeline automatic.', 'Factory ki assembly line.'),
    ('Git Branch', 'Tech', 'Alag line par kaam karo, main ko bina bigade, phir merge.', 'Draft copy par likho, final mein jodo.'),
    ('Git Merge Conflict', 'Tech', 'Do logon ne ek hi line badli — Git poochhta hai kaunsi rakhoon.', 'Do dost ek hi page par alag likh dein.'),
    ('OOP — Encapsulation', 'Tech', 'Data ko dabbe mein band rakho, bahar se sirf button dabao.', 'ATM se paisa nikalo, andar ki machine nahi chhedo.'),
    ('OOP — Polymorphism', 'Tech', 'Ek naam, kai roop — start() car ka alag, bike ka alag.', 'Ek button, har machine ka apna kaam.'),
    ('OOP — Inheritance', 'Tech', 'Bachcha parent ki khoobiyan leta hai, apni jodta hai.', 'ElectricCar, Car se bani.'),
    ('OOP — Abstraction', 'Tech', 'Andar ka jhanjhat chhupao, sirf kaam dikhao.', 'Car chalao, engine samajhna zaroori nahi.'),
    ('SOLID Principles', 'Tech', 'Achhe design ke paanch niyam — code badalna asaan rehta hai.', 'Ek class, ek zimmedari.'),
    ('Design Pattern — Singleton', 'Tech', 'Poori app mein ek hi object — jaise ek hi principal.', 'School mein principal ek hi hota hai.'),
    ('Design Pattern — Factory', 'Tech', 'Object banane ka kaam ek jagah — mangne par sahi cheez mile.', 'Pizza shop: naam bolo, pizza taiyaar.'),
    ('Design Pattern — Observer', 'Tech', 'Ek badle toh sunne wale sabko khabar — notification system.', 'YouTube bell dabao, video aate hi khabar.'),
    ('MVC', 'Tech', 'Model data, View dikhawa, Controller beech wala — saaf bantwara.', 'Kitchen, plate, waiter.'),
    ('Thread vs Process', 'Tech', 'Process alag ghar, thread usi ghar ke kamre — yaadash saanjhi.', 'Ek browser, kai tab thread jaise.'),
    ('Deadlock', 'Tech', 'Do kaam ek dusre ka intezaar karein, dono atke rahein.', 'Sankri gali mein do gaadiyan aamne-saamne.'),
    ('Race Condition', 'Tech', 'Do kaam ek saath ek hi cheez badlein — jawab kismat par.', 'Ek hi seat do log book kar dein.'),
    ('Mutex / Lock', 'Tech', 'Ek samay mein ek hi andar — bathroom ka kunda.', 'Taala laga hai toh intezaar karo.'),
    ('Operating System', 'Tech', 'Computer ka manager — CPU, memory, file sab baantta hai.', 'Windows, Linux, Android sab OS hain.'),
    ('Virtual Memory', 'Tech', 'RAM kam pade toh disk ko RAM jaisa dikhao — dheere lekin chale.', 'Mez bhar jaye toh farsh par kitaabein.'),
    ('CPU Cache', 'Tech', 'CPU ke paas ki chhoti tez yaad — baar-baar ka data yahin.', 'Jeb mein rakha paisa, bank door hai.'),
    ('Compiler vs Interpreter', 'Tech', 'Compiler poori kitaab ek baar anuvaad, interpreter line-by-line.', 'Java compile, Python interpret.'),
    ('Garbage Collection', 'Tech', 'Bekaar memory khud saaf — Java/Python ka safai karmchari.', 'Kamra khud saaf ho jaye toh maza hai.'),
    ('Pointer', 'Tech', 'Value nahi, value ka pata rakhta hai. C/C++ ki taakat aur khatra.', 'Ghar nahi, ghar ka address likha kagaz.'),
    ('Machine Learning', 'Tech', 'Rules nahi, examples do — computer pattern khud seekhta hai.', '1000 photo dikhao, billi pehchan lega.'),
    ('Supervised Learning', 'Tech', 'Jawab ke saath sikhao — ye billi hai, ye kutta.', 'Teacher ke saath padhai.'),
    ('Unsupervised Learning', 'Tech', 'Bina jawab ke group banao — graahakon ke samooh.', 'Bina naam ke doston ke group pehchano.'),
    ('Neural Network', 'Tech', 'Layers mein chhote units, weights adjust hote hain — training.', 'Dimaag ki nakal, maths se bani.'),
    ('Deep Learning', 'Tech', 'Bahut gehri neural network — photo, awaaz, bhasha sab seekhe.', 'Chehra pehchanna deep learning hai.'),
    ('LLM', 'Tech', 'Arabon shabdon par trained, agla shabd predict karke jawab bunta hai.', 'ChatGPT, Claude, Gemini sab LLM.'),
    ('Token', 'Tech', 'LLM text ko tukdon mein padhta hai — API ka paisa token par.', 'Pizza slices mein khayi jati hai.'),
    ('Embedding', 'Tech', 'Shabd ko numberon ki list banao — matlab paas toh number paas.', 'Raja aur rani ke number kareeb honge.'),
    ('RAG', 'Tech', 'Pehle apni kitaab se dhoondho, phir LLM se jawab likhwao.', 'Open-book exam jaisa AI.'),
    ('Prompt Engineering', 'Tech', 'Sawal achha poochho, jawab achha milega — AI se baat ki kala.', 'Saaf nirdesh, saaf kaam.'),
    ('Overfitting', 'Tech', 'Model ne ratta maar liya — exam ke naye sawal par fail.', 'Sirf purane paper ratne wala vidyarthi.'),
    ('Train-Test Split', 'Tech', 'Seekhne ka data alag, parakhne ka alag — imaandaar jaanch.', 'Practice paper aur asal exam alag.'),
    ('Confusion Matrix', 'Tech', 'Sahi-galat ki table — model kahan chookta hai saaf dikhta hai.', 'Report card ka sach.'),
    ('Precision vs Recall', 'Tech', 'Precision: jo bola sahi tha? Recall: jo tha sab pakda?', 'Spam filter dono mein santulan rakhta hai.'),
    ('Gradient Descent', 'Tech', 'Pahad se neeche utarna — galti kam karne ki disha mein kadam.', 'Andhere mein dhalaan mehsoos karke utarna.'),
    ('Backpropagation', 'Tech', 'Galti ko peeche baant kar har weight sudharo.', 'Team ki haar mein har khiladi ki galti ginna.'),
    ('CNN', 'Tech', 'Photo dekhne wali network — kinare, aakar, chehra pehchanti hai.', 'Camera ka dimaag.'),
    ('RNN / LSTM', 'Tech', 'Kram yaad rakhne wali network — bhasha aur samay ke liye.', 'Kahani sunte hue pichhli baat yaad rakhna.'),
    ('Transformer', 'Tech', 'Attention se har shabd dusre ko dekhta hai — LLM ka dil.', 'Class mein sab ek dusre ko sunte hain.'),
    ('Attention Mechanism', 'Tech', 'Kaun sa shabd kitna zaroori — model khud tay karta hai.', "'Bank' nadi kinara ya paisa, sandarbh batayega."),
    ('Blockchain', 'Tech', 'Register ki copy sabke paas — badalna mushkil, bharosa asaan.', 'Mohalle ki saanjhi bahi-khata.'),
    ('Encryption', 'Tech', 'Data ko taale mein band karo — chabi bina bekaar.', 'Band lifafa, sahi chabi se khule.'),
    ('Hashing', 'Tech', 'Data ka fingerprint — ek akshar badla, fingerprint badal gaya.', 'Password hash mein rakha jata hai, asal nahi.'),
    ('JWT Token', 'Tech', 'Login ka pass — server har baar pehchan leta hai bina database dekhe.', 'Mela ka haath wala band.'),
    ('OAuth', 'Tech', 'Password diye bina dusri app ko seemit ijazat do.', 'Google se login wala button.'),
    ('WebSocket', 'Tech', 'Server khud bhi bol sakta hai — chat aur live score yahi hai.', 'Phone call jaisi do-tarfa baat.'),
    ('Polling vs Push', 'Tech', 'Baar-baar poochhna polling, khabar khud aana push.', 'Dakiya ka intezaar vs ghanti bajna.'),
    ('Frontend Framework', 'Tech', 'React/Angular — website ke tukde bana kar jodo.', 'Lego blocks se ghar.'),
    ('Virtual DOM', 'Tech', 'React pehle nakli page par badlav ginata hai, phir asli badalta hai.', 'Pehle draft, phir final copy.'),
    ('State Management', 'Tech', 'App ki yaadash ek jagah — kaun login hai, cart mein kya hai.', 'Dukaan ka ek hi register.'),
    ('Responsive Design', 'Tech', 'Website har screen par sahi dikhe — phone ho ya laptop.', 'Paani har bartan ka aakar leta hai.'),
    ('SEO', 'Tech', 'Google search mein upar aane ki kala — sahi shabd, tez page.', 'Dukaan main road par ho toh graahak zyada.'),
    ('Cloud Computing', 'Tech', 'Dusre ke server kiraye par — AWS, GCP, Azure.', 'Apna generator nahi, bijli board se lo.'),
    ('Serverless', 'Tech', 'Server ki chinta nahi, sirf function likho, paisa kaam ka.', 'Taxi lo, gaadi kharidna nahi.'),
    ('Edge Computing', 'Tech', 'Hisaab user ke paas karo — deri kam.', 'Mohalle ki dukaan, sheher ke mall se paas.'),
    ('IoT', 'Tech', 'Roz ki cheezein internet se juden — bulb, ghadi, fridge.', 'Ghar phone se chale.'),
    ('Cybersecurity', 'Tech', 'Data aur system ko choron se bachana — taala, chaukidaar, jaanch.', 'OTP kisi ko mat do, pehli suraksha.'),
    ('Phishing', 'Tech', 'Nakli bank/site bana kar password churana.', 'Dikhne mein asli, andar jaal.'),
    ('Firewall', 'Tech', 'Network ka chaukidaar — galat traffic roko.', 'Gate par guard, bina ijazat andar nahi.'),
    ('VPN', 'Tech', 'Internet par band surang — data chhupa, jagah bhi badli lage.', 'Parda laga rickshaw.'),
    ('Binary & Bits', 'Tech', 'Computer sirf 0-1 samajhta hai, baaki sab usi ka khel hai.', '5 matlab 101.'),
    ('Quantum Computing', 'Tech', 'Qubit ek saath kai haalaton mein — kuch sawalon mein bijli tez.', 'Sikke ke dono pehlu ek saath.'),
    ('AR vs VR', 'Tech', 'AR asli duniya par digital, VR poori nakli duniya.', 'Pokemon Go AR, headset VR.'),
    ('5G', 'Tech', 'Tez mobile internet, kam deri — gaadiyon aur machine ke liye bhi.', '4G se kai guna tez aur furtila.'),
    ('Big Data', 'Tech', 'Itna data ki aam auzaar chhote pad jayein — baant kar ginno.', 'Samundar ko balti se nahi naapte.'),
    ('Data Pipeline', 'Tech', 'Data ka safar: nikalo, saaf karo, rakho, dikhao — ETL.', 'Khet se thali tak ka raasta.'),
    ('API Rate Limiting', 'Tech', 'Ek samay mein seemit maang — server ko bheed se bachao.', 'Ek aadmi ko ek hi token.'),
    ('Idempotency', 'Tech', 'Ek kaam baar-baar karo, natija ek hi — payment mein jaan hai.', 'Lift ka button sau baar dabao, lift ek hi aayegi.'),
    ('CAP Theorem', 'Tech', 'Baante hue system mein teen mein se do hi milenge — chuno samajh kar.', 'Tez, sahi, hamesha chalu — do chuno.'),
    ('Event-Driven Architecture', 'Tech', 'Kaam ghatna par chale — order aaya, email gaya, stock ghata.', 'Ghanti baji, darwaza khula.'),
    ('Kafka', 'Tech', 'Sandeshon ki tez nadi — lakhon event sambhalta hai.', 'Railway station ki ghoshna pranali.'),
    ('Redis', 'Tech', 'Memory mein rakha tez database — cache ka raja.', 'Mez par rakhi cheez turant milti hai.'),
    ('Elasticsearch', 'Tech', 'Crores record mein shabd dhoondhna pal bhar mein.', 'Google jaisi khoj apni app mein.'),
    ('Web Scraping', 'Tech', 'Website se data khud nikalo — program padhta hai, tum nahi.', 'Akhbaar ki katran khud banti jaye.'),
    ('Automation', 'Tech', 'Roz ka dohra kaam machine ko do — samay bachaao.', 'Subah ki report khud ban jaye.'),
    ('Version Control', 'Tech', 'Code ka time machine — kab kya badla, sab yaad.', 'Git bina coder adhoora.'),
    ('Agile / Scrum', 'Tech', 'Chhote-chhote hisso mein kaam, har hafte dikhao, sudharo.', 'Poora saal chhup kar nahi, roz thoda.'),
    ('System Design', 'Tech', 'Bade system ka naksha — lakhon user aayein toh kya hoga.', 'Pehle naksha, phir imaarat.'),
    ('Horizontal Scaling', 'Tech', 'Ek bada server nahi, kai chhote server jodo.', 'Ek bada counter nahi, kai counter.'),
    ('Database Sharding', 'Tech', 'Data ko tukdon mein baant kar alag serveron par rakho.', 'Almari ke khaane alag-alag.'),
    ('Message Queue', 'Tech', 'Kaam line mein rakho, baari se niptao — bheed sambhal jati hai.', 'Token system wala bank.'),
]

class PuppyPet:
    def __init__(self, demo=False):
        self.demo = demo
        self.data = load_data()
        self.root = tk.Tk()
        self.root.title("Puppy Habit Pet")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.bg = TRANSPARENT if IS_WINDOWS else "#fff7ec"
        self.root.configure(bg=self.bg)
        if IS_WINDOWS:
            self.root.attributes("-transparentcolor", TRANSPARENT)

        self.habits = [dict(h) for h in DEFAULT_HABITS] + list(self.data["custom_habits"])
        # Timing user tay karega, puppy nahi
        for habit in self.habits:
            user_min = self.data.get("habit_intervals", {}).get(habit["id"])
            if user_min:
                habit["interval_min"] = max(1, int(user_min))
                habit["first_min"] = habit["interval_min"]
        now = time.time()
        self.next_due = {
            h["id"]: now + (25 * (i + 1) if demo
                            else h.get("first_min", h["interval_min"]) * 60)
            for i, h in enumerate(self.habits)
        }

        # state
        self.current_habit = None
        self.paused_until = 0
        self.expanded = False
        self.show_buttons = False
        self.game_mode = False
        self.dragging = False
        self.moved = False
        self.sleeping = False
        self.away = False
        self.away_since = 0
        self.walking = False
        self.walk_target = 0
        self.facing_left = False
        self.bob_phase = 0.0
        self.base_x = self.base_y = 0
        self.focus_end = 0
        self.game_score = 0
        self.game_time_left = 0
        self._speech_timer = None
        self._game_timers = []
        self._tick_count = 0
        self._last_padx = 0
        self._pending_old_size = None
        self.walk_callback = None
        self.hiding = False
        self.peeking = False
        self.hide_origin = None
        self._hide_timer = None
        self.fetching = False
        self._ball_window = None
        self._paw_windows = []
        self._last_paw_x = None
        self._typing_timer = None
        self._typing_text = ""
        self._typing_pos = 0
        self.chat_window = None
        self.chat_frame = None
        self.chat_canvas = None
        self._typing_bubble = None
        self.chat_context = {}
        self._active_minutes = 0
        self._menu_opened_at = 0
        self.menu_open = False
        self._active_minutes = 0
        self.todo_window = None
        self._last_clip_hash = ""
        self._pending_error = None
        self._github_queue = queue.Queue()
        self._last_distraction_warn = 0
        self._next_todo_remind = time.time() + (60 if demo else 30 * 60)
        self.bubble_h = 132

        self._load_images()
        self._build_ui()
        self._place_bottom_right()
        self._tick()
        self._bob()
        self._cursor_follow()
        self.root.after(8000, self._welcome)
        self.root.after(5 * 60 * 1000, self._hunger_check)
        # Auto-walk band: puppy apni jagah par hi rahega, gayab nahi hoga
        self.root.after((90 if demo else random.randint(1200, 1800)) * 1000,
                        self._chatter)
        # Auto-prank bhi band: peek karke chhupna user ko pasand nahi
        self.root.after(15000, self._daily_card_maybe)

    # ------------------------------------------------------------ geometry
    @property
    def puppy_w(self):
        return SIZES[self.data["size"]][0]

    @property
    def puppy_h(self):
        return SIZES[self.data["size"]][1]

    def win_size(self):
        if self.game_mode:
            return (max(300, self.puppy_w + 20), self.puppy_h + 205)
        if self.expanded:
            overhead = self.bubble_h + (56 if self.show_buttons else 16)
            return (max(300, self.puppy_w + 20), self.puppy_h + overhead)
        return (self.puppy_w + 10, self.puppy_h + 10)

    def _apply_geometry(self, y_offset=0, x_offset=0):
        w, h = self.win_size()
        self.root.geometry(
            f"{w}x{h}+{self.base_x + x_offset}+{self.base_y + y_offset}")

    def _refresh_layout(self, old_size=None):
        """Widgets ko sahi order mein pack karo, bottom-right corner fixed."""
        old_w, old_h = old_size or self.win_size()
        for widget in (self.bubble, self.btn_frame, self.game_canvas, self.puppy):
            widget.pack_forget()
        if self.game_mode:
            self.game_canvas.pack(pady=(4, 0))
        elif self.expanded:
            self.bubble.pack(pady=(4, 0))
            if self.show_buttons:
                self.btn_frame.pack(pady=4)
        self.puppy.pack(side="bottom")
        new_w, new_h = self.win_size()
        self.base_x += old_w - new_w
        self.base_y += old_h - new_h
        self._clamp_on_screen()
        self._apply_geometry()
        self._place_costume()

    def _clamp_on_screen(self):
        """Puppy kabhi screen se bahar gayab na ho (hide/peek chhodkar)."""
        if self.hiding or self.peeking:
            return
        w, h = self.win_size()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.base_x = max(0, min(sw - w, self.base_x))
        self.base_y = max(0, min(sh - h, self.base_y))

    def _watchdog(self):
        """Puppy screen par rahe — lekin chat/menu ko peeche na dhakele."""
        if not self.hiding and not self.peeking and not self.dragging:
            old = (self.base_x, self.base_y)
            self._clamp_on_screen()
            if (self.base_x, self.base_y) != old:
                self._apply_geometry()
        try:
            if not self.root.winfo_viewable():
                self.root.deiconify()
            if self.menu_open and time.time() - self._menu_opened_at > 10:
                self.menu_open = False
            child_open = self.menu_open or any(
                w is not None and w.winfo_exists()
                for w in (self.chat_window, self.todo_window))
            if not child_open:
                self.root.attributes("-topmost", True)
                self.root.lift()
        except tk.TclError:
            pass

    def _set_expanded(self, expand, buttons=False):
        old_size = getattr(self, "_pending_old_size", None) or self.win_size()
        self._pending_old_size = None
        self.game_mode = False
        self.expanded = expand
        self.show_buttons = buttons
        self._refresh_layout(old_size)

    def _place_bottom_right(self):
        w, h = self.win_size()
        self.base_x = self.root.winfo_screenwidth() - w - 24
        self.base_y = self.root.winfo_screenheight() - h - 64
        self._apply_geometry()

    # ------------------------------------------------------------------ UI
    def _load_images(self):
        self.images = {}
        for size in SIZES:
            for flip in ("", "_flip"):
                path = os.path.join(APP_DIR, "assets", f"puppy_{size}{flip}.png")
                try:
                    self.images[(size, bool(flip))] = tk.PhotoImage(file=path)
                except tk.TclError:
                    self.images[(size, bool(flip))] = None
        if self.images[("m", False)] is None:
            messagebox.showerror("Puppy Habit Pet",
                                 "assets folder nahi mila!\n"
                                 "App ko poore folder ke saath rakho.")
            raise SystemExit(1)
        self.costume_images = {}
        for costume, _label, _lvl in COSTUMES[1:] + [("collar", "", 5)]:
            for size in SIZES:
                for flip in ("", "_flip"):
                    # Puppy + costume ek hi photo mein joda hua,
                    # taaki puppy kabhi gayab na ho
                    path = os.path.join(
                        APP_DIR, "assets",
                        f"puppy_{costume}_{size}{flip}.png")
                    try:
                        self.costume_images[(costume, size, bool(flip))] = \
                            tk.PhotoImage(file=path)
                    except tk.TclError:
                        self.costume_images[(costume, size, bool(flip))] = None
    def _current_image(self):
        costume = self.effective_costume()
        if costume != "none":
            img = self.costume_images.get(
                (costume, self.data["size"], self.facing_left))
            if img is not None:
                return img
        return self.images[(self.data["size"], self.facing_left)]

    def effective_costume(self):
        """Chuna hua costume, ya evolution look (Lv5 collar, Lv10 hero)."""
        chosen = self.data.get("costume", "none")
        if chosen != "none":
            return chosen
        level = level_of(self.data["xp"])
        if level >= 10:
            return "hero"
        if level >= 5:
            return "collar"
        return "none"

    def _update_puppy_image(self):
        self.puppy.config(image=self._current_image())
        self.costume_label.place_forget()

    def _place_costume(self):
        self.costume_label.place_forget()
        if self.focus_end:
            self.timer_label.lift()

    def _build_ui(self):
        self.bubble = tk.Canvas(self.root, width=284, height=132, bg="#fff8e7",
                                highlightthickness=0)
        self._draw_bubble("")

        self.btn_frame = tk.Frame(self.root, bg=self.bg)
        self.done_btn = tk.Button(
            self.btn_frame, text="✓ Done, kar liya!",
            font=("Segoe UI", 10, "bold"), bg="#ff8fab", fg="#ffffff",
            activebackground="#ff7096", activeforeground="#ffffff",
            relief="flat", padx=12, pady=5,
            cursor="hand2", command=self._habit_done)
        self.done_btn.pack(side="left", padx=4)
        self.snooze_btn = tk.Button(
            self.btn_frame, text="⏰ 5 min baad",
            font=("Segoe UI", 10), bg="#ffffff", fg="#a4133c",
            activebackground="#ffe5ec", relief="flat", padx=12, pady=5,
            cursor="hand2", command=self._habit_snooze)
        self.snooze_btn.pack(side="left", padx=4)

        self.game_canvas = tk.Canvas(self.root, width=284, height=190,
                                     bg="#fff7ec", highlightthickness=2,
                                     highlightbackground="#f2c48d")

        self.puppy = tk.Label(self.root, image=self._current_image(),
                              bg=self.bg, cursor="hand2")
        self.puppy.pack(side="bottom")
        # Costume overlay (puppy ke upar transparent layer)
        self.costume_label = tk.Label(self.root, bg=self.bg, cursor="hand2")
        for widget in (self.puppy, self.costume_label):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<ButtonRelease-1>", self._drag_end)
            widget.bind("<Double-Button-1>", self._show_menu)
            widget.bind("<Button-3>", self._show_menu)
        self._update_puppy_image()

        # Focus timer badge (upar corner mein)
        self.timer_label = tk.Label(self.root, text="", font=("Segoe UI", 10, "bold"),
                                    bg="#ff8c42", fg="#ffffff", padx=8, pady=2)

        self._build_menu()

    def _build_menu(self):
        d = self.data
        self.voice_var = tk.BooleanVar(value=d["voice"])
        self.sound_var = tk.BooleanVar(value=d["sound"])
        self.chatter_var = tk.BooleanVar(value=d["chatter"])
        self.error_var = tk.BooleanVar(value=d["error_detective"])
        font = ("Segoe UI", 11)
        m = tk.Menu(self.root, tearoff=0, font=font)
        m.add_command(label="💬 Puppy se chat karo", command=self.open_chat)
        m.add_command(label="⏰ Apna reminder lagao",
                      command=self.add_custom_habit)
        m.add_command(label="🕐 Reminder timing set karo",
                      command=self.set_habit_timings)
        m.add_command(label="🍪 Treat feed karo", command=self.feed)
        m.add_command(label="🤯 Mind-blowing concept sikhao",
                      command=lambda: self.show_concept())
        m.add_command(label="📝 Todo list", command=self.open_todos)
        m.add_separator()
        games = tk.Menu(m, tearoff=0, font=font)
        games.add_command(label="🎮 Treat-catching game",
                          command=self.start_game)
        games.add_command(label="🎾 Ball fetch", command=self.start_fetch)
        games.add_command(label="🙈 Hide & Seek",
                          command=self.start_hide_seek)
        games.add_command(label="🚶 Walk karne jao",
                          command=lambda: self.start_walk())
        games.add_command(label="😜 Prank karo", command=self.do_prank)
        m.add_cascade(label="🎮 Games aur masti", menu=games)
        self.costume_menu = tk.Menu(m, tearoff=0, font=font)
        for costume, label, _lvl in COSTUMES:
            self.costume_menu.add_command(
                label=label, command=lambda c=costume: self.set_costume(c))
        m.add_cascade(label="🎩 Costume pehnao", menu=self.costume_menu)
        self.festival_menu = tk.Menu(m, tearoff=0, font=font)
        for fest, label in [("none", "Normal din"), ("diwali", "🪔 Diwali"),
                            ("holi", "🎨 Holi"),
                            ("birthday", "🎂 Birthday party")]:
            self.festival_menu.add_command(
                label=label, command=lambda f=fest: self.set_festival(f))
        m.add_cascade(label="🎉 Festival mode", menu=self.festival_menu)
        focus = tk.Menu(m, tearoff=0, font=font)
        focus.add_command(label="🎯 Focus 25 min",
                          command=lambda: self.start_focus(25))
        focus.add_command(label="🎯 Focus 50 min",
                          command=lambda: self.start_focus(50))
        focus.add_command(label="✖ Focus band karo",
                          command=self.cancel_focus)
        m.add_cascade(label="🎯 Focus mode", menu=focus)
        m.add_separator()
        dev = tk.Menu(m, tearoff=0, font=font)
        dev.add_command(label="🔑 LLM API key set karo (Groq)",
                        command=self.set_llm_key)
        dev.add_command(label="🧪 LLM test karo",
                        command=self.test_llm)
        dev.add_command(label="🕵️ Error Detective test karo",
                        command=self.test_error_detective)
        dev.add_checkbutton(
            label="🕵️ Error Detective ON (error copy = samjhao)",
            variable=self.error_var,
            command=lambda: self._save_toggle("error_detective",
                                               self.error_var))
        m.add_cascade(label="🤖 Dev Dost tools", menu=dev)
        settings = tk.Menu(m, tearoff=0, font=font)
        settings.add_command(label="⏰ Apna reminder lagao",
                             command=self.add_custom_habit)
        settings.add_command(label="🕐 Reminder timing set karo",
                             command=self.set_habit_timings)
        settings.add_command(label="✏️ Puppy ka naam badlo",
                             command=self.rename)
        settings.add_command(label="🎂 Mera birthday set karo",
                             command=self.set_birthday)
        size_menu = tk.Menu(settings, tearoff=0, font=font)
        size_menu.add_command(label="Chhota",
                              command=lambda: self.set_size("s"))
        size_menu.add_command(label="Medium",
                              command=lambda: self.set_size("m"))
        size_menu.add_command(label="Bada",
                              command=lambda: self.set_size("l"))
        settings.add_cascade(label="📏 Puppy ka size", menu=size_menu)
        settings.add_checkbutton(label="🔊 Voice mein bolo",
                                 variable=self.voice_var,
                                 command=self._toggle_voice)
        settings.add_checkbutton(
            label="🔔 Reminder sound", variable=self.sound_var,
            command=lambda: self._save_toggle("sound", self.sound_var))
        settings.add_checkbutton(
            label="💭 Kabhi-kabhi baatein karo", variable=self.chatter_var,
            command=lambda: self._save_toggle("chatter", self.chatter_var))
        m.add_cascade(label="⚙️ Settings", menu=settings)
        m.add_separator()
        m.add_command(label="💬 Abhi ek reminder dikhao",
                      command=self.remind_now)
        m.add_command(label="😴 So jao / jaag jao",
                      command=self.toggle_sleep)
        m.add_command(label="⏸ 1 ghanta pause karo",
                      command=self.pause_one_hour)
        m.add_command(label="📊 Meri stats + achievements",
                      command=self.show_stats)
        m.add_separator()
        m.add_command(label="👋 Bye puppy (band karo)", command=self.quit)
        def _menu_closed(_event=None):
            self.menu_open = False
            self.root.attributes("-topmost", True)
        m.bind("<Unmap>", _menu_closed)
        self.menu = m

    def _save_toggle(self, key, var):
        self.data[key] = bool(var.get())
        save_data(self.data)

    def _toggle_voice(self):
        self._save_toggle("voice", self.voice_var)
        if self.data["voice"]:
            self.say("Voice on! Ab main bolke bhi yaad dilaunga. 🔊", seconds=4)

    def _rounded_rect(self, c, x0, y0, x1, y1, r, **kw):
        return c.create_polygon(
            x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
            x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
            x0, y1, x0, y1 - r, x0, y0 + r, x0, y0,
            smooth=True, **kw)

    def _draw_bubble(self, text, reveal=None):
        """Pretty pink gradient bubble: bada bold title + saaf body."""
        c = self.bubble
        c.delete("all")
        x0, y0, x1, r = 6, 4, 278, 22
        y1 = self.bubble_h - 20
        # saaf gulabi bubble: bhara hua rounded shape, koi kaali line nahi
        pink = "#ff8fab"
        fill = "#fff8e7"  # cream
        c.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline="")
        c.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, outline="")
        for ax, ay in [(x0, y0), (x1 - 2 * r, y0),
                       (x1 - 2 * r, y1 - 2 * r), (x0, y1 - 2 * r)]:
            c.create_oval(ax, ay, ax + 2 * r, ay + 2 * r,
                          fill=fill, outline="")
        c.create_line(x0 + r, y0, x1 - r, y0, fill=pink, width=2)
        c.create_line(x0 + r, y1, x1 - r, y1, fill=pink, width=2)
        c.create_line(x0, y0 + r, x0, y1 - r, fill=pink, width=2)
        c.create_line(x1, y0 + r, x1, y1 - r, fill=pink, width=2)
        for ax, ay, start in [(x0, y0, 90), (x1 - 2 * r, y0, 0),
                              (x1 - 2 * r, y1 - 2 * r, 270),
                              (x0, y1 - 2 * r, 180)]:
            c.create_arc(ax, ay, ax + 2 * r, ay + 2 * r, start=start,
                         extent=90, style="arc", outline=pink, width=2)
        # tail
        c.create_polygon(128, y1 - 2, 156, y1 - 2, 142, y1 + 17,
                         fill="#fff8e7", outline=pink, width=2)
        c.create_line(131, y1 - 1, 153, y1 - 1, fill="#fff8e7", width=3)
        # kone mein chhote gulabi paw (drawn, emoji nahi)
        for cx, cy in [(26, 22), (258, y1 - 16)]:
            c.create_oval(cx - 6, cy - 3, cx + 6, cy + 6, fill="#ffb3c6",
                          outline="")
            for dx, dy in [(-7, -6), (0, -9), (7, -6)]:
                c.create_oval(cx + dx - 3, cy + dy - 3, cx + dx + 3,
                              cy + dy + 3, fill="#ffb3c6", outline="")
        lines = text.split("\n")
        title = lines[0] if lines else ""
        body = "\n".join(lines[1:])
        # Ek hi lambi line ho toh pehla sentence title, baaki body
        if not body and len(title) > 42 and ". " in title:
            title, body = title.split(". ", 1)
            body = body[0].upper() + body[1:] if body else body
        if reveal is not None:
            body = body[:reveal]
        if not body.strip():
            size = 12 if len(title) > 55 else 14
            c.create_text(142, (y0 + y1) // 2, text=title, width=240,
                          justify="center",
                          font=("Segoe UI", size, "bold"), fill="#a4133c")
            return
        title_size = 12 if len(title) > 36 else 14
        body_size = 10 if len(body) > 160 else 12
        c.create_text(142, 27, text=title, width=240, justify="center",
                      font=("Segoe UI", title_size, "bold"), fill="#a4133c")
        c.create_text(142, (y0 + y1) // 2 + 22, text=body, width=240,
                      justify="center",
                      font=("Segoe UI", body_size), fill="#590d22")

    def _measure_bubble_height(self, text):
        """Wrapped lines gin kar bubble height tay karo."""
        lines = text.split("\n")
        title = lines[0] if lines else ""
        body_lines = lines[1:]
        if not body_lines and len(title) > 42 and ". " in title:
            title, rest = title.split(". ", 1)
            body_lines = [rest]
        title_rows = max(1, -(-len(title) // 27))
        body_rows = sum(max(1, -(-len(ln) // 31)) for ln in body_lines)
        if body_rows == 0:
            return max(112, 44 + title_rows * 26)
        return min(210, 52 + title_rows * 25 + body_rows * 22)

    # -------------------------------------------------------------- speech
    def say(self, text, seconds=4, buttons=False, speak=False,
            button_labels=None, button_commands=None):
        if self.game_mode:
            return
        if self._speech_timer:
            self.root.after_cancel(self._speech_timer)
            self._speech_timer = None
        if self._typing_timer:
            self.root.after_cancel(self._typing_timer)
            self._typing_timer = None
        if buttons:
            labels = button_labels or (
                "✓ Done, kar liya!",
                f"⏰ {self.data.get('snooze_min', 5)} min baad")
            commands = button_commands or (self._habit_done, self._habit_snooze)
            self.done_btn.config(text=labels[0], command=commands[0])
            self.snooze_btn.config(text=labels[1], command=commands[1])
        # Message ke hisaab se bubble ki height — text kabhi bahar nahi
        self.bubble_h = self._measure_bubble_height(text)
        self.bubble.config(height=self.bubble_h)
        self._set_expanded(True, buttons=buttons)
        # Poora text ek baar mein saaf draw — baar-baar redraw se
        # Windows par text ke peeche ghost/outline ban jata tha
        self._draw_bubble(text)
        if not buttons:
            self._speech_timer = self.root.after(
                int(seconds * 1000), lambda: self._set_expanded(False))
        self._bounce_in()
        if speak and self.data["voice"]:
            self._speak(text)

    def _type_step(self):
        self._typing_pos += self._typing_step_size
        body_len = len(self._typing_text.split("\n", 1)[1]) \
            if "\n" in self._typing_text else 0
        self._draw_bubble(self._typing_text,
                          reveal=min(self._typing_pos, body_len))
        if self._typing_pos < body_len:
            self._typing_timer = self.root.after(18, self._type_step)
        else:
            self._typing_timer = None

    def _speak(self, text):
        if not IS_WINDOWS:
            return
        clean = re.sub(r"[^\w\s.,!?'-]", "", text, flags=re.UNICODE).strip()
        if not clean:
            return
        script = ("Add-Type -AssemblyName System.Speech; "
                  "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                  "$s.Rate = 1; $s.Speak('" + clean.replace("'", "''") + "')")
        try:
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle",
                              "Hidden", "-Command", script],
                             creationflags=0x08000000)  # CREATE_NO_WINDOW
        except OSError:
            pass

    def _bounce_in(self):
        """Smooth slide-up with halka overshoot (ease-out-back)."""
        steps = 16

        def step(i=0):
            if self.dragging:
                return
            if i > steps:
                self._apply_geometry()
                return
            t = i / steps
            # easeOutBack
            c1, c3 = 1.70158, 2.70158
            eased = 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
            offset = int(42 * (1 - eased))
            self._apply_geometry(y_offset=offset)
            self.root.after(16, step, i + 1)
        step()

    def _shake(self):
        """Distraction par ghoorne wala shake."""
        offsets = [0, -7, 7, -6, 6, -3, 3, 0]

        def step(i=0):
            if self.dragging or i >= len(offsets):
                if not self.dragging:
                    self._apply_geometry()
                return
            self._apply_geometry(x_offset=offsets[i])
            self.root.after(55, step, i + 1)
        step()

    def _beep(self):
        if IS_WINDOWS and self.data["sound"]:
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            except Exception:
                pass

    # --------------------------------------------------------- XP / awards
    def gain_xp(self, amount):
        """XP do; level-up hua toh True."""
        before = level_of(self.data["xp"])
        self.data["xp"] += amount
        return level_of(self.data["xp"]) > before

    def check_achievements(self):
        """Naye unlock hue achievements ke labels."""
        new = []
        for aid, label, test in ACHIEVEMENTS:
            if aid not in self.data["achievements"] and test(self.data):
                self.data["achievements"].append(aid)
                new.append(label)
        return new

    def celebrate(self, base_text, xp=0):
        """Praise + XP + level-up + evolution + achievement ek bubble mein."""
        lines = [base_text]
        old_level = level_of(self.data["xp"])
        if xp and self.gain_xp(xp):
            new_level = level_of(self.data["xp"])
            lines.append(f"🎉 LEVEL UP! {self.data['name']} ab "
                         f"Level {new_level} hai!")
            self._particles("⭐", 8)
            self._dance()
            if old_level < 5 <= new_level:
                lines.append("✨ EVOLUTION! Golden collar unlock ho gaya!")
                self._update_puppy_image()
            if old_level < 10 <= new_level:
                lines.append("🦸 MEGA EVOLUTION! Hero Puppy ban gaya main!")
                self.data["costume"] = "hero"
                self._update_puppy_image()
                self._confetti(["⭐", "🎉", "🦸"])
        for label in self.check_achievements():
            lines.append(f"🏆 Achievement: {label}")
        save_data(self.data)
        self.say("\n".join(lines), seconds=5)

    # -------------------------------------------------------------- habits
    def _welcome(self):
        hour = datetime.datetime.now().hour
        greet = ("Good morning" if hour < 12 else
                 "Good afternoon" if hour < 17 else
                 "Good evening" if hour < 22 else "Itni raat ko bhi code?")
        self.say(f"{greet}, Navin! 🐶\n"
                 f"Main {self.data['name']} hoon, Level "
                 f"{level_of(self.data['xp'])}.\n"
                 "Right-click karke mujhse chat karo (v5.8),\n"
                 "ya koi error copy karo — samjha dunga!",
                 seconds=10, speak=True)
        self._beep()
        self._particles("❤️", 5)
        self._check_birthday()

    def _tick(self):
        self._tick_count += 1
        now = time.time()
        # Focus timer
        if self.focus_end:
            left = int(self.focus_end - now)
            if left <= 0:
                self._focus_finished()
            else:
                self.timer_label.config(
                    text=f"🎯 {left // 60:02d}:{left % 60:02d}")
        # Idle / away detection (har 10 second)
        if self._tick_count % 10 == 0:
            self._check_idle()
        # AI Dev Dost checks
        if self._tick_count % 2 == 0:
            self._check_clipboard()
            self._maybe_show_error()
            self._watchdog()
        if self._tick_count % 5 == 0:
            self._check_distraction()
            self._todo_reminder_check()
        if self._tick_count % 60 == 0:
            self._night_checkin()
            self._screen_time_check()
        # Habit reminders
        if (not self.current_habit and not self.sleeping and not self.away
                and not self.game_mode and not self.hiding
                and not self.fetching and now >= self.paused_until
                and not self.dragging):
            due = [h for h in self.habits if now >= self.next_due[h["id"]]]
            if due:
                self.walking = False
                self._show_reminder(due[0])
        self.root.after(1000, self._tick)

    def _screen_time_check(self):
        """Lagatar screen chal rahi ho toh puppy khud rest bolega."""
        if idle_seconds() < 120:
            self._active_minutes += 1
        else:
            self._active_minutes = 0
        if self._active_minutes >= 45 and not self.current_habit:
            self._active_minutes = 0
            self.say("👀 Bhai, 45 minute se lagatar screen chal rahi hai!\n"
                     "Thoda rest karo — aankhein band karo, paani piyo, "
                     "2 minute uth ke chalo. Main yahin hoon. 🐶",
                     seconds=10, speak=True)

    def _check_idle(self):
        idle = idle_seconds()
        if idle >= 300 and not self.away:
            self.away = True
            self.away_since = time.time() - idle
            self.sleeping = True
            self.current_habit = None
            self._set_expanded(False)
        elif self.away and idle < 10:
            away_for = time.time() - self.away_since
            self.away = False
            self.sleeping = False
            for hid in self.next_due:  # reminders utne hi peeche
                self.next_due[hid] += away_for
            mins = int(away_for // 60)
            extra = "\nPaani piyo aur thoda stretch kar lo! 💧" if mins >= 30 else ""
            self.say(f"Welcome back bhai! {mins} minute baad aaye. 🐶{extra}",
                     seconds=6, speak=True)
            self._particles("❤️", 5)

    def _show_reminder(self, habit):
        self.current_habit = habit
        if not self.demo:
            floor = time.time() + 20
            for h in self.habits:
                if h["id"] != habit["id"] and self.next_due[h["id"]] < floor:
                    self.next_due[h["id"]] = floor
        if habit["id"].startswith("custom_"):
            self.say(f"{habit['emoji']} {habit['title']}\n{habit['message']}",
                     buttons=True, speak=True,
                     button_labels=("✓ Done, chalu rakho",
                                    "🛑 Task band karo"),
                     button_commands=(self._habit_done,
                                      self._stop_custom_task))
        else:
            self.say(f"{habit['emoji']} {habit['title']}\n{habit['message']}",
                     buttons=True, speak=True)
        self.root.after(45000, self._reminder_timeout, habit["id"])
        self._beep()
        self.root.lift()
        self.root.attributes("-topmost", True)

    def _reminder_timeout(self, habit_id):
        """Reminder par click na ho toh 45 sec baad khud band ho jaye,
        taaki agla reminder (tumhara 1 minute wala bhi) ruk na jaye."""
        if self.current_habit and self.current_habit["id"] == habit_id:
            habit = self.current_habit
            self.current_habit = None
            self.next_due[habit["id"]] = time.time() + max(
                60, habit["interval_min"] * 60)
            self._set_expanded(False)

    def _stop_custom_task(self):
        """Task band karo = reminder hamesha ke liye hat jayega."""
        habit = self.current_habit
        if not habit:
            return
        self.current_habit = None
        self.habits = [h for h in self.habits if h["id"] != habit["id"]]
        self.data["custom_habits"] = [
            h for h in self.data["custom_habits"]
            if h["id"] != habit["id"]]
        self.next_due.pop(habit["id"], None)
        save_data(self.data)
        self.say(f"🛑 Task band kar diya: '{habit['title']}'\n"
                 "Ab iska reminder nahi aayega. Chahiye toh dobara "
                 "laga lena bhai.", seconds=5)

    def _habit_done(self):
        habit = self.current_habit
        if not habit:
            return
        self.current_habit = None
        interval = 25 if self.demo else habit["interval_min"] * 60
        self.next_due[habit["id"]] = time.time() + interval
        d = self.data
        d["habits_done"] += 1
        d["habits_today"] += 1
        d["happiness"] = min(100, d["happiness"] + 5)
        text = f"{random.choice(PRAISE_LINES)} (+10 XP)"
        if habit["id"] == "water":
            d["water_today"] += 1
            text += f"\n💧 Aaj ke glass: {d['water_today']}/8"
        self._particles("⭐", 6)
        self._jump()
        self.celebrate(text, xp=10)

    def _habit_snooze(self):
        habit = self.current_habit
        if not habit:
            return
        self.current_habit = None
        snooze = max(1, int(self.data.get("snooze_min", 5)))
        self.next_due[habit["id"]] = time.time() + snooze * 60
        self.say(f"Theek hai, {snooze} minute baad phir aaunga. "
                 "Bhoolna mat! 🐾", seconds=3)

    def remind_now(self):
        if not self.current_habit and not self.game_mode:
            self.sleeping = False
            self._show_reminder(random.choice(self.habits))

    def set_habit_timings(self):
        """Saare reminders ki timing user set karega, puppy nahi."""
        win = self._make_window("🕐 Reminder timing set karo", 470, 520)
        tk.Label(win, text="🕐 Reminder timing tum tay karo",
                 font=("Segoe UI", 15, "bold"), bg="#ff8fab",
                 fg="#ffffff", pady=10).pack(fill="x")
        body = tk.Frame(win, bg="#fff8e7")
        body.pack(fill="both", expand=True, padx=18, pady=12)
        tk.Label(body, text="Har reminder kitne minute baad-baad aaye?",
                 font=("Segoe UI", 11), bg="#fff8e7",
                 fg="#a4133c").pack(anchor="w", pady=(0, 8))
        vars_ = {}
        for habit in DEFAULT_HABITS:
            row = tk.Frame(body, bg="#fff8e7")
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{habit['emoji']} {habit['title']}",
                     font=("Segoe UI", 12), bg="#fff8e7", fg="#590d22",
                     width=24, anchor="w").pack(side="left")
            var = tk.IntVar(value=int(
                self.data.get("habit_intervals", {}).get(
                    habit["id"], habit["interval_min"])))
            vars_[habit["id"]] = var
            tk.Spinbox(row, from_=1, to=1440, textvariable=var,
                       font=("Segoe UI", 13), width=6, relief="flat",
                       bg="#ffffff", fg="#590d22").pack(side="left",
                                                         ipady=3)
            tk.Label(row, text="minute", font=("Segoe UI", 11),
                     bg="#fff8e7", fg="#a4133c").pack(side="left", padx=6)
        row = tk.Frame(body, bg="#fff8e7")
        row.pack(fill="x", pady=(12, 4))
        tk.Label(row, text="⏰ 'Baad mein' wala snooze",
                 font=("Segoe UI", 12), bg="#fff8e7", fg="#590d22",
                 width=24, anchor="w").pack(side="left")
        snooze_var = tk.IntVar(value=int(self.data.get("snooze_min", 5)))
        tk.Spinbox(row, from_=1, to=120, textvariable=snooze_var,
                   font=("Segoe UI", 13), width=6, relief="flat",
                   bg="#ffffff", fg="#590d22").pack(side="left", ipady=3)
        tk.Label(row, text="minute", font=("Segoe UI", 11),
                 bg="#fff8e7", fg="#a4133c").pack(side="left", padx=6)

        def ok():
            intervals = {}
            for habit in self.habits:
                if habit["id"] in vars_:
                    try:
                        minutes = max(1, int(vars_[habit["id"]].get()))
                    except Exception:
                        minutes = habit["interval_min"]
                    intervals[habit["id"]] = minutes
                    habit["interval_min"] = minutes
                    habit["first_min"] = minutes
                    self.next_due[habit["id"]] = time.time() + minutes * 60
            self.data["habit_intervals"] = intervals
            try:
                self.data["snooze_min"] = max(1, int(snooze_var.get()))
            except Exception:
                pass
            save_data(self.data)
            win.destroy()
            self.root.attributes("-topmost", True)
            self.say("🕐 Timing set ho gayi, tumhari marzi wali!\n"
                     "Ab puppy wahi karega jo tumne bola.", seconds=5,
                     speak=True)

        buttons = tk.Frame(body, bg="#fff8e7")
        buttons.pack(fill="x", pady=(14, 0))
        tk.Button(buttons, text="OK, timing set karo ✓",
                  font=("Segoe UI", 12, "bold"), bg="#ff8fab",
                  fg="#ffffff", relief="flat", padx=16, pady=7,
                  cursor="hand2", command=ok).pack(side="left")
        tk.Button(buttons, text="Cancel", font=("Segoe UI", 12),
                  bg="#ffe5ec", fg="#a4133c", relief="flat", padx=14,
                  pady=7, cursor="hand2",
                  command=win.destroy).pack(side="left", padx=8)
        win.after(150, lambda: (win.lift(), win.focus_force()))

    def add_custom_habit(self):
        """Simple reminder dialog: kaam ka naam, timing, OK button.
        Timing user choose karega, minimum 1 minute."""
        win = self._make_window("⏰ Apna reminder lagao", 400, 380)
        tk.Label(win, text="⏰ Apna reminder lagao",
                 font=("Segoe UI", 15, "bold"), bg="#ff8fab",
                 fg="#ffffff", pady=10).pack(fill="x")
        body = tk.Frame(win, bg="#fff8e7")
        body.pack(fill="both", expand=True, padx=18, pady=14)
        tk.Label(body, text="Kya yaad dilana hai?",
                 font=("Segoe UI", 12, "bold"), bg="#fff8e7",
                 fg="#590d22").pack(anchor="w")
        name_entry = tk.Entry(body, font=("Segoe UI", 13), relief="flat",
                              bg="#ffffff", fg="#590d22",
                              highlightthickness=2,
                              highlightbackground="#ffc2d1",
                              highlightcolor="#ff8fab")
        name_entry.pack(fill="x", ipady=6, pady=(4, 12))
        name_entry.insert(0, "Paani piyo")
        tk.Label(body, text="Kitne minute baad-baad yaad dilaun?",
                 font=("Segoe UI", 12, "bold"), bg="#fff8e7",
                 fg="#590d22").pack(anchor="w")
        timing = tk.Frame(body, bg="#fff8e7")
        timing.pack(fill="x", pady=(4, 4))
        minutes_var = tk.IntVar(value=30)
        tk.Spinbox(timing, from_=1, to=1440, textvariable=minutes_var,
                   font=("Segoe UI", 14), width=6, relief="flat",
                   bg="#ffffff", fg="#590d22").pack(side="left", ipady=4)
        tk.Label(timing, text="minute  (minimum 1 minute)",
                 font=("Segoe UI", 11), bg="#fff8e7",
                 fg="#a4133c").pack(side="left", padx=8)
        quick = tk.Frame(body, bg="#fff8e7")
        quick.pack(fill="x", pady=(6, 12))
        for mins in (1, 2, 5, 15, 30, 60):
            tk.Button(quick, text=f"{mins} min", font=("Segoe UI", 9),
                      bg="#ffe5ec", fg="#a4133c", relief="flat",
                      padx=6, pady=3, cursor="hand2",
                      command=lambda m=mins: minutes_var.set(m)
                      ).pack(side="left", padx=2)

        def ok():
            name = name_entry.get().strip()
            try:
                minutes = int(minutes_var.get())
            except Exception:
                minutes = 0
            if not name:
                name_entry.focus_set()
                return
            minutes = max(1, minutes)
            habit = {"id": f"custom_{int(time.time())}", "emoji": "⭐",
                     "title": name,
                     "message": "Tumne khud ye reminder lagaya tha, bhai. "
                                "Kar lo! 🐶",
                     "interval_min": minutes, "first_min": minutes,
                     "interval_sec": minutes * 60}
            self.habits.append(habit)
            self.data["custom_habits"].append(habit)
            self.next_due[habit["id"]] = time.time() + minutes * 60
            save_data(self.data)
            win.destroy()
            self.root.attributes("-topmost", True)
            self.say(f"⏰ Reminder lag gaya!\nHar {minutes} minute mein "
                     f"'{name}' yaad dilaunga.", seconds=5, speak=True)

        buttons = tk.Frame(body, bg="#fff8e7")
        buttons.pack(fill="x")
        tk.Button(buttons, text="OK, reminder lagao ✓",
                  font=("Segoe UI", 12, "bold"), bg="#ff8fab",
                  fg="#ffffff", relief="flat", padx=16, pady=7,
                  cursor="hand2", command=ok).pack(side="left")
        tk.Button(buttons, text="Cancel", font=("Segoe UI", 12),
                  bg="#ffe5ec", fg="#a4133c", relief="flat", padx=14,
                  pady=7, cursor="hand2",
                  command=win.destroy).pack(side="left", padx=8)
        name_entry.bind("<Return>", lambda e: ok())
        win.after(150, lambda: (win.lift(), win.focus_force(),
                                name_entry.focus_set(),
                                name_entry.select_range(0, "end")))

    def pause_one_hour(self):
        self.paused_until = time.time() + 60 * 60
        self.current_habit = None
        self.say("Theek hai, 1 ghanta chup rahunga. 🤫\nFocus karo bhai!", seconds=4)

    # --------------------------------------------------------------- focus
    def start_focus(self, minutes):
        if self.demo:
            minutes = 1
        self.focus_end = time.time() + minutes * 60
        self.focus_minutes = minutes
        self.timer_label.place(relx=1.0, x=-4, y=4, anchor="ne")
        self.timer_label.lift()
        self.say(f"🎯 Focus mode ON — {minutes} minute!\n"
                 "Main guard kar raha hoon. Phone side mein, code saamne. 🐶",
                 seconds=5, speak=True)

    def cancel_focus(self):
        if self.focus_end:
            self.focus_end = 0
            self.timer_label.place_forget()
            self.say("Focus band. Koi baat nahi, phir try karenge. 🐾", seconds=4)

    def _focus_finished(self):
        self.focus_end = 0
        self.timer_label.place_forget()
        self.data["focus_done"] += 1
        self.data["happiness"] = min(100, self.data["happiness"] + 10)
        self._particles("🎉", 8)
        self._dance()
        self._beep()
        self.celebrate(
            f"🎯 Focus complete! {getattr(self, 'focus_minutes', 25)} minute "
            "pure dhyaan se kaam kiya.\nAb 5 minute break — paani, stretch, "
            "door dekho. (+25 XP)", xp=25)

    # ---------------------------------------------------------------- game
    def start_game(self):
        if self.game_mode:
            return
        self.sleeping = False
        self.current_habit = None
        old_size = self.win_size()
        self.game_mode = True
        self.expanded = False
        self.game_score = 0
        self.game_time_left = 20
        self._refresh_layout(old_size)
        self._draw_game()
        self._game_timers = [
            self.root.after(600, self._spawn_treat),
            self.root.after(1000, self._game_tick),
        ]

    def _draw_game(self):
        c = self.game_canvas
        c.delete("header")
        c.create_text(142, 18, tags="header",
                      text=f"🍪 Treats pakdo!  Score: {self.game_score}   "
                           f"⏱ {self.game_time_left}s",
                      font=("Segoe UI", 11, "bold"), fill="#3d2b12")
        c.create_text(142, 172, tags="header",
                      text="Treat par click karo, jaldi!",
                      font=("Segoe UI", 9), fill="#8a6d3b")

    def _spawn_treat(self):
        if not self.game_mode:
            return
        c = self.game_canvas
        x = random.randint(30, 254)
        y = random.randint(45, 150)
        treat = c.create_text(x, y, text=random.choice(["🍪", "🧁", "🍩"]),
                              font=("Segoe UI Emoji", 26), tags="treat")
        c.tag_bind(treat, "<Button-1>", lambda e, t=treat: self._catch_treat(t))
        self.root.after(1100, lambda: c.delete(treat) if self.game_mode else None)
        self._game_timers.append(
            self.root.after(random.randint(550, 900), self._spawn_treat))

    def _catch_treat(self, treat):
        if not self.game_mode:
            return
        self.game_canvas.delete(treat)
        self.game_score += 1
        self._draw_game()

    def _game_tick(self):
        if not self.game_mode:
            return
        self.game_time_left -= 1
        self._draw_game()
        if self.game_time_left <= 0:
            self._end_game()
        else:
            self._game_timers.append(self.root.after(1000, self._game_tick))

    def _end_game(self):
        score = self.game_score
        self._pending_old_size = self.win_size()
        self.game_mode = False
        for timer in self._game_timers:
            self.root.after_cancel(timer)
        self._game_timers = []
        self.game_canvas.delete("all")
        d = self.data
        best = score > d["game_best"]
        d["game_best"] = max(d["game_best"], score)
        d["happiness"] = min(100, d["happiness"] + 10)
        d["hunger"] = max(0, d["hunger"] - score * 3)
        self._particles("🍪", 6)
        self._jump()
        self.celebrate(
            f"Game over! Score: {score} 🍪"
            f"{' — naya BEST! 🏆' if best and score else ''}\n"
            f"{self.data['name']} khush ho gaya. (+{score * 2} XP)",
            xp=score * 2)

    # ------------------------------------------------------------- walking
    def _maybe_walk(self):
        if (not self.expanded and not self.game_mode and not self.sleeping
                and not self.current_habit and not self.dragging):
            self.start_walk()
        self.root.after((40 if self.demo else random.randint(180, 300)) * 1000,
                        self._maybe_walk)

    def start_walk(self, target=None, callback=None):
        if self.walking or self.game_mode or self.hiding:
            return
        self.sleeping = False
        if self.expanded:
            self._set_expanded(False)
        sw = self.root.winfo_screenwidth()
        w, _ = self.win_size()
        if target is None:
            distance = random.randint(220, 420)
            direction = random.choice([-1, 1])
            target = self.base_x + direction * distance
            if target < 10 or target > sw - w - 10:
                direction *= -1
                target = self.base_x + direction * distance
        self.walk_target = max(10, min(sw - w - 10, target))
        self.facing_left = self.walk_target < self.base_x
        self.walk_callback = callback
        self._last_paw_x = self.base_x
        self._update_puppy_image()
        self.walking = True
        self._walk_step()

    def _spawn_paw_print(self):
        """Walk karte waqt screen par chhota paw print chhodo."""
        if len(self._paw_windows) > 14:
            return
        w, h = self.win_size()
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=self.bg)
        if IS_WINDOWS:
            win.attributes("-transparentcolor", TRANSPARENT)
        tk.Label(win, text="🐾", bg=self.bg,
                 font=("Segoe UI Emoji", 13)).pack()
        x = self.base_x + w // 2 + random.randint(-14, 14)
        y = self.base_y + h - 26 + random.randint(-4, 6)
        win.geometry(f"+{x}+{y}")
        self._paw_windows.append(win)

        def fade():
            if win in self._paw_windows:
                self._paw_windows.remove(win)
            try:
                win.destroy()
            except tk.TclError:
                pass
        self.root.after(4000, fade)

    def _walk_step(self):
        if not self.walking or self.dragging:
            self.walking = False
            return
        step = 4 if self.walk_target > self.base_x else -4
        if abs(self.walk_target - self.base_x) <= 4:
            self.walking = False
            self.facing_left = False
            self._update_puppy_image()
            self._apply_geometry()
            callback, self.walk_callback = self.walk_callback, None
            if callback:
                callback()
            elif random.random() < 0.4 and not self.fetching:
                self.say(random.choice(
                    ["Walk ho gayi! Ab wapas kaam. 🐾",
                     "Screen ka round laga liya. 😎",
                     "Thoda ghum liya, fresh feel ho raha hai!"]), seconds=3)
            return
        self.base_x += step
        if self._last_paw_x is None or abs(self.base_x - self._last_paw_x) >= 64:
            self._last_paw_x = self.base_x
            self._spawn_paw_print()
        self.bob_phase += 0.35
        self._apply_geometry(y_offset=int(abs(math.sin(self.bob_phase)) * -4))
        self.root.after(45, self._walk_step)

    # ------------------------------------------------------- crazy fun pack
    def set_costume(self, costume):
        if costume != "none" and self.data.get("costume") == costume:
            self.data["costume"] = "none"
            save_data(self.data)
            self._update_puppy_image()
            self.say("Sunglasses utaar diye! 😎\n"
                     "Phir pehnana ho toh menu se click kar dena.",
                     seconds=4)
            return
        unlock = dict((c, lvl) for c, _l, lvl in COSTUMES)[costume]
        level = level_of(self.data["xp"])
        if not self.demo and level < unlock:
            self.say(f"Ye costume Level {unlock} par unlock hoga! 🔒\n"
                     f"Abhi tum Level {level} par ho. Habits complete karo, "
                     "XP kamao! ⭐", seconds=5)
            return
        self.data["costume"] = costume
        save_data(self.data)
        self._update_puppy_image()
        self._particles("✨", 6)
        self._jump()
        self.say(COSTUME_LINES[costume], seconds=4)

    def start_fetch(self):
        if self.fetching or self.game_mode or self.hiding or self.walking:
            return
        self.sleeping = False
        if self.expanded:
            self._set_expanded(False)
        self.fetching = True
        self._fetch_origin = self.base_x
        sw = self.root.winfo_screenwidth()
        w, h = self.win_size()
        direction = -1 if self.base_x > sw // 2 else 1
        ball_x = max(30, min(sw - 70,
                             self.base_x + direction * random.randint(300, 480)))
        ground_y = self.base_y + h - 44
        start_x = self.base_x + w // 2
        # Ball window
        ball = tk.Toplevel(self.root)
        ball.overrideredirect(True)
        ball.attributes("-topmost", True)
        ball.configure(bg=self.bg)
        if IS_WINDOWS:
            ball.attributes("-transparentcolor", TRANSPARENT)
        tk.Label(ball, text="🎾", bg=self.bg,
                 font=("Segoe UI Emoji", 30)).pack()
        self._ball_window = ball
        self.say("Ball phenko, main laata hoon! 🎾", seconds=2)

        def throw(i=0, steps=18):
            if not ball.winfo_exists():
                return
            if i > steps:
                # Puppy ball ki taraf daudo
                self.root.after(250, lambda: self.start_walk(
                    target=ball_x - w // 2 + 20,
                    callback=self._fetch_caught))
                return
            t = i / steps
            x = int(start_x + (ball_x - start_x) * t)
            y = int(ground_y - math.sin(t * math.pi) * 130)
            ball.geometry(f"+{x}+{y}")
            self.root.after(36, throw, i + 1)

        throw()

    def _fetch_caught(self):
        if self._ball_window is not None:
            try:
                self._ball_window.destroy()
            except tk.TclError:
                pass
            self._ball_window = None
        self._particles("🎾", 3)
        self._jump()
        self.root.after(650, lambda: self.start_walk(
            target=self._fetch_origin, callback=self._fetch_done))

    def _fetch_done(self):
        self.fetching = False
        self.data["happiness"] = min(100, self.data["happiness"] + 10)
        self._particles("❤️", 6)
        self.celebrate("Ball le aaya! 🎾 Phir phenko, phir!\n"
                       "Best fetch player: main. (+8 XP)", xp=8)

    def start_hide_seek(self):
        if self.hiding or self.game_mode or self.fetching:
            return
        self.sleeping = False
        self.current_habit = None
        self._set_expanded(False)
        self.say("Main chhup raha hoon... dhoondho mujhe! 🙈\n"
                 "30 second hai tumhare paas!", seconds=3)
        self.hide_origin = (self.base_x, self.base_y)
        self.root.after(3200, self._do_hide)

    def _do_hide(self):
        if self.game_mode or self.fetching:
            return
        self.hiding = True
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = self.win_size()
        spot = random.choice(["left", "right", "bottom"])
        if spot == "left":
            self.base_x, self.base_y = -w + 72, random.randint(80, sh - h - 80)
        elif spot == "right":
            self.base_x, self.base_y = sw - 72, random.randint(80, sh - h - 80)
        else:
            self.base_x = random.randint(60, sw - w - 60)
            self.base_y = sh - 72
        self._apply_geometry()
        self._hide_timer = self.root.after(30000, self._hide_timeout)

    def _hide_timeout(self):
        if not self.hiding:
            return
        self.hiding = False
        self.base_x, self.base_y = self.hide_origin
        self._apply_geometry()
        self._jump()
        self.say("Main yahan tha! 😂 Agli baar pakka dhoondh lena.", seconds=4)

    def _found_puppy(self):
        self.hiding = False
        if self._hide_timer:
            self.root.after_cancel(self._hide_timer)
            self._hide_timer = None
        self.base_x, self.base_y = self.hide_origin
        self._apply_geometry()
        self.data["happiness"] = min(100, self.data["happiness"] + 10)
        self._particles("🎉", 7)
        self._dance()
        self.celebrate("Pakad liya! 🙈 Tum toh pro seeker ho bhai.\n"
                       "(+10 XP)", xp=10)

    def _prank_timer(self):
        if (not self.expanded and not self.game_mode and not self.sleeping
                and not self.current_habit and not self.hiding
                and not self.fetching and not self.away):
            self.do_prank()
        self.root.after((100 if self.demo else random.randint(2100, 3000)) * 1000,
                        self._prank_timer)

    def do_prank(self):
        if self.game_mode or self.hiding or self.fetching:
            return
        self.sleeping = False
        prank = random.choice(["cursor", "peek", "bug", "roast"])
        if prank == "cursor" and not self.walking:
            if self.expanded:
                self._set_expanded(False)
            try:
                cursor_x = self.root.winfo_pointerx()
            except tk.TclError:
                cursor_x = self.base_x
            self.start_walk(
                target=cursor_x - self.win_size()[0] // 2,
                callback=lambda: self.say(
                    "Cursor pakad liya! 🖱️ Ab kaam karo bhai.", seconds=3))
        elif prank == "peek" and not self.walking:
            if self.expanded:
                self._set_expanded(False)
            origin = (self.base_x, self.base_y)
            sw = self.root.winfo_screenwidth()
            self.peeking = True
            self.base_x = sw - 84
            self._apply_geometry()

            def back():
                self.peeking = False
                self.base_x, self.base_y = origin
                self._apply_geometry()
                self._jump()
                self.say("Boo! 👻 Dara diya na?", seconds=3)
            self.root.after(1900, back)
        elif prank == "bug":
            self._particles("🐛", 4)
            self._jump()
            self.say("Bhai, ek bug pakad liya maine! 🐛\n"
                     "Baaki tum dekh lo, main thak gaya.", seconds=4)
        else:
            self.say(random.choice(ROAST_LINES), seconds=5)

    def set_festival(self, festival):
        self.data["festival"] = festival
        save_data(self.data)
        if festival == "diwali":
            self._particles("🪔", 8)
            self._confetti(["🪔", "✨", "⭐"])
            self.say("Happy Diwali bhai! 🪔\n"
                     "Mithaas mein treats chalenge mujhe.", seconds=6)
        elif festival == "holi":
            self._confetti(["🎨", "🔴", "🟢", "🔵", "🟡"])
            self.say("Bura na mano, Holi hai! 🎨\n"
                     "Mere fur par rang mat lagana bas.", seconds=6)
        elif festival == "birthday":
            self.data["costume"] = "party"
            save_data(self.data)
            self._update_puppy_image()
            self._confetti(["🎉", "🎈", "🎂", "⭐"])
            self._dance()
            self.say("HAPPY BIRTHDAY BHAI! 🎂🎉\n"
                     "Party cap pehen li maine. Cake ka ek bite mera bhi!",
                     seconds=7, speak=True)
        else:
            self.say("Normal din mode. Kaam par dhyaan do bhai. 🐶", seconds=3)

    def _confetti(self, emojis, count=16):
        return

    def _fall_down(self, label, speed):
        try:
            y = int(label.place_info()["y"]) + speed
            if y > self.win_size()[1]:
                label.destroy()
                return
            label.place_configure(y=y)
        except (tk.TclError, KeyError, ValueError):
            return
        self.root.after(45, self._fall_down, label, speed)

    def set_birthday(self):
        value = simpledialog.askstring(
            "Birthday set karo",
            "Apna birthday likho (MM-DD format, jaise 08-15):",
            initialvalue=self.data.get("birthday", ""), parent=self.root)
        if not value:
            return
        value = value.strip()
        try:
            month, day = (int(p) for p in value.split("-"))
            datetime.date(2024, month, day)  # valid date check
        except (ValueError, TypeError):
            self.say("Format galat hai bhai. MM-DD likho, jaise 08-15. 🎂",
                     seconds=4)
            return
        self.data["birthday"] = f"{month:02d}-{day:02d}"
        save_data(self.data)
        self.say(f"Yaad kar liya! {self.data['birthday']} ko\n"
                 "sabse pehle main wish karunga. 🎂", seconds=5)
        self._check_birthday()

    def _check_birthday(self):
        birthday = self.data.get("birthday", "")
        today = datetime.date.today()
        if (birthday == today.strftime("%m-%d")
                and self.data.get("birthday_celebrated") != str(today.year)):
            self.data["birthday_celebrated"] = str(today.year)
            save_data(self.data)
            self.root.after(12000, lambda: self.set_festival("birthday"))

    # ------------------------------------------------------ AI dev dost pack
    def _make_window(self, title, width, height):
        win = tk.Toplevel(self.root)
        win.title(title)
        # Hamesha screen ke beech mein khule — corner mein aadha bahar nahi
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, (sw - width) // 2)
        y = max(0, (sh - height) // 2)
        win.geometry(f"{width}x{height}+{x}+{y}")
        win.configure(bg="#fff0f5")
        win.attributes("-topmost", True)
        # Puppy ko peeche karo taaki window uske upar saaf dikhe
        self.root.attributes("-topmost", False)
        win.lift()
        win.focus_force()
        return win

    # ---- chat
    def set_llm_key(self):
        """API key ek baar paste karo — sirf tumhare laptop par rahegi,
        zip/code mein kabhi nahi jayegi. Turant LLM chalu ho jayega."""
        import os
        key = simpledialog.askstring(
            "LLM API key set karo",
            "Apni Groq API key yahan paste karo:\n"
            "(key sirf tumhare laptop par save hogi, kahin share nahi hogi)",
            show="*", parent=self.root)
        if not key or not key.strip():
            return
        key = key.strip()
        if key.startswith("gsk_"):
            var, naam = "GROQ_API_KEY", "Groq"
        elif key.startswith("AIza"):
            var, naam = "GEMINI_API_KEY", "Gemini"
        elif key.startswith("sk-"):
            var, naam = "OPENAI_API_KEY", "OpenAI"
        else:
            var, naam = "GROQ_API_KEY", "Groq"
        os.environ[var] = key
        if IS_WINDOWS:
            try:
                subprocess.run(["setx", var, key], capture_output=True,
                               timeout=10)
            except Exception:
                pass
        self.say(f"🔑 {naam} key set ho gayi!\n"
                 "Ab chat ke jawab asli LLM se aayenge. Kuch poochh kar dekho!",
                 seconds=6, speak=True)

    def test_llm(self):
        """LLM key chal rahi hai ya nahi, saaf batao."""
        import os
        if not any(os.environ.get(v) for v in
                   ("GROQ_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY")):
            self.say("🔑 LLM key set hi nahi hai bhai.\n"
                     "Dev Dost tools se key set karo, phir test karo.",
                     seconds=6)
            return
        self.say("🧪 LLM test ho raha hai...\nEk second ruko bhai.",
                 seconds=4)

        def work():
            reply = llm_reply("Sirf 'LLM chal raha hai bhai' bolo.",
                              self.data["name"])
            if reply:
                msg = f"✅ LLM chal raha hai!\nJawab: {reply[:80]}"
            else:
                msg = ("❌ LLM jawab nahi de raha.\n"
                       f"Wajah: {LLM_LAST_ERROR[:90]}\n"
                       "Key dobara set karke dekho, internet check karo.")
            self.root.after(0, lambda: self.say(msg, seconds=8))

        threading.Thread(target=work, daemon=True).start()

    def open_chat(self):
        if self.chat_window is not None and self.chat_window.winfo_exists():
            self.chat_window.lift()
            self.chat_window.focus_force()
            self.chat_entry.focus_set()
            return
        win = self._make_window(f"💬 {self.data['name']} se chat", 440, 600)
        win.configure(highlightbackground="#ff8fab", highlightthickness=3)
        self.chat_window = win
        win.protocol("WM_DELETE_WINDOW", self._close_chat)
        # Header: gulabi patti, naam + online
        header = tk.Frame(win, bg="#ff8fab")
        header.pack(fill="x")
        tk.Label(header, text=f"🐶 {self.data['name']}",
                 font=("Segoe UI", 16, "bold"), bg="#ff8fab",
                 fg="#ffffff").pack(side="left", padx=(14, 6), pady=10)
        tk.Label(header,
                 text=f"● online  •  Level {level_of(self.data['xp'])}"
                      "  •  Dev Dost",
                 font=("Segoe UI", 10), bg="#ff8fab",
                 fg="#ffe5ec").pack(side="left", pady=12)
        # Neeche typing section pehle pack (gayab na ho)
        row = tk.Frame(win, bg="#ffffff")
        row.pack(side="bottom", fill="x", padx=10, pady=10)
        quick = tk.Frame(win, bg="#fff0f5")
        quick.pack(side="bottom", fill="x", padx=10, pady=(0, 2))
        for label in ("Joke", "Roast", "Motivate", "DSA", "Reel idea"):
            tk.Button(quick, text=label, font=("Segoe UI", 10),
                      bg="#ffe5ec", fg="#a4133c", relief="flat",
                      padx=10, pady=3, cursor="hand2",
                      activebackground="#ffc2d1",
                      command=lambda t=label: self._send_chat(t)
                      ).pack(side="left", padx=2)
        entry_wrap = tk.Frame(row, bg="#ffffff", highlightthickness=2,
                              highlightbackground="#ffc2d1",
                              highlightcolor="#ff8fab")
        entry_wrap.pack(side="left", fill="x", expand=True)
        self.chat_entry = tk.Entry(entry_wrap, font=("Segoe UI", 13),
                                   relief="flat", bg="#ffffff",
                                   fg="#590d22",
                                   insertbackground="#a4133c")
        self.chat_entry.pack(fill="x", padx=8, ipady=7)
        self.chat_entry.bind("<Return>", lambda e: self._send_chat())
        tk.Button(row, text="Bhejo ➤", font=("Segoe UI", 12, "bold"),
                  bg="#ff8fab", fg="#ffffff", relief="flat", padx=14,
                  pady=6, cursor="hand2", activebackground="#fb6f92",
                  command=self._send_chat).pack(side="left", padx=(8, 0))
        # Beech mein scroll hone wala bubble area
        area = tk.Frame(win, bg="#fff7fa")
        area.pack(fill="both", expand=True)
        self.chat_canvas = tk.Canvas(area, bg="#fff7fa",
                                     highlightthickness=0)
        scroll = tk.Scrollbar(area, orient="vertical",
                              command=self.chat_canvas.yview)
        self.chat_frame = tk.Frame(self.chat_canvas, bg="#fff7fa")
        self.chat_frame.bind(
            "<Configure>",
            lambda e: self.chat_canvas.configure(
                scrollregion=self.chat_canvas.bbox("all")))
        self._chat_frame_id = self.chat_canvas.create_window(
            (0, 0), window=self.chat_frame, anchor="nw", width=420)
        self.chat_canvas.bind(
            "<Configure>",
            lambda e: self.chat_canvas.itemconfigure(
                self._chat_frame_id, width=e.width))
        self.chat_canvas.configure(yscrollcommand=scroll.set)
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.chat_canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.chat_canvas.yview_scroll(
                -1 if e.delta > 0 else 1, "units")
            if self.chat_window is not None
            and self.chat_window.winfo_exists() else None)
        self._typing_bubble = None
        win.after(180, lambda: (win.lift(), win.focus_force(),
                                self.chat_entry.focus_set()))
        self._chat_say("puppy",
                       f"Hi bhai! Main {self.data['name']} hoon. 🐶\n"
                       "Kuch bhi poochho — Java, code, DSA, error, "
                       "placement. Sab samjhaunga!")

    def _close_chat(self):
        if self.chat_window is not None:
            self.chat_window.destroy()
        self.chat_window = None
        self.chat_frame = None
        self.chat_canvas = None
        if self.todo_window is None or not self.todo_window.winfo_exists():
            self.root.attributes("-topmost", True)
            self.root.lift()

    def _chat_say(self, who, text):
        """WhatsApp jaise bubble: tum right gulabi, puppy left safed."""
        if self.chat_frame is None or not self.chat_frame.winfo_exists():
            return None
        outer = tk.Frame(self.chat_frame, bg="#fff7fa")
        outer.pack(fill="x", padx=10, pady=4)
        if who == "user":
            bubble = tk.Label(outer, text=text, font=("Segoe UI", 12),
                              bg="#ff8fab", fg="#ffffff", justify="left",
                              wraplength=270, padx=12, pady=8,
                              anchor="w")
            bubble.pack(side="right")
        else:
            tk.Label(outer, text="🐶", font=("Segoe UI", 13),
                     bg="#fff7fa").pack(side="left", anchor="n",
                                         padx=(0, 4))
            bubble = tk.Label(outer, text=text, font=("Segoe UI", 12),
                              bg="#ffffff", fg="#590d22", justify="left",
                              wraplength=270, padx=12, pady=8,
                              anchor="w", relief="flat",
                              highlightthickness=1,
                              highlightbackground="#ffd6e0")
            bubble.pack(side="left")
        self.chat_frame.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)
        return outer


    def _send_chat(self, text=None):
        if text is None:
            text = self.chat_entry.get().strip()
            self.chat_entry.delete(0, "end")
        if not text:
            return
        self._chat_say("user", text)
        self._typing_bubble = self._chat_say(
            "puppy", "Puppy soch raha hai... 🐾")
        result = {}

        def work():
            reply = None
            low = text.lower()
            if not any(w in low for w in ABUSE_WORDS + WRONG_REQUESTS):
                reply = llm_reply(text, self.data["name"])
            if not reply:
                time.sleep(0.5)
                reply = puppy_reply(text, self.data["name"],
                                    level_of(self.data["xp"]),
                                    self.chat_context)
            result["reply"] = reply

        threading.Thread(target=work, daemon=True).start()

        def poll():
            if "reply" not in result:
                self.root.after(200, poll)
                return
            if (self._typing_bubble is not None
                    and self._typing_bubble.winfo_exists()):
                self._typing_bubble.destroy()
                self._typing_bubble = None
            self._chat_say("puppy", result["reply"])

        self.root.after(200, poll)
        # Chat karne par thoda XP (roz max 5)
        d = self.data
        if d["chat_xp_date"] != today_str():
            d["chat_xp_date"] = today_str()
            d["chat_xp_today"] = 0
        if d["chat_xp_today"] < 5:
            d["chat_xp_today"] += 1
            self.gain_xp(1)
            self._update_puppy_image()
        save_data(d)

    # ---- error detective
    def _read_clipboard(self):
        """Clipboard text padho — Windows par direct Win32 se (reliable)."""
        if IS_WINDOWS:
            try:
                import ctypes
                user32 = ctypes.windll.user32
                kernel32 = ctypes.windll.kernel32
                # 64-bit Windows par pointer katne se bachne ke liye
                # sahi return types zaroor set karo
                user32.GetClipboardData.restype = ctypes.c_void_p
                user32.GetClipboardData.argtypes = [ctypes.c_uint]
                kernel32.GlobalLock.restype = ctypes.c_void_p
                kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
                kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
                CF_UNICODETEXT = 13
                if user32.OpenClipboard(None):
                    try:
                        handle = user32.GetClipboardData(CF_UNICODETEXT)
                        if handle:
                            ptr = kernel32.GlobalLock(handle)
                            if ptr:
                                text = ctypes.wstring_at(ptr)
                                kernel32.GlobalUnlock(handle)
                                return text
                    finally:
                        user32.CloseClipboard()
            except Exception:
                pass
        try:
            return self.root.clipboard_get()
        except tk.TclError:
            return ""

    def _check_clipboard(self, force=False):
        if not self.data["error_detective"] or self.game_mode or self.hiding:
            return False
        text = self._read_clipboard()
        if not text or len(text) < 8 or len(text) > 20000:
            return False
        digest = hashlib.md5(text.encode("utf-8", "ignore")).hexdigest()
        if digest == self._last_clip_hash and not force:
            return False
        self._last_clip_hash = digest
        explained = explain_error(text)
        if explained:
            self._pending_error = explained
            self._maybe_show_error()
            return True
        return False

    def test_error_detective(self):
        """Sample error copy karke detective ko live test karo."""
        sample = ("Traceback (most recent call last):\n"
                  "  File \"main.py\", line 5, in <module>\n"
                  "TypeError: unsupported operand type(s) for +: "
                  "'int' and 'str'")
        self._last_clip_hash = ""
        self._pending_error = explain_error(sample)
        self.say("🕵️ Test shuru!\nEk sample TypeError copy kar diya hai. "
                 "Dekho, main pakadta hoon...", seconds=2)
        self.root.after(2400, self._maybe_show_error)

    def _maybe_show_error(self):
        if (self._pending_error and not self.current_habit
                and not self.expanded and not self.game_mode
                and not self.hiding and not self.fetching
                and not self.sleeping):
            title, _expl = self._pending_error
            self._beep()
            self.say(f"🕵️ Error dikha bhai!\n{title} lag raha hai. "
                     "Samjhaun kya hua?",
                     buttons=True,
                     button_labels=("🕵️ Samjhao!", "Ignore karo"),
                     button_commands=(self._explain_pending_error,
                                      self._ignore_error))

    def _explain_pending_error(self):
        if not self._pending_error:
            return
        title, explanation = self._pending_error
        self._pending_error = None
        self.open_chat()
        self._chat_say("puppy", f"🕵️ Error Detective report:\n"
                                f"{title}\n{explanation}")
        self._particles("🕵️", 4)
        self.celebrate("Error samjha diya! 🕵️\nAb fix karo, main dekhta hoon. (+5 XP)",
                       xp=5)

    def _ignore_error(self):
        self._pending_error = None
        self.say("Theek hai, ignore kar diya. 🐾\n"
                 "Phir error aaye toh bula lena.", seconds=3)

    # ---- github streak guard
    def set_github_user(self):
        user = simpledialog.askstring(
            "GitHub username",
            "Apna GitHub username likho (streak guard ke liye):",
            initialvalue=self.data["github_user"], parent=self.root)
        if user and user.strip():
            self.data["github_user"] = user.strip()
            save_data(self.data)
            self.say(f"Done! @{self.data['github_user']} ki streak\n"
                     "ab meri zimmedari hai. 🟩", seconds=4)
            self._check_github_async(manual=True)

    def set_git_repo(self):
        path = simpledialog.askstring(
            "Git repo folder",
            "Apne project folder ka path likho (jahan .git hai),\n"
            "jaise C:\\Users\\Navin\\project\n"
            "Local commit bhi streak mein gina jayega:",
            initialvalue=self.data.get("git_repo_path", ""),
            parent=self.root)
        if path and path.strip():
            self.data["git_repo_path"] = path.strip()
            save_data(self.data)
            self.say("Repo folder set ho gaya! 📁\n"
                     "Ab local commit bhi pakad lunga.", seconds=4)
            self._check_github_async(manual=True)

    def _local_commit_today(self):
        """Local git repo mein aaj ka commit hai? True/False/None."""
        path = self.data.get("git_repo_path", "").strip()
        if not path or not os.path.isdir(path):
            return None
        try:
            out = subprocess.run(
                ["git", "-C", path, "log", "--since=midnight",
                 "--oneline"],
                capture_output=True, text=True, timeout=8)
            if out.returncode != 0:
                return None
            return bool(out.stdout.strip())
        except (OSError, subprocess.TimeoutExpired):
            return None

    def _check_github_async(self, manual=False):
        user = self.data.get("github_user", "").strip()
        if manual:
            self.say("🟩 GitHub check kar raha hoon...\n"
                     f"@{user or '—'} + local repo dono dekhta hoon.",
                     seconds=3)

        def fetch():
            # 1) Local repo (private commit bhi pakda jata hai)
            local = self._local_commit_today()
            if local:
                self._github_queue.put((True, True, manual, "local repo"))
                return
            # 2) Contributions page (graph wala hara dabba)
            if user:
                try:
                    req = urllib.request.Request(
                        f"https://github.com/users/{user}/contributions",
                        headers={"User-Agent": "PuppyHabitPet"})
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        html = resp.read().decode("utf-8", "ignore")
                    result = contributions_today(html)
                    if result is not None:
                        self._github_queue.put(
                            (True, result, manual, "contributions graph"))
                        return
                except Exception:
                    pass
                # 3) Public events API (backup)
                try:
                    req = urllib.request.Request(
                        f"https://api.github.com/users/{user}/events/public",
                        headers={"User-Agent": "PuppyHabitPet",
                                 "Accept": "application/vnd.github+json"})
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        events = json.loads(resp.read().decode("utf-8"))
                    self._github_queue.put(
                        (True, github_commit_today(events), manual,
                         "public events"))
                    return
                except Exception:
                    pass
            if local is False:
                self._github_queue.put((True, False, manual, "local repo"))
            else:
                self._github_queue.put((False, False, manual, ""))

        threading.Thread(target=fetch, daemon=True).start()

    def _poll_github_queue(self):
        try:
            ok, committed, manual, source = self._github_queue.get_nowait()
        except queue.Empty:
            return
        if not ok:
            if manual:
                self.say("GitHub se connect nahi ho paya bhai. 🌐\n"
                         "Internet check karo, ya menu se apna git repo "
                         "folder set kar do — phir local commit pakad lunga.",
                         seconds=6)
            return
        today = today_str()
        if committed and self.data["commit_today_date"] != today:
            self.data["commit_today_date"] = today
            save_data(self.data)
            self._confetti(["🟩", "⭐", "🎉"])
            self._dance()
            self.celebrate(f"Commit ho gaya aaj ka! 🟩🔥\n"
                           f"({source} se pata chala) Streak safe! (+10 XP)",
                           xp=10)
        elif manual:
            if committed:
                self.say(f"Aaj ka commit ho chuka hai. 🟩\n"
                         f"({source} se confirm) Streak safe!", seconds=5)
            else:
                self.say("Aaj abhi tak commit nahi dikha bhai. 👀\n"
                         f"({source} check kiya) Ek chhota commit kar do, "
                         "graph hara rakho!", seconds=6)

    def _github_evening_reminder(self):
        now = datetime.datetime.now()
        today = today_str()
        if (now.hour >= 19
                and self.data["commit_today_date"] != today
                and self.data["commit_reminded_date"] != today
                and not self.current_habit and not self.expanded
                and not self.game_mode and not self.hiding
                and not self.sleeping and not self.away):
            self.data["commit_reminded_date"] = today
            save_data(self.data)
            self.say("🟩 Streak guard alert!\n"
                     "Shaam ho gayi, aaj commit nahi dikha. "
                     "Ek chhota commit kar do bhai!", seconds=7, speak=True)
            self._beep()

    # ---- nightly check-in (raat 9:30, 10 baje se pehle)
    def _night_checkin(self):
        now = datetime.datetime.now()
        if (now.hour == 21 and now.minute >= 30) or now.hour >= 22:
            if (self.data["last_night_checkin"] != today_str()
                    and not self.current_habit and not self.expanded
                    and not self.game_mode and not self.hiding
                    and not self.fetching and not self.sleeping
                    and not self.away):
                self.data["last_night_checkin"] = today_str()
                save_data(self.data)
                self._beep()
                self.say("🌙 Raat ka check-in, bhai!\n"
                         "Aaj DSA question solve kiya? "
                         "GitHub par commit kiya ya nahi?",
                         buttons=True,
                         button_labels=("✅ Haan, dono kiya!",
                                        "😅 Abhi nahi"),
                         button_commands=(self._night_checkin_yes,
                                          self._night_checkin_no),
                         speak=True)

    def _night_checkin_yes(self):
        self._confetti(["⭐", "🟩", "🎉"])
        self._dance()
        self.celebrate("Shabash bhai! DSA + commit dono done. 🔥\n"
                       "Yahi consistency tumhe AI Engineer banayegi. (+15 XP)",
                       xp=15)

    def _night_checkin_no(self):
        topic, question, _hint = daily_pick(DSA_BANK)
        self.say(f"Koi baat nahi, abhi time hai! 💪\n"
                 f"Ek DSA ({topic}): {question}\n"
                 "Phir ek chhota commit — bas 20 minute.",
                 buttons=True,
                 button_labels=("🧠 Hint do", "Kal pakka 👍"),
                 button_commands=(
                     lambda: self.say(f"💡 Hint\n{_hint}", seconds=7),
                     lambda: self.say("Kal pakka, main yaad dilaunga. 🌙",
                                      seconds=3)))

    # ---- distraction guard
    def _active_window_title(self):
        if not IS_WINDOWS:
            return ""
        try:
            import ctypes
            ctypes.windll.user32.GetForegroundWindow.restype = ctypes.c_void_p
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            length = ctypes.windll.user32.GetWindowTextLengthW(
                ctypes.c_void_p(hwnd))
            buf = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(
                ctypes.c_void_p(hwnd), buf, length + 1)
            return buf.value
        except Exception:
            return ""

    def _check_distraction(self):
        if not self.focus_end:
            return
        title = self._active_window_title()
        if not is_distraction_title(title):
            return
        now = time.time()
        if now - self._last_distraction_warn < 120:
            return
        self._last_distraction_warn = now
        self._shake()
        self._beep()
        self.say("👀 Focus, bhai. Focus!\n"
                 "Focus mode mein ye khula hai? Timer chal raha hai, "
                 "wapas kaam par!", seconds=6, speak=True)

    # ---- daily DSA + reel idea
    def _daily_card_maybe(self):
        if (datetime.datetime.now().hour >= 6
                and self.data["last_daily_card"] != today_str()
                and not self.current_habit and not self.game_mode):
            self.show_daily_card()

    def show_daily_card(self, force=False):
        self.data["last_daily_card"] = today_str()
        save_data(self.data)
        self.show_concept()

    def show_concept(self):
        """Har click par naya mind-blowing DSA/tech concept,
        interactive buttons ke saath. Ek hi session mein repeat nahi."""
        seen = getattr(self, "_seen_concepts", None)
        if seen is None:
            seen = self._seen_concepts = set()
        pool = [c for c in CONCEPT_BANK if c[0] not in seen]
        if not pool:
            seen.clear()
            pool = list(CONCEPT_BANK)
        title, cat, exp, ex = random.choice(pool)
        seen.add(title)
        self.say(f"🤯 {title} ({cat})\n{exp}",
                 buttons=True,
                 button_labels=("📌 Example do", "🔁 Ek aur concept"),
                 button_commands=(
                     lambda ex=ex, t=title: self.say(
                         f"📌 {t} — example\n{ex}", buttons=True,
                         button_labels=("🔁 Ek aur concept",
                                        "Samajh gaya 👍"),
                         button_commands=(
                             self.show_concept,
                             lambda: self.say(
                                 "Shabash bhai! Ek concept pakka. 🚀",
                                 seconds=3))),
                     self.show_concept))

    # ---- todo manager
    def add_todo_dialog(self):
        text = simpledialog.askstring(
            "Todo add karo", "Kya kaam yaad dilana hai?",
            parent=self.root)
        if text and text.strip():
            self.add_todo(text.strip())

    def add_todo(self, text):
        self.data["todos"].append(
            {"id": int(time.time() * 1000), "text": text, "done": False})
        save_data(self.data)
        self._refresh_todo_window()
        self.say(f"Todo note kar liya! 📝\n'{text}' — main yaad dilaunga.",
                 seconds=4)

    def open_todos(self):
        if self.todo_window is not None and self.todo_window.winfo_exists():
            self.todo_window.lift()
            self._refresh_todo_window()
            return
        win = self._make_window("📝 Todo list", 400, 500)
        self.todo_window = win
        win.protocol("WM_DELETE_WINDOW", self._close_todos)
        tk.Label(win, text="📝 Tumhare todos — puppy guard kar raha hai",
                 font=("Segoe UI", 12, "bold"), bg="#ff8fab", fg="#ffffff",
                 pady=8).pack(fill="x")
        row = tk.Frame(win, bg="#fff0f5")
        row.pack(side="bottom", fill="x", padx=8, pady=8)
        self.todo_frame = tk.Frame(win, bg="#fff7fa")
        self.todo_frame.pack(fill="both", expand=True, padx=10, pady=8)
        self.todo_entry = tk.Entry(row, font=("Segoe UI", 11), relief="flat",
                                   bg="#ffffff", fg="#590d22")
        self.todo_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.todo_entry.bind("<Return>", lambda e: self._add_todo_from_entry())
        tk.Button(row, text="Add ➕", font=("Segoe UI", 11, "bold"),
                  bg="#ff8fab", fg="#ffffff", relief="flat", padx=12,
                  cursor="hand2",
                  command=self._add_todo_from_entry).pack(side="left", padx=6)
        self._refresh_todo_window()

    def _close_todos(self):
        if self.todo_window is not None:
            self.todo_window.destroy()
        self.todo_window = None
        if self.chat_window is None or not self.chat_window.winfo_exists():
            self.root.attributes("-topmost", True)
            self.root.lift()

    def _add_todo_from_entry(self):
        text = self.todo_entry.get().strip()
        if text:
            self.todo_entry.delete(0, "end")
            self.add_todo(text)

    def _refresh_todo_window(self):
        if self.todo_window is None or not self.todo_window.winfo_exists():
            return
        for widget in self.todo_frame.winfo_children():
            widget.destroy()
        pending = [t for t in self.data["todos"] if not t["done"]]
        if not pending:
            tk.Label(self.todo_frame,
                     text="Koi todo nahi hai. 🎉\nPuppy khush hai, tum bhi relax karo.",
                     font=("Segoe UI", 11), bg="#fff7fa", fg="#590d22",
                     pady=20).pack()
            return
        for todo in pending:
            row = tk.Frame(self.todo_frame, bg="#fff7fa")
            row.pack(fill="x", pady=3)
            tk.Button(row, text="✓", font=("Segoe UI", 11, "bold"),
                      bg="#ff8fab", fg="#ffffff", relief="flat", width=3,
                      cursor="hand2",
                      command=lambda tid=todo["id"]: self._complete_todo(tid)
                      ).pack(side="left", padx=4)
            tk.Label(row, text=todo["text"], font=("Segoe UI", 11),
                     bg="#fff7fa", fg="#590d22", anchor="w",
                     wraplength=290, justify="left").pack(side="left", fill="x")

    def _complete_todo(self, todo_id):
        for todo in self.data["todos"]:
            if todo["id"] == todo_id and not todo["done"]:
                todo["done"] = True
                self.data["todos"] = [t for t in self.data["todos"]
                                       if not t["done"]]
                save_data(self.data)
                self._refresh_todo_window()
                # Kaam pura = puppy ko khana
                self.data["hunger"] = max(0, self.data["hunger"] - 25)
                self.data["happiness"] = min(100, self.data["happiness"] + 8)
                self._particles("🍪", 6)
                self._jump()
                if not self.data["todos"]:
                    self.celebrate(
                        "🎉 Bhai, teri todo list khatm ho gayi!\n"
                        "Aaj tu bahut badhiya kiya, sab kaam pura! "
                        "Mujhe khana bhi mil gaya. (+10 XP)", xp=10)
                else:
                    self.celebrate(f"Todo complete: {todo['text']} ✅\n"
                                   "Mujhe khana mil gaya, thank you! (+10 XP)",
                                   xp=10)
                return

    def _todo_reminder_check(self):
        pending = [t for t in self.data["todos"] if not t["done"]]
        if (pending and time.time() >= self._next_todo_remind
                and not self.current_habit and not self.expanded
                and not self.game_mode and not self.hiding
                and not self.fetching and not self.sleeping
                and not self.away):
            self._todo_rotate = getattr(self, "_todo_rotate", 0)
            todo = pending[self._todo_rotate % len(pending)]
            self._todo_rotate += 1
            self._next_todo_remind = time.time() + 30 * 60
            baaki = "\n".join(f"• {t['text']}" for t in pending[:4])
            self.say(f"📝 Bhai, todo yaad hai na?\n"
                     f"'{todo['text']}' kiya kya?\n{baaki}",
                     buttons=True,
                     button_labels=("✅ Ho gaya!", "⏰ Baad mein"),
                     button_commands=(
                         lambda tid=todo["id"]: self._complete_todo(tid),
                         lambda: self.say(
                             "Theek hai, thodi der baad phir yaad dilaunga. 🐾",
                             seconds=3)))

    # ------------------------------------------------------------ pet care
    def feed(self):
        if self.game_mode:
            return
        self.sleeping = False
        d = self.data
        d["treats_fed"] += 1
        d["hunger"] = max(0, d["hunger"] - 35)
        d["happiness"] = min(100, d["happiness"] + 8)
        self._particles("❤️", 6)
        self._jump()
        self.celebrate(f"{random.choice(FEED_LINES)}\n"
                       f"Total treats: {d['treats_fed']} 🍪 (+5 XP)", xp=5)

    def pet(self):
        if self.hiding:
            self._found_puppy()
            return
        if self.sleeping:
            self.sleeping = False
            self.say("*yawn* Jaag gaya! Kya hua bhai? 🐶", seconds=3)
            return
        self.data["happiness"] = min(100, self.data["happiness"] + 2)
        save_data(self.data)
        self._particles("❤️", 4)
        if not self.current_habit and not self.game_mode:
            self.say(random.choice(PET_LINES), seconds=3)

    def _hunger_check(self):
        self.data["hunger"] = min(100, self.data["hunger"] + 3)
        save_data(self.data)
        if (self.data["hunger"] >= 80 and not self.current_habit
                and not self.sleeping and not self.game_mode):
            self.say("Bhai, bahut bhookh lagi hai 🥺\n"
                     "Double-click karke treat do na! 🍪", seconds=6, speak=True)
        self.root.after(5 * 60 * 1000, self._hunger_check)

    def toggle_sleep(self):
        self.sleeping = not self.sleeping
        if self.sleeping:
            self.current_habit = None
            self.walking = False
            self.say("😴 Good night bhai... reminders pause.\n"
                     "Jaagana ho toh click karna.", seconds=4)
            self.root.after(4500, self._zzz)
        else:
            self.say("Jaag gaya! Fresh hoon, chalo kaam karein. 🐶", seconds=3)

    def _zzz(self):
        if self.sleeping and not self.away:
            self._particles("💤", 2)
            self.root.after(20000, self._zzz)

    def rename(self):
        name = simpledialog.askstring(
            "Puppy ka naam", "Puppy ko kya naam dun? (jaise: Bruno, Moti, Byte)",
            initialvalue=self.data["name"], parent=self.root)
        if name and name.strip():
            self.data["name"] = name.strip()[:20]
            save_data(self.data)
            self._particles("❤️", 6)
            self.say(f"Mera naya naam: {self.data['name']}! 🐶\n"
                     "Bahut badhiya naam hai bhai.", seconds=4)

    def set_size(self, size):
        if size == self.data["size"]:
            return
        old_w, old_h = self.win_size()
        self.data["size"] = size
        save_data(self.data)
        self._update_puppy_image()
        new_w, new_h = self.win_size()
        self.base_x += old_w - new_w
        self.base_y += old_h - new_h
        self._apply_geometry()
        self._jump()

    def show_stats(self):
        d = self.data
        xp_in_level = d["xp"] % 100
        bar = "●" * (xp_in_level // 10) + "○" * (10 - xp_in_level // 10)
        mood = ("😍 Bahut khush" if d["happiness"] >= 80 else
                "😊 Khush" if d["happiness"] >= 50 else "🥺 Thoda udaas")
        belly = ("🍗 Pet bhara" if d["hunger"] < 40 else
                 "🍪 Thodi bhookh" if d["hunger"] < 80 else "😫 Bahut bhooka!")
        unlocked = [label for aid, label, _ in ACHIEVEMENTS
                    if aid in d["achievements"]]
        title = ("🦸 Hero Puppy" if level_of(d["xp"]) >= 10 else
                 "✨ Star Puppy" if level_of(d["xp"]) >= 5 else "🐶 Puppy")
        costume_label = dict((c, l) for c, l, _ in COSTUMES).get(
            self.effective_costume(), "🐶 Normal look")
        self.say(
            f"{title} {d['name']} — Level {level_of(d['xp'])}  [{bar}] {xp_in_level}/100 XP\n"
            f"🎩 Look: {costume_label}\n"
            f"{mood} ({d['happiness']}%) • {belly}\n"
            f"⭐ Aaj habits: {d['habits_today']} • 💧 Paani: {d['water_today']}/8\n"
            f"🔥 Streak: {d['streak']} din • 🍪 Treats: {d['treats_fed']} • "
            f"🎯 Focus: {d['focus_done']}\n"
            f"🏆 Achievements ({len(unlocked)}/{len(ACHIEVEMENTS)}): "
            + (", ".join(unlocked[-3:]) if unlocked else "abhi koi nahi, shuru karo!"),
            seconds=9)
        self.root.attributes("-topmost", True)
        self.root.lift()

    def _chatter(self):
        if (self.data["chatter"] and not self.expanded and not self.game_mode
                and not self.sleeping and not self.current_habit
                and not self.walking and not self.away):
            self.say(random.choice(CHATTER_LINES), seconds=6)
        self.root.after((90 if self.demo else random.randint(1200, 1800)) * 1000,
                        self._chatter)

    # ----------------------------------------------------------- animation
    def _particles(self, emoji, count=5):
        """Band hai: message ke saath kaale hearts nahi aayenge,
        sirf saaf message dikhega."""
        return

    # ------------------------------------------------------ AI dev dost pack

    # ---- chat


    # ---- error detective

    # ---- github streak guard

    # ---- nightly check-in (raat 9:30, 10 baje se pehle)

    # ---- distraction guard

    # ---- daily DSA + reel idea

    # ---- todo manager

    # ------------------------------------------------------------ pet care

    # ----------------------------------------------------------- animation

    def _float_up(self, label, distance, done=0):
        if done >= distance:
            label.destroy()
            return
        try:
            info = label.place_info()
            sway = int(math.sin(done / 9) * 2)
            label.place_configure(x=int(info["x"]) + sway,
                                  y=int(info["y"]) - 3)
        except (tk.TclError, KeyError, ValueError):
            return
        self.root.after(36, self._float_up, label, distance, done + 3)

    def _jump(self):
        steps = 18

        def step(i=0):
            if self.dragging or i > steps:
                if not self.dragging:
                    self._apply_geometry()
                return
            # pehle halka crouch, phir smooth jump
            if i < 3:
                offset = i * 2
            else:
                offset = -int(math.sin((i - 3) / (steps - 3) * math.pi) * 24)
            self._apply_geometry(y_offset=offset)
            self.root.after(22, step, i + 1)
        step()

    def _dance(self):
        def step(i=0):
            if self.dragging or i > 28:
                if not self.dragging:
                    self._apply_geometry()
                return
            self._apply_geometry(x_offset=int(math.sin(i * 0.85) * 8),
                                 y_offset=-abs(int(math.sin(i * 0.85) * 11)))
            self.root.after(42, step, i + 1)
        step()

    def _bob(self):
        if not self.dragging and not self.expanded and not self.walking \
                and not self.game_mode:
            self.bob_phase += 0.06 if self.sleeping else 0.12
            amp = 2 if self.sleeping else 3
            self._apply_geometry(y_offset=int(math.sin(self.bob_phase) * amp))
        self.root.after(70, self._bob)

    def _cursor_follow(self):
        """Puppy halka sa cursor ki taraf jhukta hai, jaise dekh raha ho."""
        if not self.expanded and not self.game_mode and not self.dragging:
            try:
                px = self.root.winfo_pointerx()
                center = self.base_x + self.win_size()[0] // 2
                pad = max(-8, min(8, (px - center) // 90))
                if abs(pad - self._last_padx) >= 2:
                    self._last_padx = pad
                    self.puppy.pack_configure(
                        padx=(max(0, pad), max(0, -pad)))
                    self._place_costume()
            except tk.TclError:
                pass
        self.root.after(600, self._cursor_follow)

    # -------------------------------------------------------------- dragging
    def _drag_start(self, event):
        self.dragging = True
        self.moved = False
        self.walking = False
        self._drag_dx = event.x_root - self.base_x
        self._drag_dy = event.y_root - self.base_y

    def _drag_move(self, event):
        if self.hiding:
            return
        nx = event.x_root - self._drag_dx
        ny = event.y_root - self._drag_dy
        if abs(nx - self.base_x) + abs(ny - self.base_y) > 6:
            self.moved = True
        self.base_x, self.base_y = nx, ny
        self._clamp_on_screen()
        self._apply_geometry()

    def _drag_end(self, event):
        self.dragging = False
        if not self.moved:
            self.pet()

    def _show_menu(self, event):
        level = level_of(self.data["xp"])
        for i, (costume, label, unlock) in enumerate(COSTUMES):
            mark = "✓ " if self.data.get("costume") == costume else ""
            lock = "" if (self.demo or level >= unlock) else f"  🔒 Lv{unlock}"
            self.costume_menu.entryconfigure(i, label=f"{mark}{label}{lock}")
        # Menu puppy ke UPAR khulega, peeche kabhi nahi
        self.menu_open = True
        self._menu_opened_at = time.time()
        self.root.attributes("-topmost", False)
        self.menu.update_idletasks()
        menu_h = self.menu.winfo_reqheight()
        menu_w = self.menu.winfo_reqwidth()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max(4, min(event.x_root, screen_w - menu_w - 4))
        y = event.y_root - menu_h
        if y < 4:
            y = min(event.y_root, screen_h - menu_h - 4)
        self.menu.tk_popup(x, max(4, y))
        # Menu band hote hi puppy pakka wapas sabse upar —
        # peeche chhup kar gayab kabhi nahi hoga
        self.root.after(300, self._menu_done)

    def _menu_done(self):
        self.menu_open = False
        try:
            self.root.attributes("-topmost", True)
            self.root.lift()
        except tk.TclError:
            pass

    def quit(self):
        save_data(self.data)
        self.game_mode = False
        self.say(f"Bye bhai! {self.data['name']} kal phir milega. 💧🐶", seconds=2)
        self.root.after(1600, self.root.destroy)

    def run(self):
        self.root.mainloop()


_instance_lock = None


def main():
    global _instance_lock
    # Ek hi puppy chalega — dusra khula toh dono overlap karke
    # messages ek dusre ke upar dikhne lagte hain
    import socket
    _instance_lock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        _instance_lock.bind(("127.0.0.1", 49321))
        _instance_lock.listen(1)
    except OSError:
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo(
            "Puppy Habit Pet",
            "Puppy pehle se chal raha hai bhai! 🐶\n"
            "Screen ke corner mein dekho.\n\n"
            "Agar do puppy dikh rahe hain, purane wale par right-click "
            "karke 'Bye puppy' choose karo, phir dobara chalao.")
        root.destroy()
        return
    parser = argparse.ArgumentParser(description="Puppy Habit Pet")
    parser.add_argument("--demo", action="store_true",
                        help="har 25 second mein reminder (testing ke liye)")
    args = parser.parse_args()
    PuppyPet(demo=args.demo).run()


if __name__ == "__main__":
    main()
