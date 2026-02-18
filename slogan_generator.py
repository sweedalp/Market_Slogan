# ============================================================
#  SLOGAN GENERATOR  –  Main Script
#  Week 3 Assignment: Prompt Engineering
# ============================================================
#
#  HOW THIS SCRIPT WORKS (step-by-step):
#
#  1. Load your OpenAI API key from a .env file (keeps it secret).
#  2. Import the Prompt Library (our 3 reusable templates).
#  3. Define product details (product name, audience, tone).
#  4. Pick a template from the library.
#  5. Fill the template's placeholders with the product details.
#  6. Send the filled prompt to OpenAI's Chat API.
#  7. Print the AI-generated slogans.
#
# ============================================================

import os
from openai import AzureOpenAI
from dotenv import load_dotenv
from prompt_library import PROMPT_LIBRARY

# ------------------------------------------------------------
# STEP 1 – Load Azure credentials from the .env file
# ------------------------------------------------------------
# The .env file contains:
#   AZURE_OPENAI_API_KEY      = your Azure key
#   AZURE_OPENAI_ENDPOINT     = your Azure endpoint URL
#   AZURE_DEPLOYMENT_NAME     = the deployed model name (e.g. gpt-4.1)
load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-12-01-preview",   # stable Azure OpenAI API version
)

DEPLOYMENT_NAME = os.getenv("AZURE_DEPLOYMENT_NAME", "gpt-4.1")


# ============================================================
#  CORE FUNCTION – call_openai()
# ============================================================
def call_openai(system_prompt: str, user_message: str) -> str:
    """
    Sends a prompt to the Azure OpenAI Chat API and returns the response text.

    Parameters:
        system_prompt : Sets the AI's role/personality (sent as 'system').
        user_message  : The actual task/question (sent as 'user').

    Returns:
        The AI's reply as a plain string.

    HOW THE API CALL IS STRUCTURED:
    ┌─────────────────────────────────────────────────┐
    │  messages = [                                   │
    │    { "role": "system", "content": <role> },     │  ← WHO the AI is
    │    { "role": "user",   "content": <task> },     │  ← WHAT you want
    │  ]                                              │
    └─────────────────────────────────────────────────┘
    The 'model' parameter for Azure must match the DEPLOYMENT name,
    not the model name — that's why we read it from AZURE_DEPLOYMENT_NAME.
    """
    response = client.chat.completions.create(
        model=DEPLOYMENT_NAME,   # Azure uses the deployment name here
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message},
        ],
        temperature=0.8,   # 0 = very predictable, 1 = more creative
        max_tokens=300,    # cap the length of the response
    )
    return response.choices[0].message.content.strip()


# ============================================================
#  MAIN FUNCTION – generate_slogans()
# ============================================================
def generate_slogans(product: str, audience: str,
                     tone: str, template_key: str) -> None:
    """
    Full pipeline: pick template → fill variables → call API → print result.

    Parameters:
        product      : Name of the product  (e.g. "EcoBrew Coffee")
        audience     : Target audience      (e.g. "eco-conscious millennials")
        tone         : Desired tone         (e.g. "professional")
        template_key : Which template to use: "professional", "friendly", "bold"
    """

    # --- STEP 2: pick the right template from the library ---
    if template_key not in PROMPT_LIBRARY:
        print(f"[ERROR] Template '{template_key}' not found.")
        print(f"        Available templates: {list(PROMPT_LIBRARY.keys())}")
        return

    template = PROMPT_LIBRARY[template_key]

    # --- STEP 3: show what we're doing (for assignment clarity) ---
    print("=" * 60)
    print(f"  TEMPLATE  : {template.name}")
    print(f"  Product   : {product}")
    print(f"  Audience  : {audience}")
    print(f"  Tone      : {tone}")
    print("=" * 60)

    # --- STEP 4: fill the template placeholders with real values ---
    # This is the KEY step — turning a reusable template into a
    # specific prompt by injecting {product}, {audience}, {tone}.
    user_message = template.build_user_message(
        product=product,
        audience=audience,
        tone=tone
    )

    # Show the filled prompt so you can see what gets sent to OpenAI
    print("\n[ FILLED PROMPT SENT TO OPENAI ]\n")
    print("-- system --")
    print(template.system_prompt)
    print("\n-- user --")
    print(user_message)
    print("\n" + "-" * 60)

    # --- STEP 5: call the OpenAI API ---
    print("\n[ AI-GENERATED SLOGANS ]\n")
    try:
        result = call_openai(
            system_prompt=template.system_prompt,
            user_message=user_message
        )
        print(result)
    except Exception as e:
        # If no API key / quota issue, show a clear message
        print(f"[API ERROR] {e}")
        print("\n  --> Check your AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT,")
        print("      and AZURE_DEPLOYMENT_NAME values in the .env file.")

    print("\n" + "=" * 60 + "\n")


# ============================================================
#  DEMO – run three different products with three templates
# ============================================================
if __name__ == "__main__":

    print("\n╔══════════════════════════════════════════════════════╗")
    print("║        MARKETING SLOGAN GENERATOR – DEMO             ║")
    print("╚══════════════════════════════════════════════════════╝\n")

    # ── Demo 1: Professional template ──────────────────────
    generate_slogans(
        product      = "SecureVault Password Manager",
        audience     = "small business owners",
        tone         = "professional and trustworthy",
        template_key = "professional"
    )

    # ── Demo 2: Friendly template ───────────────────────────
    generate_slogans(
        product      = "FreshBite Meal Kit",
        audience     = "busy parents who want healthy dinners",
        tone         = "friendly and warm",
        template_key = "friendly"
    )

    # ── Demo 3: Bold template ───────────────────────────────
    generate_slogans(
        product      = "TurboRun Sports Shoes",
        audience     = "marathon runners aged 20–35",
        tone         = "bold and motivational",
        template_key = "bold"
    )
