import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import shutil
import os

base_path = "/root/wangjiaxiang/Qwen2.5-7B-Instruct"
lora_path = "/root/wangjiaxiang/my_output"
output_path = "/root/wangjiaxiang/merged_model_precise"  # 新目录，不覆盖原有

# 创建输出目录
os.makedirs(output_path, exist_ok=True)

print("=" * 50)
print("开始精确合并")
print("=" * 50)
print(f"基础模型: {base_path}")
print(f"LoRA适配器: {lora_path}")
print(f"输出目录: {output_path}")
print("=" * 50)

print("\n[1/6] 加载基础模型 (float32 高精度)...")
model = AutoModelForCausalLM.from_pretrained(
    base_path,
    torch_dtype=torch.float32,
    device_map="auto",
    trust_remote_code=True
)

print("[2/6] 加载 LoRA 适配器...")
model = PeftModel.from_pretrained(model, lora_path)

print("[3/6] 执行合并 (float32 无损计算)...")
model = model.merge_and_unload()

print("[4/6] 转换为 float16 并保存模型...")
model = model.half()
model.save_pretrained(output_path, safe_serialization=True)

print("[5/6] 保存完整 Tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(base_path, trust_remote_code=True)
tokenizer.save_pretrained(output_path)

print("[6/6] 复制配置文件...")
config_files = [
    "generation_config.json",
    "config.json",
    "vocab.json",
    "merges.txt"
]
for f in config_files:
    src = os.path.join(base_path, f)
    dst = os.path.join(output_path, f)
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  ✅ 复制 {f}")

print("\n" + "=" * 50)
print("合并完成！")
print("=" * 50)

# 计算模型大小
total = sum(
    os.path.getsize(os.path.join(output_path, f)) 
    for f in os.listdir(output_path) 
    if os.path.isfile(os.path.join(output_path, f))
)
print(f"合并模型大小: {total / 1e9:.2f} GB")
print(f"输出路径: {output_path}")
print("=" * 50)

# 验证 chat_template
tokenizer_check = AutoTokenizer.from_pretrained(output_path, trust_remote_code=True)
if tokenizer_check.chat_template and len(tokenizer_check.chat_template) > 2000:
    print("✅ chat_template 验证通过")
else:
    print("⚠️ chat_template 可能有问题，请检查")
