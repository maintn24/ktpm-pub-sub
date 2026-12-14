"""Chương trình 2 - Email (Subscriber)."""
from common import run_subscriber, subscriber_args


def handle(msg):
    print(f"[Email] Đã gửi email cho SV {msg['ma_sv']}: xác nhận đăng ký môn "
          f"{msg['ma_mon']} ({msg['so_tin_chi']} TC)  [id={msg['id'][:8]}]")


if __name__ == "__main__":
    args = subscriber_args("email", "Subscriber Email").parse_args()
    run_subscriber("Email", handle, args)
