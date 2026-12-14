"""(Câu 4) Subscriber mới: Thống kê sĩ số từng môn.

Thêm vào hệ thống mà KHÔNG sửa pub_subject_registration.py: chỉ cần tạo queue riêng và bind vào exchange.
"""
from common import run_subscriber, subscriber_args

si_so = {}  # ma_mon -> set(ma_sv)


def handle(msg):
    si_so.setdefault(msg["ma_mon"], set()).add(msg["ma_sv"])
    bang = ", ".join(f"{m}: {len(s)}" for m, s in sorted(si_so.items()))
    print(f"[Thống kê] {msg['ma_mon']} +{msg['ma_sv']} => Sĩ số: {bang}")


if __name__ == "__main__":
    args = subscriber_args("thong-ke", "Subscriber Thống kê sĩ số").parse_args()
    run_subscriber("Thống kê", handle, args)
