# Phân tích và thiết kế: Zalo Draft Undo CLI

## 1. Mô hình dữ liệu

- `Draft.words`: danh sách các từ trong tin nhắn, theo đúng thứ tự hiển thị.
- `Draft.undo_stack`: lưu các thao tác đã thực hiện nhưng chưa bị hoàn tác.
- `Draft.redo_stack`: lưu các thao tác vừa được hoàn tác và có thể làm lại.
- Mỗi thao tác được biểu diễn bằng tuple `(loại_thao_tác, từ)`, trong đó loại là `"gõ"` hoặc `"xóa"`.
- Đỉnh của cả hai ngăn xếp nằm ở cuối list.

## 2. Input / Output và xử lý trường hợp biên

| Chức năng | Input | Output khi thành công | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Xem tin nhắn | Không có | `Tin nhắn: <nội dung>`; nếu rỗng là `(trống)` | Không phát sinh lỗi nghiệp vụ |
| 2. Gõ một từ | Chuỗi người dùng nhập | Thêm từ vào cuối, lưu `("gõ", từ)`, xóa lịch sử làm lại; in nội dung mới | Chuỗi rỗng, chỉ có khoảng trắng, chứa khoảng trắng hoặc dài hơn 20 ký tự: `Lỗi: Mỗi lần gõ một từ, 1 đến 20 ký tự` |
| 3. Xóa từ cuối | Không có | Lấy từ cuối, lưu `("xóa", từ)`, xóa lịch sử làm lại; in từ đã xóa và nội dung mới | Tin nhắn rỗng: `Lỗi: Tin nhắn đang trống` |
| 4. Hoàn tác | Không có | Đảo ngược thao tác mới nhất, chuyển thao tác sang redo; in thao tác và nội dung mới | Undo rỗng: `Lỗi: Không có thao tác để hoàn tác`. Hoàn tác thao tác xóa phải thêm lại từ vừa xóa |
| 5. Làm lại | Không có | Thực hiện lại thao tác gần nhất trong redo, chuyển về undo; in thao tác và nội dung mới | Redo rỗng: `Lỗi: Không có thao tác để làm lại`. Một thao tác gõ/xóa mới phải xóa toàn bộ redo cũ |
| 6. Thoát | Lựa chọn `6` | `Đã lưu bản nháp. Tạm biệt!` và kết thúc | Không có |
| Menu không hợp lệ | Chuỗi không phải `1` đến `6` | Không thực hiện nghiệp vụ, quay lại menu | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

### Quy tắc kiểm tra từ

Chương trình bỏ khoảng trắng ở hai đầu bằng `strip()`. Sau đó từ phải không rỗng, có độ dài từ 1 đến 20 ký tự và không chứa bất kỳ ký tự khoảng trắng nào ở bên trong.

## 3. Luồng chương trình (mã giả)

```text
Tạo Draft
Gõ lần lượt các từ "Chào", "anh", "Hùng" thông qua hàm type_word
  (vì vậy ba từ khởi tạo cũng có thể được hoàn tác)

Lặp vô hạn:
    In menu
    Đọc lựa chọn
    Nếu lựa chọn = 1: in nội dung tin nhắn
    Nếu lựa chọn = 2:
        Đọc từ
        Kiểm tra từ
        Thêm từ vào words
        push(("gõ", từ)) vào undo
        xóa redo
    Nếu lựa chọn = 3:
        Nếu words rỗng: báo lỗi
        Ngược lại lấy từ cuối
        push(("xóa", từ)) vào undo
        xóa redo
    Nếu lựa chọn = 4:
        Nếu undo rỗng: báo lỗi
        Ngược lại pop thao tác
        Đảo ngược thao tác trên words
        push thao tác vào redo
    Nếu lựa chọn = 5:
        Nếu redo rỗng: báo lỗi
        Ngược lại pop thao tác
        Thực hiện lại thao tác trên words
        push thao tác vào undo
    Nếu lựa chọn = 6: in lời chào và kết thúc
    Nếu lựa chọn khác: in thông báo lựa chọn không hợp lệ
    Bắt ValueError để chương trình tiếp tục chạy
```

## 4. Hai ngăn xếp sau từng thao tác mẫu

Quy ước: phần tử bên trái là đáy, phần tử bên phải là đỉnh. Chương trình khởi tạo nội dung bằng cách gọi `type_word` cho từng từ, nên lịch sử Undo ban đầu có ba thao tác gõ.

| Bước | Thao tác | Tin nhắn | Undo (đáy → đỉnh) | Redo (đáy → đỉnh) |
|---|---|---|---|---|
| 0 | Gõ khởi tạo Chào, anh, Hùng | `Chào anh Hùng` | `[("gõ", "Chào"), ("gõ", "anh"), ("gõ", "Hùng")]` | `[]` |
| 1 | Xóa từ cuối (`Hùng`) | `Chào anh` | `[("gõ", "Chào"), ("gõ", "anh"), ("gõ", "Hùng"), ("xóa", "Hùng")]` | `[]` |
| 2 | Gõ `Lan` | `Chào anh Lan` | Thêm `("gõ", "Lan")` vào Undo | `[]` |
| 3 | Hoàn tác gõ `Lan` | `Chào anh` | Bỏ `("gõ", "Lan")` khỏi Undo | `[("gõ", "Lan")]` |

Làm rõ bẫy hoàn tác thao tác xóa: khi thao tác `("xóa", "Hùng")` được hoàn tác, từ `Hùng` được thêm lại vào cuối tin nhắn và thao tác được đưa vào Redo. Khi làm lại, thao tác xóa được áp dụng lại và chuyển về Undo.

## 5. Vì sao đặt đỉnh ở cuối list?

| Thao tác | Đỉnh ở cuối list | Đỉnh ở đầu list |
|---|---:|---:|
| `push` | `append()` — O(1) trung bình | `insert(0, value)` — O(n) |
| `pop` | `pop()` — O(1) | `pop(0)` — O(n) |

Khi thêm hoặc xóa ở đầu list, Python phải dịch chuyển các phần tử còn lại để giữ thứ tự liên tục nên tốn O(n). Thêm và lấy ở cuối list không cần dịch chuyển toàn bộ phần tử, do đó có độ phức tạp O(1) trung bình. Vì vậy chọn cuối list làm đỉnh giúp `push` và `pop` hiệu quả hơn.

## 6. Đảm bảo tính đúng đắn

- Hoàn tác thao tác `"gõ"` sẽ bỏ từ vừa thêm.
- Hoàn tác thao tác `"xóa"` sẽ thêm lại từ đã xóa.
- Làm lại thao tác `"gõ"` sẽ thêm từ; làm lại thao tác `"xóa"` sẽ bỏ từ cuối.
- Mọi thao tác gõ/xóa mới đều tạo một ngăn xếp Redo rỗng, nên không thể làm lại nhánh thao tác cũ.
- `peek()` chỉ đọc `_items[-1]`, không thay đổi list; vì vậy gọi nhiều lần không làm thay đổi `size()`.
- Các hàm nghiệp vụ chỉ xử lý dữ liệu và trả kết quả/raise lỗi; việc nhập và in được thực hiện ở `main.py`.
