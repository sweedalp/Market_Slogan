# 📖 Marketing Slogan Generator — Complete Project Explanation

---

## 1. THE BIG PICTURE — What is this project?

```
You (Browser)
    │  type: product, audience, tone
    │  click: Generate
    ▼
Frontend (index.html)   ← what you SEE in the browser
    │  sends data via HTTP POST
    ▼
Backend (app.py / Flask)  ← Python web server running on your laptop
    │  picks prompt template
    │  fills in your variables
    │  sends filled prompt
    ▼
Azure OpenAI (gpt-4.1)  ← Microsoft's AI cloud server
    │  reads the prompt
    │  generates 3 slogans
    ▼
Backend receives reply
    │  sends slogans back as JSON
    ▼
Frontend displays slogans on screen
```

---

## 2. THE FILES — What each file does

```
Market_Slogan/
│
├── prompt_library.py   ← Defines the 3 prompt templates (the "brain")
├── app.py              ← Flask web server (the "middleman")
├── slogan_generator.py ← Standalone CLI script (no browser, runs in terminal)
├── .env                ← Stores your secret Azure credentials
├── .env.example        ← Template showing what .env should look like
├── requirements.txt    ← List of Python packages needed
│
└── templates/
    └── index.html      ← The webpage (what you see in the browser)
```

---

## 3. FILE 1: `prompt_library.py` — The Prompt Templates

### What is a prompt template?

Think of it like a **form letter** with blank spaces:

```
"Generate slogans for ___[product]___
 targeting ___[audience]___
 with a ___[tone]___ tone."
```

Instead of rewriting the whole instruction every time, you fill in the blanks.

---

### The `PromptTemplate` Class

```python
class PromptTemplate:
    def __init__(self, name, description, system_prompt, user_prompt):
        self.name = name
        self.description = description
        self.system_prompt = system_prompt   # tells AI WHO it is
        self.user_prompt = user_prompt       # tells AI WHAT to do
```

**What is a class?**
A class is a **blueprint**. Like a cookie cutter — you define the shape once,
then stamp out as many cookies (objects) as you want.
Here we stamp out 3 templates: Professional, Friendly, Bold.

Each template object stores 4 things:

| Attribute | What it holds |
|---|---|
| `name` | Short label like `"Professional Slogan"` |
| `description` | One-line description of what it produces |
| `system_prompt` | Tells the AI what ROLE to play |
| `user_prompt` | Tells the AI what TASK to do (with `{placeholders}`) |

---

### The `build_user_message()` Method

```python
def build_user_message(self, product, audience, tone):
    return self.user_prompt.format(
        product=product,
        audience=audience,
        tone=tone
    )
```

**What does `.format()` do?**
It replaces `{product}`, `{audience}`, `{tone}` in the template string
with real values you provide.

**Example:**

```
BEFORE (template):   "Generate slogans for {product} targeting {audience}"
                                            ↓               ↓
YOU PROVIDE:         product="EcoBrew"      audience="millennials"
                                            ↓               ↓
AFTER (filled):      "Generate slogans for EcoBrew targeting millennials"
```

---

### The 3 Templates

| Template | `system_prompt` (Role) | Key Constraints |
|---|---|---|
| **Professional** | "You are an experienced marketing copywriter..." | Max 10 words, no `!`, focus on trust |
| **Friendly** | "You are a creative copywriter known for fun..." | Max 8 words, simple language, warm |
| **Bold** | "You are a dynamic advertising copywriter..." | Max 7 words, action verbs, energetic |

---

### The `PROMPT_LIBRARY` Dictionary

```python
PROMPT_LIBRARY = {
    "professional": template_professional,
    "friendly":     template_friendly,
    "bold":         template_bold,
}
```

A **dictionary** is like a labeled drawer:
- Pull out drawer `"professional"` → get the Professional template
- Pull out drawer `"friendly"` → get the Friendly template
- Pull out drawer `"bold"` → get the Bold template

---

## 4. FILE 2: `app.py` — The Flask Web Server

### What is Flask?

Flask is a Python library that turns your Python script into a **web server**.
It listens for requests from a browser and sends back responses.
Without Flask, your Python code can't talk to a browser.

---

### Imports Explained

```python
from flask import Flask, render_template, request, jsonify
from openai import AzureOpenAI
from dotenv import load_dotenv
from prompt_library import PROMPT_LIBRARY
```

| Import | Purpose |
|---|---|
| `Flask` | The web framework itself |
| `render_template` | Loads and sends the HTML file to browser |
| `request` | Reads data sent FROM the browser |
| `jsonify` | Converts Python dict → JSON to send back to browser |
| `AzureOpenAI` | Official Microsoft/OpenAI Python package |
| `load_dotenv` | Reads your `.env` file so Python can see the keys |
| `PROMPT_LIBRARY` | Your 3 templates from `prompt_library.py` |

---

### Loading Credentials

```python
load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-12-01-preview",
)
```

**What is happening here?**

1. `load_dotenv()` — reads the `.env` file and loads all 3 Azure values into memory
2. `os.getenv("AZURE_OPENAI_API_KEY")` — fetches the value from memory
3. `AzureOpenAI(...)` — creates a **connection object** to Microsoft's Azure AI server.
   Think of it like dialing a phone number — you are now connected and ready to send prompts.

---

### Route 1: The Home Page `@app.route("/")`

```python
@app.route("/")
def index():
    templates_info = {
        key: {"name": t.name, "description": t.description}
        for key, t in PROMPT_LIBRARY.items()
    }
    return render_template("index.html", templates=templates_info)
```

**What is a route?**
A route is a **web address rule**.
When your browser visits `http://127.0.0.1:5000/`, Flask runs the `index()` function.

**What does it do?**
1. Builds a simple dictionary of template names and descriptions
2. Sends `index.html` to your browser, **injecting** the template info
   so the HTML can display the 3 template buttons dynamically

---

### Route 2: The Generate Endpoint `@app.route("/generate")`

```python
@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()

    product      = data.get("product", "").strip()
    audience     = data.get("audience", "").strip()
    tone         = data.get("tone", "").strip()
    template_key = data.get("template", "professional")
```

**What is POST?**
There are two main ways a browser talks to a server:

| Method | Purpose | Example |
|---|---|---|
| **GET** | "Give me a page" | Typing a URL and pressing Enter |
| **POST** | "Here is data, process it" | Clicking the Generate button |

When you click "Generate", the browser sends a **POST request** with
your product/audience/tone data. Flask receives it, and `request.get_json()` unpacks it.

---

### Filling the Template and Calling Azure

```python
template = PROMPT_LIBRARY[template_key]
user_message = template.build_user_message(
    product=product, audience=audience, tone=tone
)
```

Picks the correct template (e.g. `"bold"`) and fills in the blanks.

---

```python
response = client.chat.completions.create(
    model=DEPLOYMENT_NAME,
    messages=[
        {"role": "system", "content": template.system_prompt},
        {"role": "user",   "content": user_message},
    ],
    temperature=0.8,
    max_tokens=300,
)
result = response.choices[0].message.content.strip()
```

**This is the actual Azure OpenAI API call. Breaking it down:**

| Parameter | What it means |
|---|---|
| `model` | Which AI deployment to use (`gpt-4.1`) |
| `messages` | The conversation — `system` sets the role, `user` gives the task |
| `temperature=0.8` | How creative the AI is. `0` = robotic & predictable, `1` = very creative |
| `max_tokens=300` | Maximum length of response (1 token ≈ 1 word) |
| `response.choices[0].message.content` | The AI's reply text |

---

### Sending the Result Back

```python
return jsonify({
    "slogans": result,
    "template_name": template.name,
    "system_prompt": template.system_prompt,
    "user_prompt": user_message,
})
```

Sends the result back to the browser as **JSON**.
JSON is a text format that both Python and JavaScript can read.
It looks like:

```json
{
  "slogans": "1. Run Bold.\n2. Push Limits.\n3. Own Every Mile.",
  "template_name": "Bold Slogan",
  "system_prompt": "You are a dynamic advertising copywriter...",
  "user_prompt": "Generate 3 bold slogans for Nike Shoes..."
}
```

---

## 5. FILE 3: `templates/index.html` — The Frontend

The frontend has **3 layers** working together:

---

### Layer 1: HTML — The Structure (the skeleton)

Defines what elements exist on the page:
- 3 template buttons (Professional / Friendly / Bold)
- 3 input fields (product, audience, tone)
- Generate button
- Results area (hidden until AI replies)
- Prompt preview collapsible section

---

### Layer 2: CSS — The Styling (the skin)

Makes it look good:
- Dark gradient purple/blue background
- Glassmorphism card effect (`backdrop-filter: blur`)
- Gradient text for the title
- Smooth fade-in animation when results appear

---

### Layer 3: JavaScript — The Behaviour (the muscle)

Makes it interactive. The most important function:

```javascript
async function generate() {
    // 1. Read what the user typed
    const product  = document.getElementById('product').value;
    const audience = document.getElementById('audience').value;
    const tone     = document.getElementById('tone').value;
    const template = document.getElementById('selectedTemplate').value;

    // 2. Send it to the Flask backend (POST to /generate)
    const response = await fetch('/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product, audience, tone, template }),
    });

    // 3. Wait for and unpack the JSON reply
    const data = await response.json();

    // 4. Display the slogans on screen
    displaySlogans(data.slogans);
}
```

**`async/await` explained:**
Calling the AI takes 1–3 seconds. JavaScript uses `async/await` to
**wait patiently** for the response without freezing the whole page.
That is what the spinner animation is for — the page stays alive while waiting.

**`fetch()`** is the JavaScript function that sends HTTP requests.
It is the JavaScript equivalent of Python's `requests.post()`.

---

## 6. THE `.env` FILE — Security

```
AZURE_OPENAI_API_KEY=BRA3rX5nb...
AZURE_OPENAI_ENDPOINT=https://ruthv-mk14bf4j-eastus2.openai.azure.com/
AZURE_DEPLOYMENT_NAME=gpt-4.1
```

**Why a `.env` file?**

| ❌ Wrong way | ✅ Right way |
|---|---|
| `api_key = "BRA3rX5nb..."` hardcoded in Python | Store in `.env`, read with `os.getenv()` |
| Anyone who sees your code gets your key | Key stays hidden, never in code |
| If pushed to GitHub, your Azure account gets compromised | `.env` is kept local, never uploaded |

`load_dotenv()` reads the `.env` file safely at runtime and loads
all values into the system's environment variables.

---

## 7. THE COMPLETE FLOW — One Full Request, Step by Step

```
① You type: product="Nike Shoes", audience="runners", tone="bold"
   You select: Bold template
   You click: Generate

② JavaScript (index.html) collects the form values and sends:
   POST /generate
   Body: { "product": "Nike Shoes", "audience": "runners",
           "tone": "bold", "template": "bold" }

③ Flask (app.py) receives the POST request
   → picks PROMPT_LIBRARY["bold"]   (the Bold template)
   → calls template.build_user_message("Nike Shoes", "runners", "bold")
   → fills {product}, {audience}, {tone} placeholders
   → creates the final ready-to-send prompt text

④ Flask sends the prompt to Azure OpenAI:
   system : "You are a dynamic advertising copywriter..."
   user   : "Generate 3 bold slogans for Nike Shoes targeting runners..."
   (travels over the internet to Microsoft's data center in East US 2)

⑤ Azure gpt-4.1 reads the prompt
   → generates 3 slogans
   → sends the text back to Flask

⑥ Flask receives the AI's reply
   → wraps it in JSON: { "slogans": "1. Run Bold...\n2. ..." }
   → sends JSON back to browser

⑦ JavaScript receives the JSON
   → parses the 3 slogans out of the text
   → creates slogan cards on the page
   → shows them with a fade-in animation
   → adds a "Copy" button to each slogan

⑧ You see the 3 slogans on screen ✅
```

---

## 8. WHAT HAPPENS INSIDE THE AI (Prompt Anatomy)

Every call to Azure OpenAI contains two messages:

```
┌──────────────────────────────────────────────────────────────┐
│  SYSTEM MESSAGE  (sets WHO the AI is)                        │
│                                                              │
│  "You are a dynamic advertising copywriter who creates       │
│   bold, punchy, and energetic slogans..."                    │
└──────────────────────────────────────────────────────────────┘
                          +
┌──────────────────────────────────────────────────────────────┐
│  USER MESSAGE  (gives the TASK + CONSTRAINTS + your data)    │
│                                                              │
│  "Generate 3 bold marketing slogans for:                     │
│     Product  : Nike Shoes                                    │
│     Audience : marathon runners aged 20-35                   │
│     Tone     : bold and motivational                         │
│                                                              │
│   Constraints:                                               │
│     - Max 7 words per slogan                                 │
│     - Use strong action verbs                                │
│     - No false claims                                        │
│     ..."                                                     │
└──────────────────────────────────────────────────────────────┘
```

The AI reads both messages together and produces:
```
1. Unleash Speed. Conquer Miles. Own Your Run.
2. Push Limits. TurboRun Delivers Every Mile.
3. Lace Up. Dominate Your Marathon Journey.
```

---

## 9. TECHNOLOGY SUMMARY TABLE

| Technology | Type | Role in This Project |
|---|---|---|
| **Python** | Programming Language | All backend logic is written in Python |
| **Flask** | Python Library | Turns Python into a web server |
| **openai** | Python Library | Connects to Azure OpenAI API |
| **python-dotenv** | Python Library | Reads `.env` file for credentials |
| **Azure OpenAI** | Cloud AI Service | Microsoft's platform hosting the AI model |
| **gpt-4.1** | AI Model | The model that reads prompts and generates slogans |
| **HTML** | Markup Language | Defines the structure/elements of the webpage |
| **CSS** | Styling Language | Controls colors, layout, animations |
| **JavaScript** | Scripting Language | Makes the page interactive (form submit, fetch, display) |
| **JSON** | Data Format | How backend and frontend communicate with each other |
| **HTTP POST** | Web Protocol | How the browser sends form data to Flask |

---

## 10. HOW TO RUN THE PROJECT

### Install dependencies (first time only)
```bash
pip install openai python-dotenv flask
```

### Run the web app
```bash
python app.py
```
Then open your browser and go to: **http://127.0.0.1:5000**

### Run the CLI version (no browser)
```bash
python slogan_generator.py
```

---

## 11. PROJECT STRUCTURE (Final)

```
Market_Slogan/
│
├── prompt_library.py       ← 3 prompt templates (PromptTemplate class + PROMPT_LIBRARY dict)
├── app.py                  ← Flask routes: "/" serves HTML, "/generate" calls Azure OpenAI
├── slogan_generator.py     ← Standalone terminal version (no Flask needed)
│
├── .env                    ← YOUR SECRET KEYS (never share this file)
├── .env.example            ← Safe template showing what .env should contain
├── requirements.txt        ← openai, python-dotenv, flask
│
└── templates/
    └── index.html          ← Full frontend: HTML structure + CSS styles + JS logic
```

---

*Week 3 Assignment · Prompt Library & Marketing Slogan Generator · Powered by Azure OpenAI gpt-4.1*
