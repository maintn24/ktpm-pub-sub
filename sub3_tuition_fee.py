"""Chương trình 3 - Học phí (Subscriber).

Cộng số tín chỉ × đơn giá, in tổng tiền theo từng SV.
Mặc định xử lý idempotent: nhớ id thông báo đã xử lý (lưu file), nhận trùng thì bỏ qua.
Chạy với --no-idempotent để thấy lỗi cộng 2 lần (câu 5).
"""
import os

from common import load_json, run_subscriber, save_json, subscriber_args

DON_GIA = 500_000  # VNĐ / tín chỉ
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hoc_phi_state.json")


def main():
    p = subscriber_args("hoc-phi", "Subscriber Học phí")
    p.add_argument("--no-idempotent", action="store_true",
                   help="tắt kiểm tra trùng id (để thấy bị cộng 2 lần)")
    p.add_argument("--reset", action="store_true", help="xoá dữ liệu học phí đã lưu")
    args = p.parse_args()

    if args.reset and os.path.exists(STATE):
        os.remove(STATE)
    state = load_json(STATE, {"processed_ids": [], "sinh_vien": {}})
    processed = set(state["processed_ids"])

    def handle(msg):
        if not args.no_idempotent and msg["id"] in processed:
            print(f"[Học phí] BỎ QUA thông báo trùng id={msg['id'][:8]} "
                  f"(SV {msg['ma_sv']}, môn {msg['ma_mon']})")
            return
        sv = state["sinh_vien"].setdefault(msg["ma_sv"], {"tin_chi": 0, "tong_tien": 0})
        tien = msg["so_tin_chi"] * DON_GIA
        sv["tin_chi"] += msg["so_tin_chi"]
        sv["tong_tien"] += tien
        processed.add(msg["id"])
        state["processed_ids"] = sorted(processed)
        save_json(STATE, state)  # lưu trước khi ack
        print(f"[Học phí] SV {msg['ma_sv']} +{msg['ma_mon']} {msg['so_tin_chi']}TC × "
              f"{DON_GIA:,} = {tien:,}đ  => Tổng: {sv['tin_chi']} TC, "
              f"{sv['tong_tien']:,}đ  [id={msg['id'][:8]}]")

    run_subscriber("Học phí", handle, args)


if __name__ == "__main__":
    main()
