"""Scripted demo of the library system. Run: python main.py"""

from datetime import date

from library.exceptions import LibraryError
from library.library_system import Library


def main():
    lib = Library()
    lib.add_book("9780262046305", "Introduction to Algorithms", "Thomas H. Cormen", copies=1)
    lib.add_book("9780132350884", "Clean Code", "Robert C. Martin", copies=2)
    lib.add_book("9781492051367", "Fluent Python", "Luciano Ramalho")
    lib.add_book("9780134685991", "Effective Java", "Joshua Bloch")
    lib.add_book("9780201633610", "Design Patterns", "Erich Gamma")
    for member_id, name in [("M001", "Aisha"), ("M002", "Bilal"), ("M003", "Chen")]:
        lib.add_member(member_id, name)

    today = date(2026, 12, 1)
    print("Catalogue sorted by title:")
    for book in lib.list_catalogue("title"):
        print(f"  {book.title} - {book.author}")

    print("\nTitle prefix search 'c':", [b.title for b in lib.search_by_title_prefix("c")])
    print("ISBN lookup:", lib.get_book("9781492051367").title)

    loan = lib.borrow("M001", "9780262046305", today)
    print(f"\nM001 borrowed '{lib.get_book(loan.isbn).title}', due {loan.due_date}")

    try:
        lib.borrow("M002", "9780262046305", today)
    except LibraryError as error:
        print("M002 cannot borrow:", error)
    lib.reserve("M002", "9780262046305")
    lib.reserve("M003", "9780262046305")
    print("Reservation queue:", lib.reservation_queue("9780262046305"))

    later = date(2026, 12, 20)
    print("\nOverdue on", later, ":", [(l.loan_id, l.member_id) for l in lib.overdue_loans(later)])
    result = lib.return_book(loan.loan_id, later)
    print(f"Returned late, fine = {result.fine_pence / 100:.2f} GBP")
    print("Auto-loan to next reserver:", result.next_loan.member_id)


if __name__ == "__main__":
    main()
