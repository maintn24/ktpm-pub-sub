# Bài tập Pub/Sub: Thông báo đăng ký môn (RabbitMQ + Python)

Nguyễn Thị Ngọc Mai – 22025510

| File | Vai trò | Queue |
|---|---|---|
| `pub_subject_registration.py` | Publisher – Đăng ký môn (gửi / gửi lại thông báo) | exchange `dang-ky` (fanout) |
| `sub2_email_service.py` | Subscriber – Email | `email` |
| `sub3_tuition_fee.py` | Subscriber – Học phí (tín chỉ × 500.000đ) | `hoc-phi` |
| `sub4_curriculum.py` | Subscriber – Thời khóa biểu | `tkb` |
| `q4_class_size_stats_per_subject.py` | Subscriber – Thống kê sĩ số (câu 4) | `thong-ke` |
| `common.py` | Kết nối RabbitMQ, khai báo exchange/queue, manual ack | |

Mỗi thông báo gồm: `id` (UUID), mã SV, mã môn, số tín chỉ.

## Câu lệnh chạy

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

Subscriber (mỗi lệnh một terminal):

```bash
python3 sub2_email_service.py
python3 sub3_tuition_fee.py
python3 sub4_curriculum.py
```

Publisher:

```bash
python3 pub_subject_registration.py send SV001 INT3301 3   # đăng ký 1 môn
python3 pub_subject_registration.py batch SB001 5          # đăng ký 5 môn mẫu
python3 pub_subject_registration.py list                   # xem thông báo đã gửi
python3 pub_subject_registration.py resend last            # gửi lại thông báo gần nhất (giữ nguyên id)
```

Tùy chọn của subscriber: `--queue <tên>` (đổi queue).
Riêng học phí: `--no-idempotent` (tắt kiểm tra trùng), `--reset` (xóa dữ liệu đã lưu).

Web UI: http://localhost:15672 (guest / guest)

## Trả lời câu hỏi

### 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

```bash
python3 pub_subject_registration.py send SV001 INT3301 3
```

**Có, cả 3 đều nhận.** Exchange fanout chép thông báo vào từng queue riêng, nên cả 3 nhận cùng một `id`.

![](images/q1_1.png)
![](images/q1_2.png)
![](images/q1_3.png)
![](images/q1_4.png)
![](images/q1_5.png)

### 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

```bash
python3 sub2_email_service.py --queue chung
python3 sub3_tuition_fee.py --queue chung --reset
python3 sub4_curriculum.py --queue chung
python3 pub_subject_registration.py batch SB003 6
```

**Mỗi chương trình chỉ nhận được một phần.** Thông báo được chia lần lượt cho 3 chương trình, mỗi thông báo chỉ một
bên nhận (gửi 6 môn: mỗi bên được 2). Lý do: exchange chép thông báo theo số queue, không theo số chương trình đọc.
Ba chương trình đọc chung một queue thì cả ba chương trình sẽ tranh nhau các thông báo.

![](images/q2_1.png)
![](images/q2_2.png)
![](images/q2_3.png)
![](images/q2_4.png)

### 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

```bash
# tắt sub3_tuition_fee.py (Ctrl+C), rồi:
python3 pub_subject_registration.py batch SB001 5
# bật lại:
python3 sub3_tuition_fee.py
```

![](images/q3_1.png)
![](images/q3_2.png)
![](images/q3_3.png)

Bật học phí lên:

![](images/q3_4.png)

**Không mất, vẫn nhận đủ học phí 5 môn.** Vì queue durable, có tên cố định và giữ lại khi khởi động lại; thông báo
được lưu vào ổ đĩa (persistent); và chỉ ack sau khi xử lý xong.

### 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

```bash
python3 q4_class_size_stats_per_subject.py
```

**Không cần sửa chương trình Đăng ký.** Chỉ cần tạo queue riêng và gắn vào exchange. Ảnh cho thấy queue
`thong-ke` đã được gắn vào exchange `dang-ky`.

![](images/q4_1.png)

### 5. Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

```bash
python3 sub3_tuition_fee.py --no-idempotent --reset
python3 pub_subject_registration.py send SB005 INT3301 3
python3 pub_subject_registration.py resend last
```

![](images/q5_1.png)
![](images/q5_2.png)

**Học phí có bị cộng 2 lần.** Cách sửa: nhớ các `id` đã xử lý; gặp lại thì bỏ qua nhưng vẫn ack.

Sửa lại (chạy mặc định, có kiểm tra trùng):

```bash
python3 sub3_tuition_fee.py --reset
python3 pub_subject_registration.py send SB006 INT3302 2
python3 pub_subject_registration.py resend last
```

![](images/q5_3.png)
![](images/q5_4.png)
