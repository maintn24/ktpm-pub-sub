"""Chương trình 1 - Đăng ký (Publisher).

Gửi thông báo "SV đã đăng ký môn" lên exchange fanout. Đăng ký KHÔNG biết
có những subscriber nào.

Ví dụ:
  python pub_subject_registration.py send SV001 INT3301 3          # gửi 1 thông báo mới
  python pub_subject_registration.py batch SV001 5                 # gửi 5 môn liên tiếp (câu 3)
  python pub_subject_registration.py list                          # xem các thông báo đã gửi
  python pub_subject_registration.py resend <id>                   # gửi lại thông báo cũ (câu 5)
"""
import argparse
import json
import os
import uuid
from datetime import datetime

import pika

from common import EXCHANGE, connect, load_json, save_json

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "da_gui.json")

SAMPLE_COURSES = [
    ("INT3301", 3), ("INT3302", 2), ("INT3303", 4), ("INT3304", 3),
    ("INT3305", 2), ("INT3306", 3), ("INT3307", 4), ("INT3308", 2),
]


def publish(ch, msg):
    ch.basic_publish(
        exchange=EXCHANGE,
        routing_key="",  # fanout bỏ qua routing key
        body=json.dumps(msg, ensure_ascii=False).encode("utf-8"),
        properties=pika.BasicProperties(
            delivery_mode=pika.DeliveryMode.Persistent,  # message persistent
            content_type="application/json",
            message_id=msg["id"],
        ),
    )
    print(f"[Đăng ký] Đã gửi id={msg['id']} SV={msg['ma_sv']} "
          f"môn={msg['ma_mon']} tín chỉ={msg['so_tin_chi']}")


def new_msg(ma_sv, ma_mon, so_tin_chi):
    return {
        "id": str(uuid.uuid4()),           # mã riêng của thông báo
        "ma_sv": ma_sv,
        "ma_mon": ma_mon,
        "so_tin_chi": int(so_tin_chi),
        "thoi_gian": datetime.now().isoformat(timespec="seconds"),
    }


def main():
    p = argparse.ArgumentParser(description="Publisher Đăng ký môn")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("send", help="gửi thông báo đăng ký 1 môn")
    s.add_argument("ma_sv")
    s.add_argument("ma_mon")
    s.add_argument("so_tin_chi", type=int)

    b = sub.add_parser("batch", help="đăng ký N môn mẫu cho 1 SV")
    b.add_argument("ma_sv")
    b.add_argument("n", type=int)

    sub.add_parser("list", help="liệt kê thông báo đã gửi")

    r = sub.add_parser("resend", help="gửi lại thông báo cũ (giữ nguyên id)")
    r.add_argument("id", help="id hoặc 'last' cho thông báo gần nhất")

    args = p.parse_args()
    log = load_json(LOG, [])

    if args.cmd == "list":
        for m in log:
            print(f"{m['id']}  {m['ma_sv']}  {m['ma_mon']}  {m['so_tin_chi']}TC  {m['thoi_gian']}")
        if not log:
            print("(chưa gửi gì)")
        return

    conn, ch = connect()
    try:
        if args.cmd == "send":
            m = new_msg(args.ma_sv, args.ma_mon, args.so_tin_chi)
            publish(ch, m)
            log.append(m)
        elif args.cmd == "batch":
            for ma_mon, tc in SAMPLE_COURSES[: args.n]:
                m = new_msg(args.ma_sv, ma_mon, tc)
                publish(ch, m)
                log.append(m)
        elif args.cmd == "resend":
            if args.id == "last":
                found = log[-1] if log else None
            else:
                found = next((m for m in log if m["id"].startswith(args.id)), None)
            if not found:
                raise SystemExit(f"Không tìm thấy thông báo id={args.id}")
            print("[Đăng ký] GỬI LẠI thông báo cũ:")
            publish(ch, found)  # cùng id => subscriber có thể nhận ra trùng
        save_json(LOG, log)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
