from src.storage import load_games, save_games, get_stats, delete_game
from src.engine import get_all_tags, find_recommendations

def add_new_game(db):
    print("\n--- Добавление новой игры ---")
    title = input("Название игры: ").strip()
    if not title:
        print("Название не может быть пустым.")
        return

    # Проверка на дубликат
    if any(g["title"].lower() == title.lower() for g in db):
        print(f"Игра «{title}» уже есть в базе!")
        return

    raw_tags = input("Жанры/теги через запятую (например: Action, RPG): ")
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    if not tags:
        print("Нужно указать хотя бы один тег.")
        return

    try:
        rating = float(input("Рейтинг от 0 до 10: ").strip().replace(",", "."))
    except ValueError:
        print("Некорректный рейтинг. Игра не добавлена.")
        return

    db.append({"title": title, "tags": tags, "rating": rating})
    save_games(db)
    print(f"Игра «{title}» успешно сохранена в базу!")

# Загружаем базу при старте программы

def run_cli(): 
    db = load_games()

    while True:
     print("\n=== Меню ===")
     print("1. Подобрать игру по жанрам")
     print("2. Добавить новую игру в базу")
     print("3. Статистика игру")
     print("4. Удалить игру")
     print("5. Выход")
    
     choice = input("Выберите действие (1-5): ").strip()

     if choice == "1":
        print("\nДоступные жанры:", ", ".join(get_all_tags(db)))
        raw_likes = input("Введите любимые жанры через запятую: ")
        user_likes = {tag.strip().lower() for tag in raw_likes.split(",") if tag.strip()}

        raw_dislikes = input("Какие жанры исключить? (Enter — пропустить): ")
        user_dislikes = {tag.strip().lower() for tag in raw_dislikes.split(",") if tag.strip()}

        raw_rating = input("Минимальный рейтинг от 0 до 10 (Enter — любой): ").strip()
        min_rating = float(raw_rating.replace(",", ".")) if raw_rating else 0.0
        results = find_recommendations(db, user_likes, user_dislikes, min_rating)
        print("\nРезультаты:")
        if not results:
                print("Подходящих игр не найдено. Попробуйте смягчить фильтры.")
        else:
            for i, (title, sim, rating) in enumerate(results , start=1):
                print(f"{i}. {title} - Совпадение: {sim}% (Рейтинг: {rating}")
     elif choice == "2":
                add_new_game(db)
     elif choice == "3":
        count, avg_rating = get_stats()
        print(f"\nВсего игр в базе: {count}")
        print(f"Средний рейтинг: {avg_rating}")
     elif choice == "4":
          title = input ("Введите точное название игры для удаления: ").strip()
          if delete_game(title):
               db = load_games()
               print(f"Игра <<{title}>> удалена из базы.") 
          else:
               print(f"Игра <<{title}>> не найдена.")
    
        
     elif choice in ("5", "выход", "exit", "q"):
                print("До встречи!")
                break
     else:
        print("Неверный выбор. Введите 1, 2 или 3.")