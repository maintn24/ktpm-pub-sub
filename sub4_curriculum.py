"""Chương trình 4 - Thời khoá biểu (Subscriber): thêm môn, in danh sách môn."""
from common import run_subscriber, subscriber_args

tkb = {}  # ma_sv -> list môn


def handle(msg):
    mon = tkb.setdefault(msg["ma_sv"], [])
    if msg["ma_mon"] in mon:  # thêm môn đã có => không đổi (tự nhiên idempotent)
        print(f"[TKB] SV {msg['ma_sv']} đã có môn {msg['ma_mon']}, bỏ qua")
        return
    mon.append(msg["ma_mon"])
    print(f"[TKB] SV {msg['ma_sv']} thêm {msg['ma_mon']} => Danh sách môn: {', '.join(mon)}")


if __name__ == "__main__":
    args = subscriber_args("tkb", "Subscriber Thời khoá biểu").parse_args()
    run_subscriber("TKB", handle, args)
