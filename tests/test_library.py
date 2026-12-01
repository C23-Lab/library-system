import unittest
from datetime import date

from library.exceptions import (BookNotFound, DuplicateError, InvalidInput,
                                LoanLimitReached, LoanNotFound, MemberNotFound,
                                NoCopiesAvailable)
from library.library_system import Library

TODAY = date(2026, 12, 1)


def make_library():
    lib = Library()
    lib.add_book("111", "Clean Code", "Robert Martin", copies=2)
    lib.add_book("222", "Clean Architecture", "Robert Martin")
    lib.add_book("333", "Algorithms", "Sedgewick")
    lib.add_member("M1", "Aisha")
    lib.add_member("M2", "Bilal")
    lib.add_member("M3", "Chen")
    return lib


class TestCatalogue(unittest.TestCase):
    def test_empty_library(self):
        lib = Library()
        self.assertEqual(lib.list_catalogue(), [])
        self.assertEqual(lib.search_by_title_prefix("a"), [])
        self.assertEqual(lib.overdue_loans(TODAY), [])
        with self.assertRaises(BookNotFound):
            lib.get_book("1")

    def test_isbn_lookup_and_big_isbn(self):
        lib = make_library()
        lib.add_book(2 ** 100, "Huge ISBN Book", "Someone")
        self.assertEqual(lib.get_book("333").title, "Algorithms")
        self.assertEqual(lib.get_book(2 ** 100).title, "Huge ISBN Book")

    def test_prefix_search_is_case_insensitive(self):
        lib = make_library()
        titles = [b.title for b in lib.search_by_title_prefix("CLEAN")]
        self.assertEqual(titles, ["Clean Architecture", "Clean Code"])
        self.assertEqual(lib.search_by_title_prefix("zzz"), [])

    def test_index_refreshes_after_new_book(self):
        lib = make_library()
        lib.search_by_title_prefix("c")
        lib.add_book("444", "Cloud Basics", "Jo")
        self.assertEqual(len(lib.search_by_title_prefix("cl")), 3)

    def test_catalogue_sorted_by_author(self):
        lib = make_library()
        authors = [b.author for b in lib.list_catalogue("author")]
        self.assertEqual(authors, sorted(authors, key=str.lower))
        with self.assertRaises(InvalidInput):
            lib.list_catalogue("price")

    def test_bad_input_rejected(self):
        lib = make_library()
        for bad_isbn in (None, "", "   ", 3.5, True):
            with self.assertRaises(InvalidInput):
                lib.add_book(bad_isbn, "T", "A")
        with self.assertRaises(InvalidInput):
            lib.add_book("9", "", "A")
        with self.assertRaises(InvalidInput):
            lib.add_book("9", "T", None)
        with self.assertRaises(InvalidInput):
            lib.add_book("9", "T", "A", copies=0)
        with self.assertRaises(DuplicateError):
            lib.add_book("111", "Dup", "A")
        with self.assertRaises(DuplicateError):
            lib.add_member("M1", "Again")


class TestLoans(unittest.TestCase):
    def test_borrow_and_return_on_time(self):
        lib = make_library()
        loan = lib.borrow("M1", "111", TODAY)
        self.assertEqual((loan.due_date - TODAY).days, 14)
        self.assertEqual(lib.get_book("111").copies_available, 1)
        result = lib.return_book(loan.loan_id, date(2026, 12, 15))
        self.assertEqual(result.fine_pence, 0)
        self.assertEqual(lib.get_book("111").copies_available, 2)

    def test_late_return_fine(self):
        lib = make_library()
        loan = lib.borrow("M1", "111", TODAY)
        result = lib.return_book(loan.loan_id, date(2026, 12, 20))  # 5 days late
        self.assertEqual(result.fine_pence, 250)

    def test_unknown_member_book_and_loan(self):
        lib = make_library()
        with self.assertRaises(MemberNotFound):
            lib.borrow("nobody", "111", TODAY)
        with self.assertRaises(BookNotFound):
            lib.borrow("M1", "999", TODAY)
        with self.assertRaises(LoanNotFound):
            lib.return_book(12345, TODAY)

    def test_no_copies_available(self):
        lib = make_library()
        lib.borrow("M1", "222", TODAY)
        with self.assertRaises(NoCopiesAvailable):
            lib.borrow("M2", "222", TODAY)

    def test_cannot_borrow_same_book_twice(self):
        lib = make_library()
        lib.borrow("M1", "111", TODAY)
        with self.assertRaises(DuplicateError):
            lib.borrow("M1", "111", TODAY)

    def test_loan_limit(self):
        lib = Library()
        lib.add_member("M1", "Aisha")
        for i in range(6):
            lib.add_book(f"B{i}", f"Book {i}", "Author")
        for i in range(5):
            lib.borrow("M1", f"B{i}", TODAY)
        with self.assertRaises(LoanLimitReached):
            lib.borrow("M1", "B5", TODAY)

    def test_double_return_rejected(self):
        lib = make_library()
        loan = lib.borrow("M1", "111", TODAY)
        lib.return_book(loan.loan_id, TODAY)
        with self.assertRaises(InvalidInput):
            lib.return_book(loan.loan_id, TODAY)


class TestReservationsAndOverdue(unittest.TestCase):
    def test_reservation_queue_and_auto_loan(self):
        lib = make_library()
        loan = lib.borrow("M1", "222", TODAY)
        lib.reserve("M2", "222")
        lib.reserve("M3", "222")
        self.assertEqual(lib.reservation_queue("222"), ["M2", "M3"])
        result = lib.return_book(loan.loan_id, TODAY)
        self.assertEqual(result.next_loan.member_id, "M2")
        self.assertEqual(lib.reservation_queue("222"), ["M3"])
        self.assertEqual(lib.get_book("222").copies_available, 0)

    def test_reserve_rules(self):
        lib = make_library()
        with self.assertRaises(InvalidInput):
            lib.reserve("M1", "333")  # copy is available
        lib.borrow("M1", "333", TODAY)
        lib.reserve("M2", "333")
        with self.assertRaises(DuplicateError):
            lib.reserve("M2", "333")
        with self.assertRaises(MemberNotFound):
            lib.reserve("ghost", "333")

    def test_return_with_empty_queue_gives_no_auto_loan(self):
        lib = make_library()
        loan = lib.borrow("M1", "333", TODAY)
        self.assertIsNone(lib.return_book(loan.loan_id, TODAY).next_loan)

    def test_overdue_loans_in_due_date_order(self):
        lib = make_library()
        late = lib.borrow("M1", "333", date(2026, 11, 1))
        later = lib.borrow("M2", "222", date(2026, 11, 10))
        lib.borrow("M3", "111", date(2026, 11, 30))  # not overdue yet
        overdue = lib.overdue_loans(TODAY)
        self.assertEqual([l.loan_id for l in overdue], [late.loan_id, later.loan_id])
        self.assertEqual(len(lib.overdue_loans(TODAY)), 2)  # repeatable

    def test_returned_loans_not_reported_overdue(self):
        lib = make_library()
        loan = lib.borrow("M1", "333", date(2026, 11, 1))
        lib.return_book(loan.loan_id, TODAY)
        self.assertEqual(lib.overdue_loans(TODAY), [])


class TestScale(unittest.TestCase):
    def test_many_books_and_members(self):
        lib = Library()
        for i in range(20_000):
            lib.add_book(i, f"Title {i:06d}", f"Author {i % 100}")
        self.assertEqual(lib.get_book(19_999).title, "Title 019999")
        self.assertEqual(len(lib.search_by_title_prefix("Title 0199")), 100)


if __name__ == "__main__":
    unittest.main()
