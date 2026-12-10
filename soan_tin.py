"""Nghiệp vụ soạn tin nhắn có hoàn tác, làm lại trên ứng dụng Zalo.

Tin nhắn được lưu dưới dạng danh sách từ. Hai ngăn xếp lưu thao tác
để hỗ trợ hoàn tác và làm lại theo nguyên tắc vào sau, ra trước.
"""


class ArrayStack:
    """Ngăn xếp cài bằng list, đỉnh là phần tử cuối danh sách."""

    def __init__(self):
        self._items = []

    def push(self, value):
        """Thêm một phần tử lên đỉnh ngăn xếp."""
        self._items.append(value)

    def pop(self):
        """Lấy phần tử trên đỉnh; báo lỗi nếu ngăn xếp rỗng."""
        if self.is_empty():
            raise IndexError("ngăn xếp rỗng")
        return self._items.pop()

    def peek(self):
        """Xem phần tử trên đỉnh mà không loại bỏ nó."""
        if self.is_empty():
            raise IndexError("ngăn xếp rỗng")
        return self._items[-1]

    def is_empty(self):
        """Kiểm tra ngăn xếp có rỗng hay không."""
        return len(self._items) == 0

    def size(self):
        """Trả về số phần tử hiện có."""
        return len(self._items)


class Draft:
    """Tin nhắn nháp, ngăn xếp hoàn tác và ngăn xếp làm lại."""

    def __init__(self):
        self.words = []
        self.undo_stack = ArrayStack()
        self.redo_stack = ArrayStack()

    def text(self):
        """Trả về nội dung tin nhắn hoặc '(trống)' nếu chưa có từ."""
        return " ".join(self.words) if self.words else "(trống)"


def type_word(draft, text):
    """Gõ một từ hợp lệ, lưu thao tác và xóa lịch sử làm lại."""
    word = text.strip()

    if not word or len(word) > 20 or any(char.isspace() for char in word):
        raise ValueError("Mỗi lần gõ một từ, 1 đến 20 ký tự")

    draft.words.append(word)
    draft.undo_stack.push(("gõ", word))
    draft.redo_stack = ArrayStack()
    return word


def delete_word(draft):
    """Xóa từ cuối, lưu thao tác và xóa lịch sử làm lại."""
    if not draft.words:
        raise ValueError("Tin nhắn đang trống")

    word = draft.words.pop()
    draft.undo_stack.push(("xóa", word))
    draft.redo_stack = ArrayStack()
    return word


def undo(draft):
    """Hoàn tác thao tác gần nhất và chuyển thao tác sang ngăn xếp làm lại."""
    if draft.undo_stack.is_empty():
        raise ValueError("Không có thao tác để hoàn tác")

    action = draft.undo_stack.pop()
    operation, word = action

    if operation == "gõ":
        draft.words.pop()
    else:
        draft.words.append(word)

    draft.redo_stack.push(action)
    return action


def redo(draft):
    """Làm lại thao tác gần nhất đã hoàn tác."""
    if draft.redo_stack.is_empty():
        raise ValueError("Không có thao tác để làm lại")

    action = draft.redo_stack.pop()
    operation, word = action

    if operation == "gõ":
        draft.words.append(word)
    else:
        draft.words.pop()

    draft.undo_stack.push(action)
    return action
