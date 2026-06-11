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

API_URL = "http://127.0.0.1:42400/chat"

def test_single_question(question, index):
    phone = f"13800138{index:03d}"
    request_id = str(uuid.uuid4())

    try:
        response = requests.post(
            API_URL,
            json={
                "request_id": request_id,
                "phone_number": phone,
                "query": question
            },
            headers={"Content-Type": "application/json"},
            timeout=60
        )

        if response.status_code != 200:
            print(f"  ❌ HTTP {response.status_code}")
            return None

        chunks = response.text.strip().split('\n')
        full_answer = ""
        for chunk in chunks:
            try:
                data = json.loads(chunk)
                full_answer += data.get("response", "")
            except json.JSONDecodeError:
                pass

        return full_answer

    except requests.exceptions.ConnectionError:
        print("  ❌ 连接失败，请确保 Flask 服务正在运行")
        return None
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        return None

def main():
    print("=" * 70)
    print(f"考研模型准确性测试 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    results = []

    for i, question in enumerate(QUESTIONS, 1):
        print(f"\n[{i}/10] {question}")
        print("-" * 50)

        answer = test_single_question(question, i)

        if answer:
            print(f"  📝 {answer}")
            results.append({
                "index": i,
                "question": question,
                "answer": answer,
                "status": "success"
            })
        else:
            results.append({
                "index": i,
                "question": question,
                "answer": None,
                "status": "failed"
            })

    print("\n" + "=" * 70)
    print("测试完成汇总")
    print("=" * 70)

    success_count = sum(1 for r in results if r["status"] == "success")
    print(f"成功: {success_count}/{len(QUESTIONS)}")
    print(f"失败: {len(QUESTIONS) - success_count}/{len(QUESTIONS)}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"test_report_{timestamp}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n详细报告已保存到: {report_file}")

if __name__ == "__main__":
    main()
