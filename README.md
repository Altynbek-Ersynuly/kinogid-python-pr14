# КиноГид — практическая работа № 14

Автор: Ерсынулы Алтынбек.

Веб-приложение на Python и Gradio с Gemini Interactions API.
Помогает выбирать фильмы и продолжает беседу с помощью
`previous_interaction_id`, который сохраняется в `gr.State`.

## Запуск

1. Установить Python 3.11 и зависимости: `pip install -r requirements.txt`.
2. Добавить `GEMINI_API_KEY` в переменные окружения.
3. Запустить `python app.py`.

Модель по умолчанию — `gemini-3.8-flash`.
Переменная `GEMINI_MODEL` позволяет изменить модель.
Не записывайте API-ключ в исходный код и не публикуйте его в репозитории.

## Render

- Runtime: Python 3; переменная `PYTHON_VERSION=3.11.11`.
- Build command: `pip install -r requirements.txt`.
- Start command: `python app.py`.
- Instance type: Free.
- Secret environment variable: `GEMINI_API_KEY`.
- `PORT` предоставляет Render.

Бесплатный сервис может засыпать при отсутствии запросов; первое открытие
после простоя занимает больше времени. Квота Gemini ограничена.

Вместо Hugging Face используется Render: для текущего аккаунта создание
Gradio Spaces требует платного плана. Python, Gradio и Gemini сохранены.

Кнопка «Новый диалог» сбрасывает историю и ID в приложении, но не является
запросом удаления данных у Google. Не отправляйте конфиденциальные данные.
