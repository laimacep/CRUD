import re
import mysql
import mysql.connector
id_counter = 3
book_id_counter = 6

from credentials import DB_CONFIG

headers_authors = ['author_id', 'name', 'surname']
headers_books = ['book_id','author_id', 'title', 'genre']

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def load_authors():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute('select * from authors')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    authors = []
    for row in rows:
        item = {}
        for i in range(len(headers_authors)):
            item[headers_authors[i]] = row[i]
        authors.append(item)
    return authors

def load_books():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute('select * from books')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    books = []
    for row in rows:
        item = {}
        for i in range(len(headers_books)):
            item[headers_books[i]] = row[i]
        books.append(item)
    return books

def view_options():
    print(f'Choose what you want to do:\n 1. View...\n 2. Add... \n 3. Edit... \n 4. Delete...\n 5. Sort...\n 6. Exit page')

def view_authors(authors):
    authors = load_authors()
    for author in authors:
        print(f'{author['author_id']}. {author['name']} {author['surname']}')

def view_books(books):
    books = load_books()
    for book in books:
        print(f'{book['book_id']}. {book['title']} / {book['genre']}')

def view_all(authors, books):
    authors = load_authors()
    books = load_books()
    for author in authors:
        print(f'{author['name']} {author['surname']}')
        author_books = [book for book in books if book['author_id'] == author['author_id']]
        if author_books:
            for book in author_books:
                print(f' - {book['title']} / {book['genre']}')
        else:
            print(f'No books found for {author['name']} {author['surname']}')

def selection():
    option = (input(f'Select which data you want to work with: \n 1. Authors    2. Books\n').lower().strip(' .'))
    if option in ('1', '1.authors', 'authors'):
        return 'authors'
    if option in ('2', '2.books', 'books'):
        return 'books'
    else:
        print('Ooops, a typo. Try again!')
        return None

def add_author(a='',authors=None):
    if authors is None:
        authors = []
    print('You chose to add a new author')
    print('Write the name of the new author')
    name = input().title()
    print('Write the surname of the new author')
    surname = input().title()
    conn = get_conn()
    cur = conn.cursor()
    author = 'select exists(select 1 from authors where name = %s and surname = %s)'
    cur.execute(author, (name, surname))
    record_exists = cur.fetchone()[0]
    if record_exists:
        print(f'Author {name} {surname} already exists')
    else:
        cur.execute('insert into authors (name, surname) values (%s, %s)',(name, surname))
        conn.commit()
        new_author = {'author_id': cur.lastrowid, 'name': name, 'surname': surname}
        authors.append(new_author)
        print(f'{new_author['name']} {new_author['surname']} successfully added!')
        cur.close()
        conn.close()
    return id_counter

def add_book(b='',a='', authors=None,books=None):
    if authors is None:
        authors = []
    if books is None:
        books = []
    print('You chose to add a new book')
    print('Please enter the author of the new book')
    print('Write the name of the author')
    name = input().strip().title()
    print('Write the surname of the author')
    surname = input().strip().title()
    conn = get_conn()
    cur = conn.cursor(buffered=True)
    cur.execute('select author_id from authors where name = %s and surname = %s', (name, surname))
    record_exists = cur.fetchone()
    if record_exists:
        author_id = record_exists[0]
    else:
        cur.execute('insert into authors (name, surname) values (%s, %s)', (name, surname))
        conn.commit()
        author_id = cur.lastrowid
        new_author = {'author_id': author_id, 'name': name, 'surname': surname}
        authors.append(new_author)
    print('Write the title of the new book')
    title = input().strip().title()
    print('Write the genre of the new book')
    genre = input().strip().title()
    cur.execute('insert into books (author_id, title, genre) values (%s, %s, %s)', (author_id, title, genre))
    conn.commit()
    new_book = {'book_id': cur.lastrowid, 'author_id': author_id, 'title': title, 'genre': genre}
    books.append(new_book)
    cur.close()
    conn.close()
    return book_id_counter, id_counter

def edit_author(authors):
    print('You chose to edit an author')
    print('Select which author you want to edit')
    view_authors(authors)
    edit_author_id = input()
    conn = get_conn()
    cur = conn.cursor(buffered=True)
    cur.execute('select * from authors where author_id = %s', (edit_author_id,))
    row = cur.fetchone()
    if row is None:
        print(f'Author ID {edit_author_id} does not exist')
        return
    print('Write the new name of the author')
    name = input().title()
    print('Write the new surname of the author')
    surname = input().title()
    cur.execute('update authors set name = %s, surname = %s where author_id = %s', (name, surname, edit_author_id))
    conn.commit()
    cur.close()
    conn.close()

def edit_book(books):
    print('You chose to edit a book')
    print('Select which book you want to edit')
    view_books(books)
    edit_book_id = input()
    conn = get_conn()
    cur = conn.cursor(buffered=True)
    cur.execute('select * from books where book_id = %s', (edit_book_id,))
    row = cur.fetchone()
    if row is None:
        print(f'Book ID {edit_book_id} does not exist')
        return
    print('Write the new book title')
    title = input().title()
    print('Write the new book genre')
    genre = input().title()
    cur.execute('update books set title = %s, genre = %s where book_id = %s', (title, genre, edit_book_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_author(authors,books):
    print('You chose to delete an author')
    print('Select which author ID you want to delete')
    view_authors(authors)
    del_author_id = input()
    conn = get_conn()
    cur = conn.cursor(buffered=True)
    cur.execute('select name, surname from authors where author_id = %s',(del_author_id,))
    result = cur.fetchone()
    if result is None:
        print(f'Author ID {del_author_id} does not exist')
        return
    print(f'Are you sure you want to delete author {result[0]} {result[1]} including all their books?')
    print('Type YES to confirm delete and NO to cancel. REALLY THINK ABOUT IT!')
    confirmation = input().lower()
    if confirmation == 'yes':
        cur.execute('delete from authors where author_id = %s',(del_author_id,))
        cur.execute('delete from books where author_id = %s', (del_author_id,))
        conn.commit()
        cur.close()
        conn.close()
    elif confirmation == 'no':
        print('Good. You made the right decision. Less work later on...')

def delete_book(books):
    print('You chose to delete a book')
    print('Select which book ID you want to delete')
    view_books(books)
    del_book_id = input()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute('select title from books where book_id = %s',(del_book_id,))
    result = cur.fetchone()
    if result is None:
        print(f'Book ID {del_book_id} does not exist')
        return
    print(f'Are you sure you want to delete the book {result[0]}?')
    print('Type YES to confirm delete and NO to cancel. REALLY THINK ABOUT IT!')
    confirmation = input().lower()
    if confirmation == 'yes':
        conn = get_conn()
        cur = conn.cursor()
        cur.execute('delete from books where book_id = %s', (del_book_id,))
        conn.commit()
        cur.close()
        conn.close()
    elif confirmation == 'no':
        print('Good. You made the right decision. Less work later on...')

def sort_authors(authors):
    conn = get_conn()
    cur = conn.cursor()
    sort = 'select author_id, name, surname from authors order by name ASC'
    cur.execute(sort)
    rows = cur.fetchall()
    for row in rows:
        print(f'{row[0]}. {row[1]} {row[2]}')
    cur.close()
    conn.close()

def sort_books(books):
    conn = get_conn()
    cur = conn.cursor()
    sort = 'select book_id, title from books order by title ASC'
    cur.execute(sort)
    rows = cur.fetchall()
    for row in rows:
        print(f'{row[0]}. {row[1]}')
    cur.close()
    conn.close()