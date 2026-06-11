import requests
import json
import uuid
from datetime import datetime

QUESTIONS = [
    "考研英语单科线一般是多少？",
    "2023年浙江大学计算机科学与技术专业复试分数线是多少？",
    "考研数学一的单科线通常是多少？",
    "2022年上海交通大学金融专硕的复试分数线是多少？",
    "考研国家线一般在什么时候公布？",
    "2023年北京大学新闻与传播专业的复试分数线是多少？",
    "考研专业课单科线一般是多少？",
    "2022年复旦大学软件工程专硕的复试分数线是多少？",
    "考研总分线一般是多少？",
    "2023年中国人民大学法学专业的复试分数线是多少？",
]

MODELS = {
    "原始+LoRA": "http://127.0.0.1:42402/chat",
    "微调合并":   "http://127.0.0.1:42400/chat",
}

def query(api_url, question, label):
    request_id = str(uuid.uuid4())
    try:
        resp = requests.post(api_url,
            json={"request_id": request_id, "phone_number": "13800138000", "query": question},
            headers={"Content-Type": "application/json"}, timeout=120)
        if resp.status_code != 200:
            return f"[HTTP {resp.status_code}]"
        answer = ""
        for chunk in resp.text.strip().split('\n'):
            try:
                answer += json.loads(chunk).get("response", "")
            except json.JSONDecodeError:
                pass
        return answer
    except requests.exceptions.ConnectionError:
        return f"[{label}服务未启动]"
    except Exception as e:
        return f"[错误: {e}]"

def main():
    print("=" * 95)
    print(f"  原始+LoRA vs 微调合并 对比测试")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 95)

    results = []

    for i, question in enumerate(QUESTIONS, 1):
        print(f"\n{'='*95}")
        print(f"  [{i}/10] {question}")
        print(f"{'='*95}")

        row = {"index": i, "question": question}

        for name, url in MODELS.items():
            print(f"\n  [{name}]")
            print(f"  {'-'*85}")
            answer = query(url, question, name)
            print(f"  {answer}")
            row[name] = answer

        results.append(row)

    print(f"\n{'='*95}")
    print(f"  测试完成！10/10")
    print(f"{'='*95}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"three_model_report_{timestamp}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n  报告: {report_file}")

if __name__ == "__main__":
    main()
