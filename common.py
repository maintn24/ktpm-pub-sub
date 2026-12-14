"""Phần dùng chung cho publisher và các subscriber."""
import argparse
import json
import os

import pika

RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")
RABBIT_USER = os.getenv("RABBIT_USER", "guest")
RABBIT_PASS = os.getenv("RABBIT_PASS", "guest")

# Kênh vào của publisher: exchange kiểu fanout
EXCHANGE = "dang-ky"


def connect():
    params = pika.ConnectionParameters(
        host=RABBIT_HOST,
        credentials=pika.PlainCredentials(RABBIT_USER, RABBIT_PASS),
    )
    conn = pika.BlockingConnection(params)
    ch = conn.channel()
    # durable: exchange còn tồn tại sau khi RabbitMQ khởi động lại
    ch.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)
    return conn, ch


def subscriber_args(default_queue, description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--queue", default=default_queue,
                   help=f"tên hàng đợi (mặc định: {default_queue}). "
                        "Cho 3 chương trình dùng chung 1 tên để thử câu 2")
    return p


def run_subscriber(name, handler, args):
    """Khai báo queue riêng, bind vào exchange, nhận với manual ack.

    handler(msg: dict) -> None. Nếu handler ném lỗi thì nack (không requeue)
    để tránh vòng lặp vô hạn với message hỏng.
    """
    conn, ch = connect()
    # Queue durable: giữ message khi subscriber offline / broker restart
    q = ch.queue_declare(queue=args.queue, durable=True).method.queue
    ch.queue_bind(exchange=EXCHANGE, queue=q)
    ch.basic_qos(prefetch_count=1)

    def on_message(channel, method, props, body):
        try:
            msg = json.loads(body)
            handler(msg)
            channel.basic_ack(delivery_tag=method.delivery_tag)  # manual ack
        except Exception as e:  # message hỏng
            print(f"[{name}] LỖI xử lý {body!r}: {e}")
            channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    ch.basic_consume(queue=q, on_message_callback=on_message, auto_ack=False)
    print(f"[{name}] đang nghe queue '{q}' (Ctrl+C để thoát)")
    try:
        ch.start_consuming()
    except KeyboardInterrupt:
        print(f"\n[{name}] tắt.")
    finally:
        if conn.is_open:
            conn.close()


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
