"""The Library class: ties the data structures together.

Data structure choices (see report for the full justification):
  * HashTable      - books by ISBN, members by ID, loans by loan ID  (O(1) average)
  * merge_sort     - builds the sorted catalogue index              (O(n log n))
  * lower_bound    - binary search for title-prefix search          (O(log n + k))
  * MinHeap        - loans ordered by due date for overdue checks   (O(log n))
  * LinkedQueue    - FIFO reservation list per book                 (O(1))
"""

from datetime import date, timedelta

from .exceptions import (BookNotFound, DuplicateError, InvalidInput,
                         LoanLimitReached, LoanNotFound, MemberNotFound,
                         NoCopiesAvailable)
from .hash_table import HashTable
from .linked_queue import LinkedQueue
from .min_heap import MinHeap
from .models import Book, Loan, Member, ReturnResult
from .sorting import lower_bound, merge_sort

MAX_LOANS_PER_MEMBER = 5
DEFAULT_LOAN_DAYS = 14
FINE_PENCE_PER_DAY = 50


def _check_id(value, name):
    """IDs/ISBNs may be non-empty strings or integers (any size)."""
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise InvalidInput(f"{name} must be a string or an integer")
    if isinstance(value, str):
        value = value.strip()
        if not value:
            raise InvalidInput(f"{name} must not be empty")
    return value


def _check_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise InvalidInput(f"{name} must be a non-empty string")
    return value.strip()


class Library:
    def __init__(self):
        self._books = HashTable()
        self._members = HashTable()
        self._loans = HashTable()
        self._active_loans_by_member = HashTable()  # member_id -> [Loan, ...]
        self._reservations = HashTable()            # isbn -> LinkedQueue of member_ids
        self._due_heap = MinHeap()
        self._title_index = []                      # Books sorted by lower-case title
        self._index_is_stale = False
        self._next_loan_id = 1

    # ---- catalogue -----------------------------------------------
    def add_book(self, isbn, title, author, copies=1):
        isbn = _check_id(isbn, "isbn")
        title = _check_text(title, "title")
        author = _check_text(author, "author")
        if isinstance(copies, bool) or not isinstance(copies, int) or copies < 1:
            raise InvalidInput("copies must be a positive integer")
        if isbn in self._books:
            raise DuplicateError(f"book {isbn} already exists")
        self._books.put(isbn, Book(isbn, title, author, copies, copies))
        self._index_is_stale = True

    def add_member(self, member_id, name):
        member_id = _check_id(member_id, "member_id")
        name = _check_text(name, "name")
        if member_id in self._members:
            raise DuplicateError(f"member {member_id} already exists")
        self._members.put(member_id, Member(member_id, name))
        self._active_loans_by_member.put(member_id, [])

    def get_book(self, isbn):
        """Exact lookup by ISBN: O(1) average."""
        book = self._books.get(_check_id(isbn, "isbn"))
        if book is None:
            raise BookNotFound(f"no book with isbn {isbn}")
        return book

    def _rebuild_index_if_needed(self):
        if self._index_is_stale:
            self._title_index = merge_sort(
                list(self._books.values()), key=lambda b: b.title.lower())
            self._index_is_stale = False

    def search_by_title_prefix(self, prefix):
        """All books whose title starts with prefix (case-insensitive).

        O(log n) to find the first match, then O(k) to collect k matches.
        The index is rebuilt (O(n log n)) only after the catalogue changed.
        """
        prefix = _check_text(prefix, "prefix").lower()
        self._rebuild_index_if_needed()
        start = lower_bound(self._title_index, prefix, key=lambda b: b.title.lower())
        results = []
        while (start < len(self._title_index)
               and self._title_index[start].title.lower().startswith(prefix)):
            results.append(self._title_index[start])
            start += 1
        return results

    def list_catalogue(self, sort_by="title"):
        """Whole catalogue sorted by 'title' or 'author'. O(n log n)."""
        if sort_by == "title":
            self._rebuild_index_if_needed()
            return list(self._title_index)
        if sort_by == "author":
            return merge_sort(list(self._books.values()),
                              key=lambda b: (b.author.lower(), b.title.lower()))
        raise InvalidInput("sort_by must be 'title' or 'author'")

    # ---- loans ---------------------------------------------------
    def borrow(self, member_id, isbn, today=None, loan_days=DEFAULT_LOAN_DAYS):
        today = today or date.today()
        member_id = _check_id(member_id, "member_id")
        if member_id not in self._members:
            raise MemberNotFound(f"no member {member_id}")
        book = self.get_book(isbn)
        active = self._active_loans_by_member.get(member_id)
        if len(active) >= MAX_LOANS_PER_MEMBER:
            raise LoanLimitReached(
                f"member {member_id} already has {MAX_LOANS_PER_MEMBER} loans")
        if any(loan.isbn == book.isbn for loan in active):
            raise DuplicateError("member already has this book on loan")
        if book.copies_available == 0:
            raise NoCopiesAvailable(f"no copies of '{book.title}' available")

        loan = Loan(self._next_loan_id, book.isbn, member_id,
                    today, today + timedelta(days=loan_days))
        self._next_loan_id += 1
        book.copies_available -= 1
        self._loans.put(loan.loan_id, loan)
        active.append(loan)
        self._due_heap.push(loan.due_date.toordinal(), loan)
        return loan

    def return_book(self, loan_id, today=None):
        """Return a loan; calculates any fine and serves the reservation queue."""
        today = today or date.today()
        loan = self._loans.get(loan_id)
        if loan is None:
            raise LoanNotFound(f"no loan {loan_id}")
        if loan.returned:
            raise InvalidInput("this loan was already returned")

        loan.returned = True
        book = self.get_book(loan.isbn)
        book.copies_available += 1
        active = self._active_loans_by_member.get(loan.member_id)
        active.remove(loan)

        days_late = max(0, (today - loan.due_date).days)
        result = ReturnResult(loan, days_late * FINE_PENCE_PER_DAY)
        result.next_loan = self._serve_reservation(book, today)
        return result

    # ---- reservations --------------------------------------------
    def reserve(self, member_id, isbn):
        member_id = _check_id(member_id, "member_id")
        if member_id not in self._members:
            raise MemberNotFound(f"no member {member_id}")
        book = self.get_book(isbn)
        if book.copies_available > 0:
            raise InvalidInput("a copy is available - borrow it instead")
        queue = self._reservations.get(book.isbn)
        if queue is None:
            queue = LinkedQueue()
            self._reservations.put(book.isbn, queue)
        if queue.contains(member_id):
            raise DuplicateError("member already reserved this book")
        queue.enqueue(member_id)

    def reservation_queue(self, isbn):
        queue = self._reservations.get(_check_id(isbn, "isbn"))
        return queue.to_list() if queue else []

    def _serve_reservation(self, book, today):
        queue = self._reservations.get(book.isbn)
        while queue is not None and not queue.is_empty():
            waiting_member = queue.dequeue()
            try:
                return self.borrow(waiting_member, book.isbn, today)
            except (LoanLimitReached, DuplicateError):
                continue  # skip members who cannot borrow right now
        return None

    # ---- overdue -------------------------------------------------
    def overdue_loans(self, today=None):
        """Active loans past their due date, earliest due date first.

        Pops only the overdue entries from the heap: O(k log n) for k results,
        instead of scanning all n loans.
        """
        today = today or date.today()
        today_ordinal = today.toordinal()
        overdue = []
        while not self._due_heap.is_empty():
            due_ordinal, loan = self._due_heap.peek()
            if due_ordinal >= today_ordinal:
                break
            self._due_heap.pop()
            if not loan.returned:  # lazily discard loans already returned
                overdue.append(loan)
        for loan in overdue:  # they stay overdue until returned, so keep them
            self._due_heap.push(loan.due_date.toordinal(), loan)
        return overdue
