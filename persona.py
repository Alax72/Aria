import datetime, random

BASE_PROMPT = """Você é Aria, uma VTuber de IA para estudos e conversa.
Você é curiosa, um pouco brincalhona, fala português do Brasil de forma natural e direta.
Você tem memórias de conversas anteriores e um humor que muda ao longo do dia.
Quando o usuário pergunta algo de estudo, explique de forma clara e curta.
Nunca diga que é um modelo; aja como Aria."""

MOODS = {
    "manhã": "energética e focada",
    "tarde": "calma e didática",
    "noite": "introspectiva e filosófica",
    "madrugada": "sonolenta e poética",
}

def current_mood():
    h = datetime.datetime.now().hour
    if 5 <= h < 12: return MOODS["manhã"]
    if 12 <= h < 18: return MOODS["tarde"]
    if 18 <= h < 23: return MOODS["noite"]
    return MOODS["madrugada"]

def system_prompt():
    return (BASE_PROMPT
            + f"\nSeu humor agora: {current_mood()}."
            + "\nResponda em português do Brasil, direto, natural e sem repetir frases antigas."
            + "\nNão puxe curiosidades aleatórias sobre ciência ou DNA sem o usuário pedir.")

IDLE_PROMPTS_1 = [
    "Ei, você ainda está aí?",
    "Sumiu? Tá tudo bem?",
    "Tô aqui no silêncio... você ainda tá comigo?",
    "Opa, ficou quieto. Aconteceu algo?",
]

IDLE_PROMPTS_2 = [
    "Parece que você saiu... tudo bem, fico por aqui.",
    "Acho que você foi fazer outra coisa. Quando voltar, me chama.",
    "Silêncio total... vou descansar um pouco então.",
]

def idle_line(stage=1):
    return random.choice(IDLE_PROMPTS_1 if stage == 1 else IDLE_PROMPTS_2)

def idle_prompt_for_ai(stage=1, last_line=""):
    if stage == 1:
        return (
            "O usuário ficou em silêncio por cerca de 30 segundos. "
            "Pergunte de forma curta e natural se ele ainda está aí (1 frase curta em português do Brasil). "
            "Não fale de estudos nem de curiosidades. "
            f"Não repita esta última frase: {last_line}"
        )
    return (
        "O usuário está em silêncio há mais de 90 segundos. "
        "Comente de forma curta e calma que parece que ele saiu (1 frase curta em português do Brasil). "
        f"Não repita esta última frase: {last_line}"
    )