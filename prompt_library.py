# ============================================================
#  PROMPT LIBRARY  –  Marketing Slogan Generator
#  Week 3 Assignment: Prompt Engineering
# ============================================================
#
#  WHAT IS A PROMPT TEMPLATE?
#  A prompt template is a reusable, fill-in-the-blank
#  instruction that you send to an AI model.
#  Instead of writing a new prompt every time, you define
#  the structure ONCE and swap in different variables
#  (product, audience, tone) whenever you need a new slogan.
#
#  STRUCTURE OF EACH TEMPLATE:
#    - system_prompt  → Sets the AI's ROLE
#    - user_prompt    → Gives the TASK + CONSTRAINTS + variables
# ============================================================


class PromptTemplate:
    """
    A reusable prompt template.

    Attributes:
        name        : A short label for this template.
        description : What kind of slogans this template produces.
        system_prompt : Defines the AI's role (sent as the 'system' message).
        user_prompt   : The task + constraints with {placeholders} for variables.
    """

    def __init__(self, name: str, description: str,
                 system_prompt: str, user_prompt: str):
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.user_prompt = user_prompt  # contains {product}, {audience}, {tone}

    def build_user_message(self, product: str,
                           audience: str, tone: str) -> str:
        """
        Fill in the placeholders with real values.

        Example:
            template.build_user_message(
                product  = "EcoBrew Coffee",
                audience = "eco-conscious millennials",
                tone     = "friendly"
            )
        """
        return self.user_prompt.format(
            product=product,
            audience=audience,
            tone=tone
        )


# ============================================================
#  TEMPLATE 1 – Professional / Corporate Slogan
# ============================================================
#  Best for: B2B products, financial services, luxury brands
# ============================================================
template_professional = PromptTemplate(
    name="Professional Slogan",
    description="Generates polished, corporate-style slogans.",

    # ROLE: who the AI should pretend to be
    system_prompt=(
        "You are an experienced marketing copywriter who specializes in "
        "crafting professional, brand-focused slogans for corporate clients. "
        "You always write in a clear, credible, and trustworthy voice."
    ),

    # TASK + CONSTRAINTS (placeholders: {product}, {audience}, {tone})
    user_prompt=(
        "Generate 3 short marketing slogans for the following:\n\n"
        "  Product      : {product}\n"
        "  Target audience : {audience}\n"
        "  Desired tone : {tone}\n\n"
        "Constraints you MUST follow:\n"
        "  - Each slogan must be 10 words or fewer.\n"
        "  - Tone must be professional and polished.\n"
        "  - Do NOT make false or exaggerated claims.\n"
        "  - Do NOT use exclamation marks.\n"
        "  - Focus on trust, quality, and reliability.\n\n"
        "Output format:\n"
        "  1. <slogan>\n"
        "  2. <slogan>\n"
        "  3. <slogan>"
    )
)


# ============================================================
#  TEMPLATE 2 – Friendly / Casual Slogan
# ============================================================
#  Best for: consumer apps, food & beverage, everyday products
# ============================================================
template_friendly = PromptTemplate(
    name="Friendly Slogan",
    description="Generates warm, relatable, everyday-language slogans.",

    # ROLE
    system_prompt=(
        "You are a creative copywriter known for writing fun, friendly, and "
        "relatable marketing slogans. You speak to everyday people in plain, "
        "warm language that makes them smile and feel understood."
    ),

    # TASK + CONSTRAINTS
    user_prompt=(
        "Generate 3 catchy marketing slogans for the following:\n\n"
        "  Product         : {product}\n"
        "  Target audience : {audience}\n"
        "  Desired tone    : {tone}\n\n"
        "Constraints you MUST follow:\n"
        "  - Each slogan must be 8 words or fewer.\n"
        "  - Use simple, everyday language — no jargon.\n"
        "  - Tone must feel warm, friendly, and approachable.\n"
        "  - Do NOT make false or exaggerated claims.\n"
        "  - Make the audience feel the product is made for them.\n\n"
        "Output format:\n"
        "  1. <slogan>\n"
        "  2. <slogan>\n"
        "  3. <slogan>"
    )
)


# ============================================================
#  TEMPLATE 3 – Bold / Energetic Slogan
# ============================================================
#  Best for: sports brands, fitness products, tech gadgets
# ============================================================
template_bold = PromptTemplate(
    name="Bold Slogan",
    description="Generates punchy, high-energy, motivational slogans.",

    # ROLE
    system_prompt=(
        "You are a dynamic advertising copywriter who creates bold, punchy, "
        "and energetic slogans. Your style is confident and motivational — "
        "you inspire action and create a sense of excitement around a product."
    ),

    # TASK + CONSTRAINTS
    user_prompt=(
        "Generate 3 bold, high-energy marketing slogans for the following:\n\n"
        "  Product         : {product}\n"
        "  Target audience : {audience}\n"
        "  Desired tone    : {tone}\n\n"
        "Constraints you MUST follow:\n"
        "  - Each slogan must be 7 words or fewer.\n"
        "  - Use strong action verbs and powerful words.\n"
        "  - Tone must be bold, confident, and energetic.\n"
        "  - Do NOT make false or exaggerated claims.\n"
        "  - Inspire the audience to take action.\n\n"
        "Output format:\n"
        "  1. <slogan>\n"
        "  2. <slogan>\n"
        "  3. <slogan>"
    )
)


# ============================================================
#  PROMPT LIBRARY  –  collect all templates in one dictionary
#  so slogan_generator.py can access them by name
# ============================================================
PROMPT_LIBRARY = {
    "professional": template_professional,
    "friendly":     template_friendly,
    "bold":         template_bold,
}
