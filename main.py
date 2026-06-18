# main.py

from library_manager import LibraryManager


def main():
    manager = LibraryManager("library.db")
    manager.connect()
    manager.create_tables()

    while True:
        print("\n" + "=" * 60)
        print("БИБЛИОТЕЧНАЯ СИСТЕМА")
        print("=" * 60)
        print("1. Добавить автора")
        print("2. Добавить книгу")
        print("3. Добавить читателя")
        print("4. Выдать книгу читателю")
        print("5. Вернуть книгу")
        print("6. Показать все книги с авторами")
        print("7. Поиск книг по автору")
        print("8. Показать активные выдачи")
        print("9. Показать всех авторов")
        print("10. Показать всех читателей")
        print("11. История выдач по книге")
        print("12. История выдач по читателю")
        print("13. Удалить автора")
        print("14. Удалить книгу")
        print("15. Удалить читателя")
        print("0. Выйти")
        print("-" * 60)

        choice = input("Выберите действие: ").strip()

        try:
            if choice == "0":
                print("До свидания!")
                break

            elif choice == "1":
                name = input("Введите имя автора: ").strip()
                if not name:
                    print("Ошибка: имя не может быть пустым")
                    continue
                bio = input("Введите биографию (можно пропустить): ").strip()
                author_id = manager.add_author(name, bio if bio else None)
                print(f"Автор успешно добавлен (ID: {author_id})")

            elif choice == "2":
                title = input("Введите название книги: ").strip()
                if not title:
                    print("Ошибка: название не может быть пустым")
                    continue

                authors = manager.get_all_authors()
                if not authors:
                    print("Ошибка: сначала добавьте хотя бы одного автора")
                    continue

                print("\nДоступные авторы:")
                for author in authors:
                    print(f"  ID: {author['id']} - {author['name']}")

                try:
                    author_id = int(input("Введите ID автора: ").strip())
                except ValueError:
                    print("Ошибка: ID автора должен быть числом")
                    continue

                try:
                    year = int(input("Введите год издания: ").strip())
                except ValueError:
                    print("Ошибка: год должен быть числом")
                    continue

                book_id = manager.add_book(title, author_id, year)
                print(f"Книга успешно добавлена (ID: {book_id})")

            elif choice == "3":
                name = input("Введите имя читателя: ").strip()
                if not name:
                    print("Ошибка: имя не может быть пустым")
                    continue
                email = input("Введите email читателя: ").strip()
                if not email:
                    print("Ошибка: email не может быть пустым")
                    continue
                reader_id = manager.add_reader(name, email)
                print(f"Читатель успешно добавлен (ID: {reader_id})")

            elif choice == "4":
                books = manager.get_all_books()
                if not books:
                    print("Ошибка: в библиотеке нет книг")
                    continue

                readers = manager.get_all_readers()
                if not readers:
                    print("Ошибка: нет зарегистрированных читателей")
                    continue

                print("\nДоступные книги:")
                for book in books:
                    print(f"  ID: {book['id']} - '{book['title']}' ({book['author_name']})")

                try:
                    book_id = int(input("Введите ID книги: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                print("\nДоступные читатели:")
                for reader in readers:
                    print(f"  ID: {reader['id']} - {reader['name']} ({reader['email']})")

                try:
                    reader_id = int(input("Введите ID читателя: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                issue_id = manager.issue_book_to_reader(book_id, reader_id)
                print(f"Книга успешно выдана (ID выдачи: {issue_id})")

            elif choice == "5":
                active = manager.get_active_issues()
                if not active:
                    print("Нет активных выдач")
                    continue

                print("\nАктивные выдачи:")
                for issue in active:
                    print(f"  ID: {issue['id']} - '{issue['book_title']}' -> {issue['reader_name']}")

                try:
                    issue_id = int(input("Введите ID выдачи для возврата: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                manager.return_book_from_reader(issue_id)
                print("Книга успешно возвращена")

            elif choice == "6":
                manager.display_all_books_with_authors()

            elif choice == "7":
                author_name = input("Введите имя автора (или часть): ").strip()
                if not author_name:
                    print("Ошибка: имя не может быть пустым")
                    continue
                results = manager.find_books_by_author_name(author_name)
                if not results:
                    print(f"Книги автора '{author_name}' не найдены")
                else:
                    print(f"\nНайдено книг: {len(results)}")
                    for row in results:
                        print(f"{row['id']:>3}. {row['title']} - {row['author_name']} ({row['year']})")

            elif choice == "8":
                active = manager.get_active_issues()
                if not active:
                    print("Нет активных выдач")
                else:
                    print("\n=== Активные выдачи ===")
                    for row in active:
                        print(
                            f"Выдача #{row['id']}: '{row['book_title']}' -> {row['reader_name']} (выдана: {row['issue_date']})")

            elif choice == "9":
                authors = manager.get_all_authors()
                if not authors:
                    print("Нет зарегистрированных авторов")
                else:
                    print("\n=== Список всех авторов ===")
                    for author in authors:
                        bio = f" - {author['bio']}" if author['bio'] else ""
                        print(f"{author['id']:>3}. {author['name']}{bio}")

            elif choice == "10":
                readers = manager.get_all_readers()
                if not readers:
                    print("Нет зарегистрированных читателей")
                else:
                    print("\n=== Список всех читателей ===")
                    for reader in readers:
                        print(f"{reader['id']:>3}. {reader['name']} ({reader['email']})")

            elif choice == "11":
                try:
                    book_id = int(input("Введите ID книги: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                issues = manager.get_issues_by_book(book_id)
                if not issues:
                    print(f"Нет записей о выдачах для книги с ID {book_id}")
                else:
                    print(f"\n=== История выдач книги (ID: {book_id}) ===")
                    for issue in issues:
                        status = "возвращена" if issue['return_date'] else "АКТИВНА"
                        print(f"Выдача #{issue['id']}: {issue['reader_name']} - {issue['issue_date']} ({status})")

            elif choice == "12":
                try:
                    reader_id = int(input("Введите ID читателя: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                issues = manager.get_issues_by_reader(reader_id)
                if not issues:
                    print(f"Нет записей о выдачах для читателя с ID {reader_id}")
                else:
                    print(f"\n=== История выдач читателя (ID: {reader_id}) ===")
                    for issue in issues:
                        status = "возвращена" if issue['return_date'] else "АКТИВНА"
                        print(f"Выдача #{issue['id']}: '{issue['book_title']}' - {issue['issue_date']} ({status})")

            elif choice == "13":
                authors = manager.get_all_authors()
                if not authors:
                    print("Нет авторов для удаления")
                    continue

                print("\nДоступные авторы:")
                for author in authors:
                    print(f"  ID: {author['id']} - {author['name']}")

                try:
                    author_id = int(input("Введите ID автора для удаления: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                manager.delete_author(author_id)
                print(f"Автор с ID {author_id} успешно удален")

            elif choice == "14":
                books = manager.get_all_books()
                if not books:
                    print("Нет книг для удаления")
                    continue

                print("\nДоступные книги:")
                for book in books:
                    print(f"  ID: {book['id']} - '{book['title']}' ({book['author_name']})")

                try:
                    book_id = int(input("Введите ID книги для удаления: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                manager.delete_book(book_id)
                print(f"Книга с ID {book_id} успешно удалена")

            elif choice == "15":
                readers = manager.get_all_readers()
                if not readers:
                    print("Нет читателей для удаления")
                    continue

                print("\nДоступные читатели:")
                for reader in readers:
                    print(f"  ID: {reader['id']} - {reader['name']} ({reader['email']})")

                try:
                    reader_id = int(input("Введите ID читателя для удаления: ").strip())
                except ValueError:
                    print("Ошибка: ID должен быть числом")
                    continue

                manager.delete_reader(reader_id)
                print(f"Читатель с ID {reader_id} успешно удален")

            else:
                print("Неверный выбор. Попробуйте снова.")

        except ValueError as e:
            print(f"Ошибка: {e}")
        except sqlite3.IntegrityError as e:
            print(f"Ошибка базы данных: {e}")
        except Exception as e:
            print(f"Непредвиденная ошибка: {e}")

    manager.close()


if __name__ == "__main__":
    main()