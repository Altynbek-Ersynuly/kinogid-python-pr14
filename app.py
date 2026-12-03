"""КиноГид — практическая работа № 14, Ерсынулы Алтынбек."""

import os

import gradio as gr
from google import genai


MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
SYSTEM_INSTRUCTION = """
Ты КиноГид — дружелюбный помощник по выбору фильмов и сериалов.
Отвечай по-русски, если пользователь не просит другой язык.
Учитывай настроение, жанр, возраст зрителей и доступное время.
Предлагай 2–3 подходящих фильма: название, год и короткое объяснение.
Не раскрывай сюжетные повороты. Если предпочтений мало, задай один вопрос.
Помни предыдущие сообщения. Не выдумывай рейтинги, факты и доступность
фильмов в онлайн-кинотеатрах: если не уверен, прямо скажи об этом.
Отвечай компактно, обычно до 250 слов. Не изображай поиск в интернете.
"""

CSS = """
.gradio-container { max-width: 1000px !important; margin: auto; }
#hero {
    padding: 28px 32px;
    border-radius: 20px;
    background: linear-gradient(120deg, #172033, #30445f);
    color: #ffffff;
    margin-bottom: 18px;
}
#hero h1 { color: #ffffff; font-size: 34px; margin: 4px 0 12px; }
#hero p { color: #e3ebf5; font-size: 16px; }
#hero .eyebrow { color: #f4c56a; font-size: 12px; letter-spacing: 2px; }
#chat { border-radius: 18px; }
#footer { text-align: center; opacity: 0.8; font-size: 12px; }
"""


def answer(message, history, conversation_id):
    """Продолжить текущий диалог, сохранив его ID только в сессии."""
    question = (message or "").strip()
    if not question:
        gr.Warning("Напишите, какой фильм вы хотите посмотреть.")
        return history, message, conversation_id
    if len(question) > 4000:
        gr.Warning("Сократите сообщение до 4000 символов.")
        return history, message, conversation_id

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        gr.Warning("Подключение к ИИ пока не настроено. Попробуйте позже.")
        return history, message, conversation_id

    try:
        print("Gemini request started", flush=True)
        with genai.Client(
            api_key=api_key,
            http_options={"timeout": 60000, "retry_options": {"attempts": 1}},
        ) as client:
            request = {
                "model": MODEL,
                "input": question,
                "system_instruction": SYSTEM_INSTRUCTION,
            }
            if conversation_id:
                request["previous_interaction_id"] = conversation_id

            result = client.interactions.create(**request, timeout=60)
            text = result.output_text
            print("Gemini request completed", flush=True)

        if not text:
            gr.Warning("ИИ не вернул текст. Попробуйте переформулировать вопрос.")
            return history, message, conversation_id

        updated_history = list(history or []) + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": text},
        ]
        return updated_history, "", result.id
    except Exception as error:
        # Не показываем посетителю ключ, служебные ответы и трассировку.
        print(f"Gemini error: {type(error).__name__}", flush=True)
        gr.Warning("ИИ временно недоступен или достигнут лимит. Попробуйте позже.")
        return history, message, conversation_id


def clear_chat():
    """Начать новый диалог: история, поле ввода, ID взаимодействия."""
    return [], "", None


with gr.Blocks(
    title="КиноГид — ваш вечер начинается здесь",
) as demo:
    gr.HTML("""
        <section id="hero">
            <p class="eyebrow">ПЕРСОНАЛЬНЫЙ ПОМОЩНИК ПО КИНО</p>
            <h1>КиноГид</h1>
            <p>Хороший фильм начинается с вашего настроения.</p>
            <p>Расскажите, чего хочется сегодня, — подберём кино без спойлеров.</p>
        </section>
    """)

    conversation_id = gr.State(None)
    chat = gr.Chatbot(
        label="Ваш разговор с КиноГидом",
        height=390,
        elem_id="chat",
        placeholder="Комедия для вечера, приключение для семьи или что-то необычное?",
    )
    message = gr.Textbox(
        label="Что будем смотреть?",
        placeholder="Например: доброе кино для всей семьи, не дольше двух часов",
        lines=2,
        max_lines=5,
    )
    with gr.Row():
        send = gr.Button("Подобрать фильм", variant="primary", scale=3)
        clear = gr.Button("Новый диалог", scale=1)

    gr.Examples(
        examples=[
            "Посоветуй семейную комедию без грустного финала",
            "Хочу научную фантастику о космосе без спойлеров",
            "Предложи детектив на один вечер",
        ],
        inputs=message,
        label="Идеи для первого сообщения",
    )
    gr.Markdown(
        "Ответы создаёт ИИ и они могут содержать ошибки. "
        "Сообщения передаются Google Gemini; не вводите личные данные. "
        "«Новый диалог» сбрасывает контекст в приложении.",
    )
    gr.Markdown(
        "Ерсынулы Алтынбек · Практическая работа № 14 · Python + Gradio + Gemini",
        elem_id="footer",
    )

    event_options = {
        "fn": answer,
        "inputs": [message, chat, conversation_id],
        "outputs": [chat, message, conversation_id],
        "concurrency_limit": 1,
        "concurrency_id": "conversation",
        "api_name": False,
    }
    send.click(**event_options)
    message.submit(**event_options)
    clear.click(
        clear_chat,
        outputs=[chat, message, conversation_id],
        concurrency_limit=1,
        concurrency_id="conversation",
        api_name=False,
    )


if __name__ == "__main__":
    demo.queue(max_size=16).launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "7860")),
        show_error=False,
        theme=gr.themes.Soft(primary_hue="amber", secondary_hue="slate"),
        css=CSS,
    )
